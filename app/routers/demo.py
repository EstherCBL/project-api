from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter()

PAGINA = Path(__file__).resolve().parent.parent / "static" / "demo.html"


# página de demonstração: dispara as requisições de verdade e mostra as respostas na tela
@router.get("/demo", include_in_schema=False)
def demo():
    return FileResponse(PAGINA, media_type="text/html")
