import io
import re
import traceback
import base64
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.utils import ImageReader
from bs4 import BeautifulSoup, Tag, NavigableString

router_reports = APIRouter()

def clean_html_element(soup_element):
    if not isinstance(soup_element, Tag): return str(soup_element)
    new_soup = BeautifulSoup(soup_element.decode_contents(), "html.parser")
    for forbidden in new_soup.find_all(['img', 'table', 'iframe', 'script', 'style', 'meta', 'link']): forbidden.decompose()
    for tag in new_soup.find_all(True):
        s = tag.get('style', '').lower()
        if tag.name == 'span':
            if 'bold' in s or '700' in s: tag.name = 'b'
            elif 'underline' in s: tag.name = 'u'
            elif 'italic' in s: tag.name = 'i'
            else: tag.unwrap(); continue
        elif tag.name in ['strong', 'b']: tag.name = 'b'
        elif tag.name in ['em', 'i']: tag.name = 'i'
        elif tag.name == 'u': tag.name = 'u'
        elif tag.name == 'br': pass
        else: tag.unwrap(); continue
        tag.attrs = {}
    content = new_soup.decode_contents()
    content = content.replace('\xa0', ' ').replace('&nbsp;', ' ')
    content = content.replace('\r', '').replace('\n', '')
    content = content.replace('&', '&amp;')
    return content

def get_marker(index, style_type):
    idx = index
    if "upper-roman" in style_type:
        r = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
        return f"{r[idx-1]}. " if idx <= 10 else f"{idx}. "
    if "lower-roman" in style_type:
        r = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
        return f"{r[idx-1]}. " if idx <= 10 else f"{idx}. "
    if "lower-alpha" in style_type: return f"{chr(96 + idx)}. "
    if "lower-greek" in style_type:
        g = ["α", "β", "γ", "δ", "ε", "ζ", "η", "θ"]
        return f"{g[idx-1]}. " if idx <= 8 else f"{idx}. "
    return f"{idx}. "

