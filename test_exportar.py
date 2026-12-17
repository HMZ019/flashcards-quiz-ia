import csv
import random
import tempfile
import unittest
from pathlib import Path

from exportar import embaralhar, salvar
from schemas import Deck

DECK = Deck.model_validate(
    {
        "flashcards": [{"pergunta": "=1+1", "resposta": "ção; com ponto e vírgula"}],
        "questoes": [
            {
                "enunciado": "E?",
                "alternativas": ["certa", "b", "c", "d"],
                "indice_correto": 0,
                "explicacao": "X",
            }
        ],
    }
)


class TestExportar(unittest.TestCase):
    def test_embaralhar_mantem_a_resposta_certa(self):
        posicoes = set()
        for semente in range(50):
            questao = embaralhar(DECK, random.Random(semente)).questoes[0]
            self.assertEqual(questao.alternativas[questao.indice_correto], "certa")
            self.assertEqual(sorted(questao.alternativas), ["b", "c", "certa", "d"])
            posicoes.add(questao.indice_correto)
        self.assertEqual(posicoes, {0, 1, 2, 3})
        self.assertEqual(DECK.questoes[0].alternativas[0], "certa")  # original intacto

    def test_salvar_json_e_csv(self):
        with tempfile.TemporaryDirectory() as pasta:
            salvar(DECK, Path(pasta))
            json_salvo = Path(pasta, "deck.json").read_text(encoding="utf-8")
            self.assertEqual(Deck.model_validate_json(json_salvo), DECK)
            with open(Path(pasta, "flashcards.csv"), encoding="utf-8-sig", newline="") as f:
                linhas = list(csv.reader(f, delimiter=";"))
            self.assertEqual(linhas[1], ["'=1+1", "ção; com ponto e vírgula"])
            with open(Path(pasta, "quiz.csv"), encoding="utf-8-sig", newline="") as f:
                linhas = list(csv.reader(f, delimiter=";"))
            self.assertEqual(linhas[1], ["E?", "certa", "b", "c", "d", "A", "X"])


if __name__ == "__main__":
    unittest.main()
