"""API web: recebe texto ou arquivo e a chave do visitante, devolve o deck.

A chave chega no cabeçalho X-Gemini-Key, é usada só nesse pedido e nunca
é gravada, registrada ou devolvida nas mensagens de erro.
"""

import os
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import Response
from google import genai
from google.genai import types

from entrada import ler_entrada
from exportar import embaralhar, salvar
from gerador import LIMITE_CARACTERES, MAXIMO_POR_CHAMADA, gerar_deck
from schemas import Deck

LIMITE_ARQUIVO = 4 * 1024 * 1024  # abaixo do limite de pedido da Vercel
MODELOS = [os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
# 60 s por chamada e só 1 nova tentativa: o modelo reserva entra no lugar da espera
OPCOES_HTTP = types.HttpOptions(
    timeout=60_000, retry_options=types.HttpRetryOptions(attempts=2, max_delay=2)
)
TIPOS = {
    "deck.json": "application/json",
    "flashcards.csv": "text/csv; charset=utf-8",
    "quiz.csv": "text/csv; charset=utf-8",
}

app = FastAPI(
    title="Flashcards e Quiz com IA", docs_url="/api/docs", openapi_url="/api/openapi.json"
)

Chave = Annotated[str | None, Header(alias="X-Gemini-Key")]


def criar_cliente(chave: str):
    return genai.Client(api_key=chave, http_options=OPCOES_HTTP)


def exigir_chave(chave: str | None) -> str:
    if not chave or not chave.strip():
        raise HTTPException(401, "Informe sua chave do Gemini.")
    return chave.strip()


def erro_do_gemini(erro: Exception) -> HTTPException:
    """Traduz o erro do SDK sem repassar o texto original, que pode conter dados."""
    status = getattr(erro, "status_code", None) or getattr(erro, "code", None)
    if status in (401, 403) or (status == 400 and "API key" in str(erro)):
        return HTTPException(401, "Chave do Gemini inválida ou sem permissão.")
    if status == 429:
        return HTTPException(429, "Sua chave atingiu o limite de uso. Espere um pouco.")
    if isinstance(status, int) and status >= 500:
        return HTTPException(503, "O Gemini está sobrecarregado. Tente de novo em alguns minutos.")
    return HTTPException(502, "Não foi possível falar com o Gemini. Tente de novo.")


def ler_arquivo(arquivo: UploadFile) -> str:
    extensao = Path(arquivo.filename or "").suffix.lower()
    if extensao not in (".pdf", ".txt"):
        raise HTTPException(415, "Envie um arquivo PDF ou TXT.")
    conteudo = arquivo.file.read(LIMITE_ARQUIVO + 1)
    if len(conteudo) > LIMITE_ARQUIVO:
        raise HTTPException(413, "O arquivo passa de 4 MB.")
    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta, "envio" + extensao)
        caminho.write_bytes(conteudo)
        try:
            return ler_entrada(caminho)
        except ValueError as erro:  # PDF escaneado ou texto fora de UTF-8
            raise HTTPException(422, str(erro)) from None
        except Exception:
            raise HTTPException(422, "Não consegui ler esse arquivo.") from None


@app.post("/api/gerar")
def gerar(
    chave: Chave = None,
    texto: Annotated[str, Form()] = "",
    n: Annotated[int, Form(ge=1, le=MAXIMO_POR_CHAMADA)] = 3,
    arquivo: Annotated[UploadFile | None, File()] = None,
):
    chave = exigir_chave(chave)
    if arquivo is not None:
        texto = ler_arquivo(arquivo)
    if not texto.strip():
        raise HTTPException(422, "Cole um texto ou envie um arquivo.")

    aviso = None
    if len(texto) > LIMITE_CARACTERES:
        aviso = f"Só os primeiros {LIMITE_CARACTERES} caracteres foram usados."
        texto = texto[:LIMITE_CARACTERES]

    try:
        deck = gerar_deck(texto, criar_cliente(chave), MODELOS, n)
    except ValueError:
        raise HTTPException(
            502, "A IA devolveu respostas fora do formato. Tente de novo."
        ) from None
    except Exception as erro:
        raise erro_do_gemini(erro) from None
    return {"deck": embaralhar(deck).model_dump(), "aviso": aviso}


@app.post("/api/testar-chave")
def testar_chave(chave: Chave = None):
    chave = exigir_chave(chave)
    cliente = criar_cliente(chave)  # guardado: se for descartado, o SDK fecha a conexão
    try:
        next(iter(cliente.models.list()), None)
    except Exception as erro:
        raise erro_do_gemini(erro) from None
    return {"ok": True}


@app.post("/api/exportar/{nome}")
def exportar(nome: str, deck: Deck):
    if nome not in TIPOS:
        raise HTTPException(404, "Arquivo desconhecido.")
    with tempfile.TemporaryDirectory() as pasta:
        salvar(deck, Path(pasta))
        conteudo = Path(pasta, nome).read_bytes()
    return Response(
        conteudo,
        media_type=TIPOS[nome],
        headers={"Content-Disposition": f'attachment; filename="{nome}"'},
    )


# A tela (build do Vite) é servida pelo mesmo app; as rotas /api têm prioridade.
app.frontend("/", directory=Path(__file__).parent / "web" / "dist", check_dir=False)