@router_reports.post("/generate-pdf")
def generate_pdf(report: dict):
    print("--- INICIANDO PDF FINAL (FIRMA CENTRADA) ---")
    try:
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        MARGIN_TOP_FIRST = 160 
        MARGIN_TOP_OTHERS = 60  
        MARGIN_BOTTOM = 50
        LEFT_MARGIN = 50
        RIGHT_MARGIN = 50
        max_width = width - LEFT_MARGIN - RIGHT_MARGIN
        num_pagina = 1

        nombre = report.get("nombre", "N/A")
        dni = report.get("dni", "N/A")
        fecha = report.get("fecha_nacimiento", "N/A")
        html_informe = report.get("html", "")
        firma_base64 = report.get("firma", None)

        def dibujar_encabezado(canvas_obj, p_num):
            if p_num == 1:
                canvas_obj.setFont("Helvetica-Bold", 20)
                canvas_obj.drawCentredString(width / 2, height - 50, "INFORME")
                canvas_obj.setFont("Helvetica", 11)
                canvas_obj.drawString(LEFT_MARGIN, height - 80, f"Nombre: {nombre}")
                canvas_obj.drawString(LEFT_MARGIN, height - 100, f"DNI: {dni}")
                canvas_obj.drawString(LEFT_MARGIN, height - 120, f"Fecha Nac: {fecha}")
                canvas_obj.line(LEFT_MARGIN, height - 130, width - RIGHT_MARGIN, height - 130)
            canvas_obj.setFont("Helvetica", 9)
            canvas_obj.drawRightString(width - RIGHT_MARGIN, 30, f"Página {p_num}")

        dibujar_encabezado(c, num_pagina)
        current_y = height - MARGIN_TOP_FIRST

        soup = BeautifulSoup(html_informe, "html.parser")
        paginas_frontend = soup.find_all("div", class_="page")
        usando_paginacion_divs = bool(paginas_frontend)
        bloques = paginas_frontend if paginas_frontend else [soup]

        for i, bloque_padre in enumerate(bloques):
            if usando_paginacion_divs and i > 0:
                c.showPage(); num_pagina += 1; dibujar_encabezado(c, num_pagina)
                current_y = height - MARGIN_TOP_OTHERS

            for div in bloque_padre.find_all("div"):
                if "mce-pagebreak" not in (div.get("class") or []): div.unwrap()

            for element in bloque_padre.contents:
                if isinstance(element, NavigableString):
                    if not str(element).strip(): continue
                if element.name in ["script", "style", "meta", "link"]: continue
                if isinstance(element, Tag) and "page" in (element.get("class") or []): continue
                
                if isinstance(element, Tag) and "mce-pagebreak" in (element.get("class") or []):
                    if not usando_paginacion_divs:
                        c.showPage(); num_pagina += 1; dibujar_encabezado(c, num_pagina)
                        current_y = height - MARGIN_TOP_OTHERS
                    continue

                items = []
                if isinstance(element, Tag) and element.name in ["ul", "ol"]:
                    p_style = element.get("style", "").lower()
                    for j, li in enumerate(element.find_all("li")):
                        marker = "• "
                        if element.name == "ol": marker = get_marker(j + 1, p_style)
                        items.append((li, marker))
                else: items.append((element, ""))

                for item_soup, prefix in items:
                    clean_text = clean_html_element(item_soup)
                    xml_text = f"{prefix}{clean_text}".strip()
                    if not xml_text: continue

                    full_style = ""
                    if isinstance(element, Tag):
                        full_style = ((item_soup.get("style") or "") + (element.get("style") or "")).lower()
                    
                    align = TA_LEFT
                    if "center" in full_style: align = TA_CENTER
                    elif "right" in full_style: align = TA_RIGHT

                    f_size = 11
                    size_match = re.search(r"font-size:\s*(\d+)", full_style)
                    if size_match: f_size = int(size_match.group(1))

                    style = ParagraphStyle(
                        name="Dyn",
                        fontName="Helvetica-Bold" if isinstance(element, Tag) and element.name in ["h1", "h2"] else "Helvetica",
                        fontSize=f_size,
                        alignment=align,
                        leading=f_size * 1.2,
                        spaceAfter=0, spaceBefore=0
                    )

                    para = Paragraph(xml_text, style)
                    w, h = para.wrap(max_width, current_y)

                    if current_y - h < MARGIN_BOTTOM:
                        c.showPage(); num_pagina += 1; dibujar_encabezado(c, num_pagina)
                        current_y = height - MARGIN_TOP_OTHERS
                        w, h = para.wrap(max_width, current_y)

                    para.drawOn(c, LEFT_MARGIN, current_y - h)
                    current_y -= h 

        # --- DIBUJAR FIRMA (CENTRADA) ---
        if firma_base64:
            try:
                if "," in firma_base64: header, encoded = firma_base64.split(",", 1); img_data = base64.b64decode(encoded)
                else: img_data = base64.b64decode(firma_base64)

                img_reader = ImageReader(io.BytesIO(img_data))
                img_w, img_h = img_reader.getSize()
                
                # Tamaño máximo de la firma en el PDF
                MAX_W = 150 
                aspect = img_h / float(img_w)
                d_w = MAX_W; d_h = MAX_W * aspect
                
                # Verificar si cabe en la página
                if current_y - (d_h + 20) < MARGIN_BOTTOM:
                    c.showPage(); num_pagina += 1; dibujar_encabezado(c, num_pagina)
                    current_y = height - MARGIN_TOP_OTHERS
                
                current_y -= 20 # Espacio antes de la firma
                
                # --- CÁLCULO PARA CENTRAR ---
                # (Ancho Total de la Hoja - Ancho de la Firma) / 2
                centered_x = (width - d_w) / 2

                # Dibujamos usando la coordenada X centrada
                c.drawImage(img_reader, centered_x, current_y - d_h, width=d_w, height=d_h, mask='auto')
            except Exception as e:
                print("Error firma:", e)

        c.save()
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="application/pdf")
    except Exception as e:
        print("ERROR:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))