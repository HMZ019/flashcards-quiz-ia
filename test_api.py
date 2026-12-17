import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import main
from test_entrada import criar_pdf
from test_gerador import VALIDO, ClienteFalso

CHAVE = {"X-Gemini-Key": "chave-secreta-123"}


class ErroDoGemini(Exception):
    def __init__(self, status):
        super().__init__(f"Error code: {status} - chave-secreta-123")
        self.status_code = status


class ClienteQueFalha:
    def __init__(self, status):
        self.erro = ErroDoGemini(status)
        self.interactions = self
        self.models = self

    def create(self, **_):
        raise self.erro

    def list(self, **_):
        raise self.erro


class ClienteDeModelos:
    def __init__(self):
        self.models = self

    def list(self, **_):
        return iter(["models/gemini"])


class TestApi(unittest.TestCase):
    def setUp(self):
        self.api = TestClient(main.app)

    def usar(self, cliente):
        criador = patch("main.criar_cliente", return_value=cliente)
        self.addCleanup(criador.stop)
        return criador.start()

    def test_sem_chave_nao_chama_o_gemini(self):
        criador = self.usar(ClienteFalso())
        resposta = self.api.post("/api/gerar", data={"texto": "Um texto", "n": 1})
        self.assertEqual(resposta.status_code, 401)
        criador.assert_not_called()

    def test_gera_a_partir_de_texto(self):
        cliente = ClienteFalso(VALIDO)
        criador = self.usar(cliente)
        resposta = self.api.post(
            "/api/gerar", data={"texto": "Um texto", "n": 1}, headers=CHAVE
        )
        self.assertEqual(resposta.status_code, 200)
        deck = resposta.json()["deck"]
        self.assertEqual(sorted(deck["questoes"][0]["alternativas"]), ["a", "b", "c", "d"])
        criador.assert_called_once_with("chave-secreta-123")
        self.assertIn("Um texto", cliente.pedidos[0]["input"])

    def test_gera_a_partir_de_pdf(self):
        cliente = ClienteFalso(VALIDO)
        self.usar(cliente)
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta, "a.pdf")
            criar_pdf(caminho, "Manaus fica no Amazonas")
            with open(caminho, "rb") as arquivo:
                resposta = self.api.post(
                    "/api/gerar",
                    data={"n": 1},
                    files={"arquivo": ("aula.pdf", arquivo, "application/pdf")},
                    headers=CHAVE,
                )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Manaus fica no Amazonas", cliente.pedidos[0]["input"])

    def test_recusa_arquivo_grande_e_tipo_errado(self):
        self.usar(ClienteFalso())
        grande = b"x" * (main.LIMITE_ARQUIVO + 1)
        casos = [("a.pdf", grande, 413), ("a.docx", b"oi", 415)]
        for nome, conteudo, status in casos:
            with self.subTest(nome):
                resposta = self.api.post(
                    "/api/gerar", files={"arquivo": (nome, conteudo)}, headers=CHAVE
                )
                self.assertEqual(resposta.status_code, status)

    def test_traduz_erros_do_gemini_sem_vazar_a_chave(self):
        for status_gemini, status_api in [(401, 401), (429, 429), (503, 503)]:
            with self.subTest(status_gemini):
                self.usar(ClienteQueFalha(status_gemini))
                resposta = self.api.post(
                    "/api/gerar", data={"texto": "Um texto"}, headers=CHAVE
                )
                self.assertEqual(resposta.status_code, status_api)
                self.assertNotIn("chave-secreta", resposta.text)

    def test_testar_chave(self):
        self.usar(ClienteDeModelos())
        self.assertEqual(self.api.post("/api/testar-chave", headers=CHAVE).status_code, 200)
        self.usar(ClienteQueFalha(401))
        self.assertEqual(self.api.post("/api/testar-chave", headers=CHAVE).status_code, 401)

    def test_exportar(self):
        resposta = self.api.post("/api/exportar/quiz.csv", json=json.loads(VALIDO))
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("attachment", resposta.headers["content-disposition"])
        self.assertTrue(resposta.content.startswith("\ufeffenunciado".encode()))
        self.assertEqual(self.api.post("/api/exportar/x.exe", json=json.loads(VALIDO)).status_code, 404)
        invalido = VALIDO.replace('"indice_correto": 0', '"indice_correto": 9')
        self.assertEqual(
            self.api.post("/api/exportar/deck.json", json=json.loads(invalido)).status_code, 422
        )


if __name__ == "__main__":
    unittest.main()
