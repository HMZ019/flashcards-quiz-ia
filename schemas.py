from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field, field_validator


def _nao_vazio(texto: str) -> str:
    texto = texto.strip()
    if not texto:
        raise ValueError("o texto não pode ser vazio")
    return texto


Texto = Annotated[str, AfterValidator(_nao_vazio)]


class Flashcard(BaseModel):
    pergunta: Texto
    resposta: Texto


class QuizQuestion(BaseModel):
    enunciado: Texto
    alternativas: list[Texto] = Field(min_length=4, max_length=4)
    indice_correto: int = Field(ge=0, le=3)
    explicacao: Texto

    @field_validator("alternativas")
    @classmethod
    def sem_repetidas(cls, alternativas: list[str]) -> list[str]:
        if len({a.casefold() for a in alternativas}) != len(alternativas):
            raise ValueError("há alternativas repetidas")
        return alternativas


class Deck(BaseModel):
    flashcards: list[Flashcard] = Field(min_length=1)
    questoes: list[QuizQuestion] = Field(min_length=1)
