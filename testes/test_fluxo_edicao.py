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

    
    def test_undo_redo_sequencial_e_nova_edicao(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.mover_cursor("subir")

        acao = self.editor.alterar_linha("Casa nova florida")

        # Desfazer alteração
        self.editor.desfazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertIs(self.doc.refazer.espiar(), acao)
        self.assertEqual(len(self.doc.desfazer), 2)

        # Refazer alteração
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa nova florida", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 5)
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertIs(self.doc.desfazer.espiar(), acao)
        self.assertEqual(len(self.doc.refazer), 0)

        # Desfazer e realizar uma nova edição
        self.editor.desfazer()
        self.editor.inserir_linha("Novo jardim")

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Novo jardim", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 6)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.assertEqual(len(self.doc.desfazer), 3)
        self.assertEqual(len(self.doc.refazer), 0)

        # A alteração anterior não pode mais ser refeita
        with self.assertRaises(PrecondicaoErro):
            self.editor.refazer()

    
    def test_historico_lifo_ate_esvaziar_e_reconstruir(self):
        primeira = self.editor.inserir_linha("Casa azul")
        segunda = self.editor.inserir_linha("Árvore verde")

        # Desfazer a segunda inserção
        self.editor.desfazer()

        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.numero_palavras, 2)
        self.assertIs(self.doc.refazer.espiar(), segunda)

        # Desfazer a primeira inserção
        self.editor.desfazer()

        self.assertEqual(tuple(self.doc.linhas), ())
        self.assertEqual(self.doc.numero_palavras, 0)
        self.assertEqual(self.doc.linhas.indice_cursor, -1)
        self.assertIs(self.doc.refazer.espiar(), primeira)
        self.assertEqual(len(self.doc.desfazer), 0)

        # Tentar desfazer com a pilha vazia
        revisao = self.doc.revisao

        with self.assertRaises(PrecondicaoErro):
            self.editor.desfazer()

        self.assertEqual(self.doc.revisao, revisao)
        self.assertEqual(len(self.doc.refazer), 2)

        # Refazer a primeira inserção
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertIs(self.doc.desfazer.espiar(), primeira)

        # Refazer a segunda inserção
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.assertIs(self.doc.desfazer.espiar(), segunda)
        self.assertEqual(len(self.doc.refazer), 0)

    
    def test_navegacao_nao_altera_historico(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.inserir_linha("Jardim florido")
        self.editor.desfazer()

        linhas = self.doc.linhas
        undo = self.doc.desfazer.topo
        redo = self.doc.refazer.topo
        revisao = self.doc.revisao

        # Subir até a primeira linha
        self.assertEqual(
            self.editor.mover_cursor("subir"), "Casa azul"
        )
        self.assertIs(linhas.cursor, linhas.inicio)
        self.assertEqual(linhas.indice_cursor, 0)

        # Não existe linha anterior
        with self.assertRaises(PrecondicaoErro):
            self.editor.mover_cursor("subir")

        self.assertIs(linhas.cursor, linhas.inicio)
        self.assertEqual(linhas.indice_cursor, 0)

        # Descer até a última linha
        self.assertEqual(
            self.editor.mover_cursor("descer"), "Árvore verde"
        )
        self.assertIs(linhas.cursor, linhas.fim)
        self.assertEqual(linhas.indice_cursor, 1)

        # Não existe próxima linha
        with self.assertRaises(PrecondicaoErro):
            self.editor.mover_cursor("descer")

        # Direção inválida
        with self.assertRaises(PrecondicaoErro):
            self.editor.mover_cursor("lado")

        self.assertIs(linhas.cursor, linhas.fim)
        self.assertEqual(linhas.indice_cursor, 1)

        # Verificar preservação do estado
        self.assertEqual(
            tuple(linhas), ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.revisao, revisao)
        self.assertIs(self.doc.desfazer.topo, undo)
        self.assertIs(self.doc.refazer.topo, redo)

    
    def test_undo_redo_restaura_cursor_da_acao(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.mover_cursor("subir")
        self.editor.inserir_linha("Novo jardim")

        linhas = self.doc.linhas

        # Mover o cursor após a edição
        self.editor.mover_cursor("descer")
        self.assertEqual(linhas.indice_cursor, 2)

        # Desfazer deve restaurar o cursor anterior à edição
        self.editor.desfazer()

        self.assertEqual(
            tuple(linhas), ("Casa azul", "Árvore verde")
        )
        self.assertIs(linhas.cursor, linhas.inicio)
        self.assertEqual(linhas.indice_cursor, 0)
        self.assertEqual(self.doc.numero_palavras, 4)

        # Movimentar novamente antes do redo
        self.editor.mover_cursor("descer")
        self.editor.refazer()

        self.assertEqual(
            tuple(linhas),
            ("Casa azul", "Novo jardim", "Árvore verde")
        )
        self.assertEqual(linhas.indice_cursor, 1)
        self.assertIs(linhas.cursor, linhas.inicio.proximo)
        self.assertEqual(linhas.cursor.texto, "Novo jardim")
        self.assertEqual(self.doc.numero_palavras, 6)

    
    def test_cursor_em_documento_vazio(self):
        revisao = self.doc.revisao

        for direcao in ("subir", "descer"):
            with self.assertRaises(PrecondicaoErro):
                self.editor.mover_cursor(direcao)

        self.assertIsNone(self.doc.linhas.cursor)
        self.assertEqual(self.doc.linhas.indice_cursor, -1)
        self.assertEqual(self.doc.numero_palavras, 0)
        self.assertEqual(len(self.doc.desfazer), 0)
        self.assertEqual(len(self.doc.refazer), 0)
        self.assertEqual(self.doc.revisao, revisao)





if __name__ == "__main__":
    unittest.main()