import { useEffect, useState, useRef } from "react";
import { apiLocal } from "../../api/axios";
import "./LoginPage.css";

function LoginPage() {
  const [paciente, setPaciente] = useState({
    nombre: "", dni: "", fecha_nacimiento: "",
  });
  
  // Estado para la firma
  const [firma, setFirma] = useState(null); 
  const fileInputRef = useRef(null); 
  const isModifyingPages = useRef(false);

  const handleInputChange = (e) => {
    setPaciente({ ...paciente, [e.target.name]: e.target.value });
  };

  const handleFirmaUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => setFirma(reader.result);
      reader.readAsDataURL(file);
    }
  };

  const triggerFileInput = () => {
    fileInputRef.current.click();
  };

  useEffect(() => {
    const script = document.createElement("script");
    script.src = "https://cdn.tiny.cloud/1/pqbfstdhviftgvb3w2isbl7htovo5so5ui9o08w14pds71wx/tinymce/6/tinymce.min.js";
    script.referrerPolicy = "origin";

    script.onload = () => {
      window.tinymce.init({
        selector: "#editor",
        menubar: false,
        branding: false,
        promotion: false,
        plugins: ["lists", "advlist", "autolink", "link", "table", "fullscreen"],
        toolbar: "undo redo | blocks fontfamily fontsize | bold italic underline | alignleft aligncenter alignright | bullist numlist",
        height: "100%", // Ocupa el espacio disponible del contenedor
        
        content_style: `
          html, body { background: #e5e5e5; padding: 0; margin: 0; }
          .document { padding: 40px 0; display: flex; flex-direction: column; align-items: center; counter-reset: page-num; }
          
          .page { 
            width: 794px; height: 1123px; padding: 80px; 
            background: white; font-family: "Helvetica", Arial, sans-serif; 
            font-size: 11pt; box-shadow: 0 0 20px rgba(0,0,0,0.25); 
            margin-bottom: 30px; overflow: hidden; box-sizing: border-box; 
            position: relative; counter-increment: page-num; 
          }
          .page:first-child {
            padding-top: 220px; 
            background-image: linear-gradient(to bottom, #fafafa 219px, transparent 220px);
            border-top: 1px dashed #ddd; 
          }
          .page::after {
            content: "Página " counter(page-num); position: absolute; bottom: 30px; right: 50px; font-size: 10pt; color: #888; pointer-events: none;
          }
          .page p { margin: 0 !important; padding: 0 !important; line-height: 1.2; } 
        `,
        setup: (editor) => {
          
          const initDoc = () => {
             const content = editor.getContent();
             if (!content.includes('class="page"')) {
                editor.setContent('<div class="document"><div class="page"><p>&nbsp;</p></div></div>');
             }
          };

          editor.on("init", () => { initDoc(); });
          editor.on("keyup", () => {
             const doc = editor.dom.select('.page');
             if (doc.length === 0) initDoc();
          });

          // Lógica de paginación robusta
          const paginate = () => {
            if (isModifyingPages.current) return;
            
            const body = editor.getBody();
            const doc = body.querySelector(".document");
            if (!doc) return;

            let pages = doc.querySelectorAll(".page");

            for (let i = 0; i < pages.length; i++) {
                let currentPage = pages[i];
                let loopGuard = 0;

                while (currentPage.scrollHeight > currentPage.clientHeight + 20 && loopGuard < 1000) {
                    loopGuard++;
                    isModifyingPages.current = true;

                    let nextPage = pages[i + 1];
                    if (!nextPage) {
                        nextPage = editor.dom.create("div", { class: "page" });
                        nextPage.innerHTML = "<p>&nbsp;</p>";
                        doc.appendChild(nextPage);
                        pages = doc.querySelectorAll(".page"); 
                    }

                    let lastNode = currentPage.lastChild;
                    if (lastNode) {
                        if (nextPage.firstChild) nextPage.insertBefore(lastNode, nextPage.firstChild);
                        else nextPage.appendChild(lastNode);
                        
                        const range = editor.dom.createRng();
                        range.selectNodeContents(nextPage);
                        range.collapse(false);
                        editor.selection.setRng(range);
                    } else {
                        break; 
                    }
                }
            }
            setTimeout(() => { isModifyingPages.current = false; }, 50);
          };

          editor.on("PastePostProcess", () => { 
              setTimeout(() => {
                  paginate();
                  const lastPage = editor.dom.select('.page:last-child')[0];
                  if(lastPage) lastPage.scrollIntoView({ behavior: "smooth", block: "center" });
              }, 100); 
          });

          editor.on("keydown", (e) => {
            if (e.keyCode === 13) setTimeout(paginate, 10);
            
            if (e.keyCode === 8 || e.keyCode === 46) {
              const node = editor.selection.getNode();
              const currentPage = editor.dom.getParent(node, ".page");
              if (!currentPage) return;
              
              const isFirstPage = !currentPage.previousElementSibling;
              if (isFirstPage) {
                const txt = currentPage.innerText.replace(/\n/g, '').trim();
                if (txt.length === 0 && e.keyCode === 8) {
                    e.preventDefault(); e.stopPropagation(); return false;
                }
                return; 
              }

              if (currentPage.innerText.trim() === "") {
                e.preventDefault();
                isModifyingPages.current = true;
                const prevPage = currentPage.previousElementSibling;
                currentPage.remove();
                if (prevPage) {
                    editor.selection.select(prevPage, true);
                    editor.selection.collapse(false);
                }
                setTimeout(() => { isModifyingPages.current = false; }, 200);
              }
            }
          });
          editor.on("input", paginate);
          editor.on("keyup", (e) => {
              if (e.keyCode !== 8 && e.keyCode !== 46 && e.keyCode !== 13) paginate();
          });
        },
      });
    };
    document.body.appendChild(script);
    return () => { if (window.tinymce) window.tinymce.remove(); };
  }, []);

  const handleFinishReport = async () => {
    const editor = window.tinymce.get("editor");
    if (!editor) return;
    
    const doc = new DOMParser().parseFromString(editor.getContent(), "text/html");
    const pages = doc.querySelectorAll(".page");
    if (pages.length > 1) {
        const lastPage = pages[pages.length - 1];
        if (!lastPage.innerText.trim()) lastPage.remove();
    }
    
    try {
      const response = await apiLocal.post("/reports/generate-pdf", {
        nombre: paciente.nombre,
        dni: paciente.dni,
        fecha_nacimiento: paciente.fecha_nacimiento,
        html: doc.body.innerHTML,
        firma: firma 
      }, { responseType: "blob" });

      const fileURL = URL.createObjectURL(new Blob([response.data], { type: "application/pdf" }));
      window.open(fileURL, "_blank");
    } catch (error) {
      console.error(error);
      alert("Error al generar PDF");
    }
  };

  return (
    <div className="login-container">
      
      <div className="patient-form-header">
        <input type="text" name="nombre" placeholder="Nombre completo" onChange={handleInputChange} />
        <input type="text" name="dni" placeholder="DNI" onChange={handleInputChange} />
        <input type="date" name="fecha_nacimiento" onChange={handleInputChange} />
      </div>

      <textarea id="editor"></textarea>

      {/* AQUÍ ESTÁ EL CAMBIO DE BOTONES FLOTANTES */}
      <div className="floating-actions">
        
        {/* Input oculto para subir archivo */}
        <input 
          type="file" 
          ref={fileInputRef} 
          style={{ display: "none" }} 
          accept="image/*" 
          onChange={handleFirmaUpload} 
        />
        
        {/* Previsualización si existe firma (encima de los botones) */}
        {firma && <img src={firma} alt="Firma" className="signature-preview" />}

        {/* Botón Subir Firma (Arriba) */}
        <button onClick={triggerFileInput} className="btn-signature">
          <span style={{ fontSize: "18px" }}>✍️</span> Subir Firma
        </button>

        {/* Botón Terminar Informe (Abajo) */}
        <button onClick={handleFinishReport} className="btn-finish">
          Terminar Informe
        </button>
      </div>

    </div>
  );
}

export default LoginPage;