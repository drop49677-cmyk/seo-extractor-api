import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any

async def extract_seo_data(url: str) -> Dict[str, Any]:
    """
    Descarga una página web y extrae sus metadatos importantes.
    """
    # Usamos un cliente asíncrono para que la API sea súper rápida y maneje
    # múltiples peticiones simultáneamente.
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        # Añadimos un User-Agent genérico para evitar ser bloqueados por medidas anti-bot básicas
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = await client.get(url, headers=headers)
        response.raise_for_status()

    # Analizamos el HTML con BeautifulSoup
    soup = BeautifulSoup(response.text, "html.parser")

    # 1. Extraer Título
    title = soup.title.string if soup.title else ""

    # 2. Extraer Meta Description
    meta_desc = soup.find("meta", attrs={"name": "description"})
    if not meta_desc:
        meta_desc = soup.find("meta", attrs={"property": "og:description"})
    description = meta_desc["content"] if meta_desc and "content" in meta_desc.attrs else ""

    # 3. Extraer Texto Principal
    # Buscamos todos los párrafos de texto
    paragraphs = soup.find_all("p")
    text_content = " ".join([p.get_text(strip=True) for p in paragraphs])
    
    # 4. Métricas de palabras
    word_count = len(text_content.split())
    # Asumimos una velocidad de lectura promedio de 200 palabras por minuto
    estimated_reading_time_min = max(1, word_count // 200)

    # 5. Conteo de Enlaces
    total_links = len(soup.find_all('a', href=True))

    return {
        "url": url,
        "title": title.strip() if title else "Sin título",
        "description": description.strip() if description else "Sin descripción",
        "word_count": word_count,
        "estimated_reading_time_minutes": estimated_reading_time_min,
        "text_preview": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "total_links_found": total_links
    }
