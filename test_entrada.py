import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from entrada import ler_entrada


def criar_pdf(caminho: Path, frase: str = "") -> None:
    escritor = PdfWriter()
    pagina = escritor.add_blank_page(width=300, height=300)
    if frase:
        fonte = DictionaryObject(
            {
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }
        )
        pagina[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): fonte})}
        )
        conteudo = DecodedStreamObject()
        conteudo.set_data(f"BT /F1 12 Tf 20 200 Td ({frase}) Tj ET".encode())
        pagina.replace_contents(conteudo)
    escritor.write(caminho)


class TestEntrada(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)

    def test_le_texto_do_pdf(self):
        criar_pdf(self.pasta / "a.pdf", "Manaus fica no Amazonas")
        self.assertEqual(ler_entrada(self.pasta / "a.pdf"), "Manaus fica no Amazonas")

    def test_recusa_pdf_sem_texto(self):
        criar_pdf(self.pasta / "b.pdf")
        with self.assertRaisesRegex(ValueError, "escaneado"):
            ler_entrada(self.pasta / "b.pdf")

    def test_le_txt(self):
        (self.pasta / "c.txt").write_text("ação", encoding="utf-8-sig")
        self.assertEqual(ler_entrada(self.pasta / "c.txt"), "ação")


if __name__ == "__main__":
    unittest.main()
