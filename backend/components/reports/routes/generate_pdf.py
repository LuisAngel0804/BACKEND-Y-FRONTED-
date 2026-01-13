import io
import re
import traceback
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from bs4 import BeautifulSoup, NavigableString


router_reports = APIRouter()


def clean_html_element(soup_element):
    """
    Limpia el HTML y ASEGURA que todas las etiquetas se cierren.
    """
    # 1. Iteramos sobre una COPIA de la lista (list(...)) para evitar errores al modificar el árbol
    for tag in list(soup_element.find_all(True)):
        s = tag.get('style', '').lower()
       
        # 2. Conversión de etiquetas (Span a B/U/I)
        if tag.name == 'span':
            if 'bold' in s or '700' in s: tag.name = 'b'
            elif 'underline' in s: tag.name = 'u'
            elif 'italic' in s: tag.name = 'i'
            else:
                tag.unwrap() # Si no es estilo de texto, quitamos la etiqueta pero dejamos el texto
                continue
       
        elif tag.name in ['strong', 'b']: tag.name = 'b'
        elif tag.name in ['em', 'i']: tag.name = 'i'
        elif tag.name == 'u': tag.name = 'u'
        elif tag.name == 'br': pass
        else:
            # Cualquier otra cosa (font, div, etc) se elimina la etiqueta
            tag.unwrap()
            continue


        # 3. Limpieza de atributos (para que no queden class="...", style="...")
        tag.attrs = {}


    # 4. TRUCO DE AUTO-REPARACIÓN (CRÍTICO)
    # Convertimos a string y volvemos a parsear con BeautifulSoup.
    # Esto obliga a BS4 a cerrar cualquier <b> o <u> que haya quedado abierto.
    raw_html = soup_element.decode_contents()
    soup_fixer = BeautifulSoup(raw_html, "html.parser")
    content = soup_fixer.decode_contents()
   
    # 5. Limpieza final de caracteres
    content = content.replace('\xa0', ' ').replace('&nbsp;', ' ')
    content = content.replace('&', '&amp;')
   
    return content


def get_marker(index, style_type):
    """Genera marcadores de lista (1., I., a., •)."""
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
    try:
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        num_pagina = 1


        nombre = report.get("nombre", "N/A")
        dni = report.get("dni", "N/A")
        fecha = report.get("fecha_nacimiento", "N/A")
        html_informe = report.get("html", "")


        def dibujar_encabezado(canvas_obj, p_num):
            if p_num == 1:
                canvas_obj.setFont("Helvetica-Bold", 20)
                canvas_obj.drawCentredString(width/2, height-50, "INFORME")
                canvas_obj.setFont("Helvetica", 11)
                canvas_obj.drawString(50, height-80, f"Nombre: {nombre}")
                canvas_obj.drawString(50, height-100, f"DNI: {dni}")
                canvas_obj.drawString(50, height-120, f"Fecha Nac: {fecha}")
                canvas_obj.line(50, height-130, width-50, height-130)
            canvas_obj.setFont("Helvetica", 9)
            canvas_obj.drawRightString(width-50, 30, f"Página {p_num}")


        dibujar_encabezado(c, num_pagina)
        current_y = height - 160
        max_width = width - 100
        MARGIN_BOTTOM = 60


        soup = BeautifulSoup(html_informe, "html.parser")


        # Usamos recursive=False para ir bloque por bloque
        for element in soup.find_all(True, recursive=False):
           
            # Ignorar scripts/estilos
            if element.name in ['script', 'style', 'meta', 'link']: continue
           
            # Salto de página manual
            if "mce-pagebreak" in (element.get("class") or []):
                c.showPage(); num_pagina += 1; current_y = height - 50; dibujar_encabezado(c, num_pagina)
                continue


            items = []
            if element.name in ["ul", "ol"]:
                p_style = element.get("style", "").lower()
                for i, li in enumerate(element.find_all("li")):
                    marker = "• "
                    if element.name == "ol": marker = get_marker(i + 1, p_style)
                    items.append((li, marker))
            else:
                items.append((element, ""))


            for item_soup, prefix in items:
                # --- AQUÍ OCURRE LA MAGIA DE LA LIMPIEZA ---
                clean_text = clean_html_element(item_soup)
                xml_text = f"{prefix}{clean_text}"
               
                # Si está vacío, saltamos
                if not xml_text.strip() or xml_text.strip() == prefix.strip(): continue


                # Estilos
                full_style = (item_soup.get("style") or "") + (element.get("style") or "")
                full_style = full_style.lower()
               
                align = TA_LEFT
                if "center" in full_style: align = TA_CENTER
                elif "right" in full_style: align = TA_RIGHT


                f_size = 11
                size_match = re.search(r'font-size:\s*(\d+)', full_style)
                if size_match: f_size = int(size_match.group(1))


                style = ParagraphStyle(
                    name="Dyn",
                    fontName="Helvetica-Bold" if element.name in ['h1','h2'] else "Helvetica",
                    fontSize=f_size,
                    alignment=align,
                    leading=f_size*1.3,
                    leftIndent=0
                )


                # Bloque Try-Catch por párrafo para evitar crash total
                try:
                    para = Paragraph(xml_text, style)
                    w, h = para.wrap(max_width, current_y)
                except Exception as e:
                    print(f"Error recuperando párrafo corrupto: {e}")
                    # Fallback: Imprimir texto plano sin formato si el XML falla
                    text_only = item_soup.get_text()
                    para = Paragraph(text_only, style)
                    w, h = para.wrap(max_width, current_y)


                if current_y - h < MARGIN_BOTTOM:
                    c.showPage(); num_pagina += 1; current_y = height - 50; dibujar_encabezado(c, num_pagina)
                    w, h = para.wrap(max_width, current_y)


                para.drawOn(c, 50, current_y - h)
                current_y -= (h + 8)


        c.showPage()
        c.save()
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="application/pdf")


    except Exception as e:
        print("-------------- ERROR CRÍTICO --------------")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))