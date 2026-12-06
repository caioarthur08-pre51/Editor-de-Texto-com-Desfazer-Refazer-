import unittest

from dominio.editor import Editor
from tads.erros import PrecondicaoErro


class TestFluxoEdicao(unittest.TestCase):

    def setUp(self):
        self.editor = Editor()
        self.doc = self.editor.criar_documento(
            "Documento de teste"
        )

    def test_insercao_invalida_preserva_estado(self):
        self.editor.inserir_linha("Casa azul")

        revisao_anterior = self.doc.revisao

        with self.assertRaises(PrecondicaoErro):
            self.editor.inserir_linha(123)

        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertEqual(self.doc.numero_palavras, 2)
        self.assertEqual(len(self.doc.desfazer), 1)
        self.assertEqual(len(self.doc.refazer), 0)
        self.assertEqual(self.doc.revisao, revisao_anterior)

    
    def test_alteracao_invalida_preserva_historico(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.alterar_linha("Casa nova")
        self.editor.desfazer()

        revisao = self.doc.revisao
        undo = self.doc.desfazer.espiar()
        redo = self.doc.refazer.espiar()

        with self.assertRaises(PrecondicaoErro):
            self.editor.alterar_linha(123)

        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertEqual(self.doc.numero_palavras, 2)
        self.assertEqual(len(self.doc.desfazer), 1)
        self.assertEqual(len(self.doc.refazer), 1)
        self.assertIs(self.doc.desfazer.espiar(), undo)
        self.assertIs(self.doc.refazer.espiar(), redo)
        self.assertEqual(self.doc.revisao, revisao)

    
    def test_edicao_no_meio_e_deltas(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.mover_cursor("subir")

        # Inserção intermediária
        acao = self.editor.inserir_linha("Um novo jardim")

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Um novo jardim", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 7)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)

        self.assertEqual(
            (acao.tipo, acao.indice, acao.antes,
             acao.depois, acao.cursor_antes, acao.cursor_depois),
            ("inserir", 1, None, "Um novo jardim", 0, 1)
        )

        # Alteração intermediária
        acao = self.editor.alterar_linha("Jardim florido")

        self.assertEqual(self.doc.numero_palavras, 6)

        self.assertEqual(
            (acao.tipo, acao.indice, acao.antes,
             acao.depois, acao.cursor_antes, acao.cursor_depois),
            ("alterar", 1, "Um novo jardim",
             "Jardim florido", 1, 1)
        )

        # Remoção intermediária
        self.assertEqual(
            self.editor.apagar_linha(), "Jardim florido"
        )

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.assertEqual(
            self.doc.linhas.cursor.texto, "Árvore verde"
        )

        acao = self.doc.desfazer.espiar()

        self.assertEqual(
            (acao.tipo, acao.indice, acao.antes,
             acao.depois, acao.cursor_antes, acao.cursor_depois),
            ("apagar", 1, "Jardim florido", None, 1, 1)
        )

        self.assertEqual(len(self.doc.desfazer), 5)

    
    def test_remocao_da_unica_linha(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.apagar_linha()

        self.assertEqual(tuple(self.doc.linhas), ())
        self.assertIsNone(self.doc.linhas.cursor)
        self.assertEqual(self.doc.linhas.indice_cursor, -1)
        self.assertEqual(self.doc.numero_palavras, 0)

        revisao = self.doc.revisao

        with self.assertRaises(PrecondicaoErro):
            self.editor.apagar_linha()

        with self.assertRaises(PrecondicaoErro):
            self.editor.alterar_linha("Texto")

        self.assertEqual(len(self.doc.desfazer), 2)
        self.assertEqual(len(self.doc.refazer), 0)
        self.assertEqual(self.doc.revisao, revisao)


if __name__ == "__main__":
    unittest.main()