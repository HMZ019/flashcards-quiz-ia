import os
import re
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from google import genai

from cartoes import cartoes_html
from entrada import ler_entrada
from exportar import embaralhar, salvar
from gerador import LIMITE_CARACTERES, MAXIMO_POR_CHAMADA, gerar_deck


def seguro(texto: str) -> str:
    """A saída do modelo não é confiável: mostra sem interpretar Markdown."""
    return re.sub(r"([\\`*_{}\[\]()<>#+\-.!|~:$])", r"\\\1", texto)


def ler_envio(envio) -> str:
    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta, "envio" + Path(envio.name).suffix.lower())
        caminho.write_bytes(envio.getvalue())
        return ler_entrada(caminho)


def arquivos_para_baixar(deck) -> dict[str, bytes]:
    with tempfile.TemporaryDirectory() as pasta:
        salvar(deck, Path(pasta))
        return {a.name: a.read_bytes() for a in Path(pasta).iterdir()}


st.set_page_config(page_title="Flashcards e Quiz com IA", page_icon="🧠")
st.title("🧠 Flashcards e Quiz com IA")
st.caption("Não envie dados pessoais: o plano gratuito do Gemini pode usar o conteúdo.")

envio = st.file_uploader("Envie um PDF ou TXT", type=["pdf", "txt"])
digitado = st.text_area("Ou cole o texto aqui", height=200, disabled=envio is not None)
n = st.slider("Flashcards e questões", 1, MAXIMO_POR_CHAMADA, 3)

texto = digitado
if envio is not None:
    try:
        texto = ler_envio(envio)
    except Exception as erro:
        st.error(f"Erro ao ler o arquivo: {erro}")
        st.stop()
    with st.expander("Ver o texto que será enviado"):
        st.text(texto[:LIMITE_CARACTERES])

if len(texto) > LIMITE_CARACTERES:
    st.warning(f"Só os primeiros {LIMITE_CARACTERES} caracteres serão usados.")

if st.button("Gerar", type="primary", disabled=not texto.strip()):
    load_dotenv(override=True)
    chave = os.getenv("GEMINI_API_KEY")
    modelo = os.getenv("GEMINI_MODEL")
    if not chave or not modelo:
        st.error("Preencha GEMINI_API_KEY e GEMINI_MODEL no arquivo .env")
        st.stop()
    try:
        with st.spinner("Gerando..."):
            deck = gerar_deck(
                texto[:LIMITE_CARACTERES], genai.Client(api_key=chave), modelo, n
            )
    except Exception as erro:
        st.error(f"Erro: {erro}")
        st.stop()
    st.session_state.deck = embaralhar(deck)
    # chave nova para o quiz não herdar as respostas do anterior
    st.session_state.rodada = st.session_state.get("rodada", 0) + 1

deck = st.session_state.get("deck")
if deck:
    st.info("Confira as respostas: a IA pode errar.")

    aba_cartoes, aba_quiz, aba_baixar = st.tabs(["Flashcards", "Quiz", "Baixar"])

    with aba_cartoes:
        st.html(cartoes_html(deck.flashcards))

    with aba_quiz:
        total = len(deck.questoes)
        acertos = sum(
            st.session_state.get(f"q{st.session_state.rodada}-{numero}")
            == questao.indice_correto
            for numero, questao in enumerate(deck.questoes, 1)
        )
        st.progress(acertos / total, text=f"Acertos: {acertos} de {total}")

        for numero, questao in enumerate(deck.questoes, 1):
            st.markdown(f"**Questão {numero}:** {seguro(questao.enunciado)}")
            escolha = st.radio(
                f"Alternativas da questão {numero}",
                range(4),
                format_func=lambda i: seguro(questao.alternativas[i]),
                index=None,
                key=f"q{st.session_state.rodada}-{numero}",
                label_visibility="collapsed",
            )
            if escolha is not None:
                if escolha == questao.indice_correto:
                    st.success("Certa!")
                else:
                    certa = questao.alternativas[questao.indice_correto]
                    st.error(f"Errada. A certa é: {seguro(certa)}")
                st.markdown(seguro(questao.explicacao))

    with aba_baixar:
        for nome, dados in arquivos_para_baixar(deck).items():
            st.download_button(f"Baixar {nome}", dados, file_name=nome, on_click="ignore")
