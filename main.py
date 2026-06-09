from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from scraper import extract_seo_data
import httpx

# Inicializamos la API
app = FastAPI(
    title="SEO & Article Extractor API",
    description="API diseñada para extraer texto, metadatos y análisis de lectura de cualquier URL. Ideal para desarrolladores y analistas SEO.",
    version="1.0.0"
)

# Definimos el formato de los datos que el usuario nos tiene que enviar
class URLRequest(BaseModel):
    url: str

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "Bienvenido a la API de Extracción SEO. Usa el endpoint POST /extract para empezar."
    }

@app.post("/extract")
async def extract_data(request: URLRequest):
    """
    Recibe una URL y devuelve sus datos SEO fundamentales.
    """
    try:
        if not request.url.startswith("http://") and not request.url.startswith("https://"):
            raise HTTPException(status_code=400, detail="La URL debe comenzar con http:// o https://")
            
        data = await extract_seo_data(request.url)
        return {"success": True, "data": data}
        
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"El servidor de destino rechazó la conexión.")
    except httpx.RequestError as e:
        raise HTTPException(status_code=400, detail=f"No se pudo conectar a la URL proporcionada.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno al procesar la página: {str(e)}")
