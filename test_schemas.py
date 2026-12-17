import unittest

from pydantic import ValidationError

from schemas import Deck, Flashcard, QuizQuestion


def questao(**mudancas):
    dados = {
        "enunciado": "Qual é a capital do Amazonas?",
        "alternativas": ["Manaus", "Belém", "Macapá", "Boa Vista"],
        "indice_correto": 0,
        "explicacao": "Manaus é a capital do Amazonas.",
    }
    return dados | mudancas


class TestSchemas(unittest.TestCase):
    def test_deck_valido(self):
        deck = Deck.model_validate(
            {"flashcards": [{"pergunta": "P?", "resposta": "R"}], "questoes": [questao()]}
        )
        self.assertEqual(deck.questoes[0].alternativas[0], "Manaus")

    def test_recusa_questao_invalida(self):
        casos = {
            "índice 4": {"indice_correto": 4},
            "índice -1": {"indice_correto": -1},
            "3 alternativas": {"alternativas": ["a", "b", "c"]},
            "5 alternativas": {"alternativas": ["a", "b", "c", "d", "e"]},
            "repetidas": {"alternativas": ["Manaus", " manaus ", "c", "d"]},
            "alternativa vazia": {"alternativas": ["a", "b", "c", "  "]},
            "enunciado vazio": {"enunciado": " "},
        }
        for nome, mudanca in casos.items():
            with self.subTest(nome), self.assertRaises(ValidationError):
                QuizQuestion.model_validate(questao(**mudanca))

    def test_recusa_flashcard_vazio(self):
        with self.assertRaises(ValidationError):
            Flashcard(pergunta="", resposta="R")

    def test_recusa_deck_vazio(self):
        with self.assertRaises(ValidationError):
            Deck(flashcards=[], questoes=[])


if __name__ == "__main__":
    unittest.main()
