import unittest
from dominio.editor import Editor


class TestBuscaSegueTokenizacao(unittest.TestCase):
    def test_busca_segue_a_tokenizacao(self):
        editor = Editor()
        editor.criar_documento("Ensaio", "Pessoa fictícia")
        editor.inserir_linha("Casa árvore arvore casa-azul")
        self.assertEqual(len(tuple(editor.localizar("casa"))), 1)
        self.assertEqual(len(tuple(editor.localizar("árvore"))), 1)
        self.assertEqual(len(tuple(editor.localizar("arvore"))), 1)
        self.assertEqual(len(tuple(editor.localizar("casa-azul"))), 1)


if __name__ == "__main__":
    unittest.main()