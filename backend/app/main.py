from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.security import verificar_token
from app.schemas import TransaccionRequest, RespuestaAPI
from app.services import procesar_transaccion_con_ia
from app.investments import router as investments_router
from app.whatsapp_router import router as whatsapp_router

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Finanzas AI Backend",
    version="1.0.0",
    description="API para procesar transacciones en lenguaje natural, cotizaciones y sincronización con iOS."
)

allowed_origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()]
allow_all_origins = "*" in allowed_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all_origins else allowed_origins,
    allow_credentials=not allow_all_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = BASE_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/", include_in_schema=False)
def serve_home():
    index_file = BASE_DIR / "static" / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "Finanzas AI Backend activo. Ver /docs para la documentación."}


app.include_router(investments_router)
app.include_router(whatsapp_router)


@app.get("/health", tags=["Control"])
def health_check():
    return {
        "status": "healthy",
        "service": "finanzas-ai-backend",
        "version": "1.0.0"
    }


@app.post(
    "/procesar-transaccion",
    response_model=RespuestaAPI,
    dependencies=[Depends(verificar_token)],
    tags=["Transacciones"]
)
def procesar_transaccion(payload: TransaccionRequest):
    if not payload.texto or not payload.texto.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El texto no puede estar vacío"
        )

    return procesar_transaccion_con_ia(payload)
