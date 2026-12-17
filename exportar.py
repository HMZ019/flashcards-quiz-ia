import csv
import random
from pathlib import Path

from schemas import Deck


def embaralhar(deck: Deck, sorteio: random.Random | None = None) -> Deck:
    """Devolve uma cópia do deck com as alternativas em nova ordem."""
    sorteio = sorteio or random.Random()
    copia = deck.model_copy(deep=True)
    for questao in copia.questoes:
        certa = questao.alternativas[questao.indice_correto]
        sorteio.shuffle(questao.alternativas)
        questao.indice_correto = questao.alternativas.index(certa)
    return copia


def _celula(texto: str) -> str:
    # o Excel executa células que começam assim como fórmula
    return f"'{texto}" if texto.startswith(("=", "+", "-", "@")) else texto


def _salvar_csv(caminho: Path, cabecalho: list[str], linhas: list[list[str]]) -> None:
    # utf-8-sig e ";" fazem o Excel em português abrir com acentos e colunas certas
    with open(caminho, "w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(cabecalho)
        escritor.writerows([[_celula(c) for c in linha] for linha in linhas])


def salvar(deck: Deck, pasta: Path) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "deck.json").write_text(deck.model_dump_json(indent=2), encoding="utf-8")
    _salvar_csv(
        pasta / "flashcards.csv",
        ["pergunta", "resposta"],
        [[f.pergunta, f.resposta] for f in deck.flashcards],
    )
    _salvar_csv(
        pasta / "quiz.csv",
        ["enunciado", "A", "B", "C", "D", "correta", "explicacao"],
        [
            [q.enunciado, *q.alternativas, "ABCD"[q.indice_correto], q.explicacao]
            for q in deck.questoes
        ],
    )
