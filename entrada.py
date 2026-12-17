from pathlib import Path

from pypdf import PdfReader


def ler_entrada(caminho: Path) -> str:
    """Lê o texto de um .txt (UTF-8) ou de um .pdf."""
    if caminho.suffix.lower() != ".pdf":
        return caminho.read_text(encoding="utf-8-sig")

    paginas = PdfReader(caminho).pages
    texto = "\n".join(pagina.extract_text() for pagina in paginas).strip()
    if not texto:
        raise ValueError("o PDF não tem texto para copiar (deve ser escaneado)")
    return texto
