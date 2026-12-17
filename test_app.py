import os
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from schemas import Deck

DECK = Deck.model_validate(
    {
        "flashcards": [{"pergunta": "P?", "resposta": "R"}],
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


class TestApp(unittest.TestCase):
    def test_gera_e_corrige_o_quiz(self):
        ambiente = {"GEMINI_API_KEY": "falsa", "GEMINI_MODEL": "falso"}
        with (
            patch("gerador.gerar_deck", return_value=DECK),
            patch("dotenv.load_dotenv"),
            patch.dict(os.environ, ambiente),
        ):
            tela = AppTest.from_file("app.py", default_timeout=30).run()
            self.assertTrue(tela.button[0].disabled)  # sem texto não gera
            tela.text_area[0].input("Um texto").run()
            tela.button[0].click().run()
            self.assertEqual(len(tela.radio), 1)

            certa = tela.session_state["deck"].questoes[0].indice_correto
            tela.radio[0].set_value(certa).run()
            self.assertEqual(tela.success[0].value, "Certa!")
            self.assertFalse(tela.exception)


if __name__ == "__main__":
    unittest.main()
