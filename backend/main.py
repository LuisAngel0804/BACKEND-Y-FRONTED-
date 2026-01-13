from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# Asumiendo que tu router está en esta ruta
from components.reports.routes.generate_pdf import router_reports


app = FastAPI()

# Configuración CORS permisiva para desarrollo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], # Tu frontend
    allow_credentials=True,
    allow_methods=["*"], # Permite POST, OPTIONS, GET, etc.
    allow_headers=["*"],
)

app.include_router(router_reports, prefix="/reports", tags=["reports"])