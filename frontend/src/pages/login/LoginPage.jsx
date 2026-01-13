import { useEffect, useState } from "react";
import { apiLocal } from "../../api/axios";
import "./LoginPage.css";

function LoginPage() {
  const [paciente, setPaciente] = useState({
    nombre: "",
    dni: "",
    fecha_nacimiento: ""
  });

  const handleInputChange = (e) => {
    setPaciente({ ...paciente, [e.target.name]: e.target.value });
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
        height: "80vh",
        plugins: ["lists", "advlist", "checklist", "autolink", "link", "table", "pagebreak", "fullscreen", "code"],
        toolbar: "undo redo | blocks fontfamily fontsize | bold italic underline | alignleft aligncenter alignright | bullist numlist | pagebreak | removeformat",
        content_style: `
          html { background: #f0f0f0; }
          body { 
            font-family: "Times New Roman"; 
            font-size: 12pt; 
            width: 794px; 
            min-height: 1123px; 
            margin: 20px auto; 
            padding: 70px; 
            background: white; 
            box-shadow: 0 0 25px rgba(0,0,0,0.2); 
          }
        `
      });
    };
    document.body.appendChild(script);

    return () => {
      if (window.tinymce) window.tinymce.remove();
    };
  }, []);

  const handleFinishReport = async () => {
    const editor = window.tinymce.get("editor");
    if (!editor) return;

    const reportData = {
      nombre: paciente.nombre,
      dni: paciente.dni,
      fecha_nacimiento: paciente.fecha_nacimiento,
      html: editor.getContent(),
    };
    
    try {
      const response = await apiLocal.post("/reports/generate-pdf", reportData, {
        responseType: "blob",
      });

      const file = new Blob([response.data], { type: "application/pdf" });
      const fileURL = URL.createObjectURL(file);
      window.open(fileURL, "_blank"); // Abre el PDF en pestaña nueva

    } catch (error) {
      console.error(error);
      alert("Error al generar el PDF");
    }
  };

  return (
    <div className="login-container">
      {/* Sección de datos del paciente */}
      <div className="patient-form-header">
        <input type="text" name="nombre" placeholder="Nombre completo" onChange={handleInputChange} />
        <input type="text" name="dni" placeholder="DNI" onChange={handleInputChange} />
        <input type="date" name="fecha_nacimiento" onChange={handleInputChange} />
      </div>

      <textarea id="editor"></textarea>

      <button onClick={handleFinishReport} className="btn-finish">
        Terminar Informe
      </button>
    </div>
  );
}

export default LoginPage;