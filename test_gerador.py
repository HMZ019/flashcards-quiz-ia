import json
import unittest
from types import SimpleNamespace

from gerador import gerar_deck

VALIDO = json.dumps(
    {
        "flashcards": [{"pergunta": "P?", "resposta": "R"}],
        "questoes": [
            {
                "enunciado": "E?",
                "alternativas": ["a", "b", "c", "d"],
                "indice_correto": 0,
                "explicacao": "X",
            }
        ],
    }
)
INVALIDO = VALIDO.replace('"indice_correto": 0', '"indice_correto": 7')


class ClienteFalso:
    """Imita client.interactions.create sem chamar a API."""

    def __init__(self, *respostas):
        self.respostas = list(respostas)
        self.pedidos = []
        self.interactions = self

    def create(self, **pedido):
        self.pedidos.append(pedido)
        return SimpleNamespace(output_text=self.respostas.pop(0))


class TestGerador(unittest.TestCase):
    def test_reenvia_o_erro_e_aceita_a_correcao(self):
        cliente = ClienteFalso(INVALIDO, VALIDO)
        deck = gerar_deck("texto", cliente, "modelo", n=1)
        self.assertEqual(deck.questoes[0].indice_correto, 0)
        self.assertIn("indice_correto", cliente.pedidos[1]["input"])
        self.assertFalse(cliente.pedidos[0]["store"])

    def test_desiste_apos_tres_tentativas(self):
        cliente = ClienteFalso(INVALIDO, INVALIDO, INVALIDO)
        with self.assertRaises(ValueError):
            gerar_deck("texto", cliente, "modelo", n=1)
        self.assertEqual(len(cliente.pedidos), 3)

    def test_recusa_quantidade_errada(self):
        cliente = ClienteFalso(VALIDO, VALIDO, VALIDO)
        with self.assertRaises(ValueError):
            gerar_deck("texto", cliente, "modelo", n=2)

    def test_recusa_entrada_ruim_sem_chamar_a_api(self):
        for texto, n in [("  ", 1), ("a" * 20_001, 1), ("texto", 6)]:
            cliente = ClienteFalso()
            with self.assertRaises(ValueError):
                gerar_deck(texto, cliente, "modelo", n=n)
            self.assertEqual(cliente.pedidos, [])


if __name__ == "__main__":
    unittest.main()
