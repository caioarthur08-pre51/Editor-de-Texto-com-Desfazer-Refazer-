import unittest

from dominio.editor import Editor, Lote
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

    
    def test_macro_fifo_e_historico_em_lote(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.mover_cursor("subir")

        revisao = self.doc.revisao

        self.editor.enfileirar_macro("apagar")
        self.editor.enfileirar_macro("inserir", "Novo jardim")
        self.editor.enfileirar_macro(
            "alterar", "Jardim muito florido"
        )

        # Enfileirar ainda não modifica o documento
        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(len(self.doc.macro), 3)
        self.assertEqual(self.doc.revisao, revisao)
        self.assertEqual(len(self.doc.desfazer), 2)

        # Executar os três comandos
        self.assertEqual(self.editor.executar_macro(), 3)

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Árvore verde", "Jardim muito florido")
        )
        self.assertEqual(self.doc.numero_palavras, 5)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.assertEqual(len(self.doc.macro), 0)
        self.assertEqual(len(self.doc.desfazer), 3)
        self.assertEqual(self.doc.revisao, revisao + 1)

        # Conferir o registro único e a ordem das ações
        lote = self.doc.desfazer.espiar()

        self.assertIsInstance(lote, Lote)
        self.assertEqual(
            tuple(a.tipo for a in lote.acoes),
            ("apagar", "inserir", "alterar")
        )

        # Desfazer a macro inteira
        self.editor.desfazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertIs(self.doc.refazer.espiar(), lote)

        # Refazer a macro inteira
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Árvore verde", "Jardim muito florido")
        )
        self.assertEqual(self.doc.numero_palavras, 5)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.assertIs(self.doc.desfazer.espiar(), lote)
        self.assertEqual(len(self.doc.refazer), 0)

    
    def test_macro_falha_preserva_estado_e_historico(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.alterar_linha("Árvore muito alta")
        self.editor.desfazer()
        self.editor.mover_cursor("subir")

        undo = self.doc.desfazer.topo
        redo = self.doc.refazer.topo
        revisao = self.doc.revisao

        # Dois comandos válidos
        self.editor.enfileirar_macro("apagar")
        self.editor.enfileirar_macro(
            "alterar", "Texto temporário"
        )

        # Terceiro comando inválido
        self.editor.enfileirar_macro("inserir", 123)

        # Comando pendente que não deve ser executado
        self.editor.enfileirar_macro(
            "inserir", "Não deve executar"
        )

        with self.assertRaises(PrecondicaoErro):
            self.editor.executar_macro()

        # Verificar restauração do documento
        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertEqual(
            self.doc.linhas.cursor.texto, "Casa azul"
        )
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.revisao, revisao)

        # Verificar preservação das pilhas
        self.assertIs(self.doc.desfazer.topo, undo)
        self.assertIs(self.doc.refazer.topo, redo)
        self.assertEqual(len(self.doc.desfazer), 2)
        self.assertEqual(len(self.doc.refazer), 1)

        # Verificar descarte dos comandos pendentes
        self.assertEqual(len(self.doc.macro), 0)
        self.assertIsNone(self.doc.macro.inicio)
        self.assertIsNone(self.doc.macro.fim)

        # O histórico anterior continua utilizável
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore muito alta")
        )
        self.assertEqual(self.doc.numero_palavras, 5)

    
    def test_macro_falha_ao_apagar_documento_vazio(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")

        revisao = self.doc.revisao

        # Três remoções para um documento de duas linhas
        for _ in range(3):
            self.editor.enfileirar_macro("apagar")

        with self.assertRaises(PrecondicaoErro):
            self.editor.executar_macro()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore verde")
        )
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.assertEqual(self.doc.numero_palavras, 4)
        self.assertEqual(self.doc.revisao, revisao)
        self.assertEqual(len(self.doc.desfazer), 2)
        self.assertEqual(len(self.doc.refazer), 0)
        self.assertEqual(len(self.doc.macro), 0)

        # Tentar executar uma macro vazia
        with self.assertRaises(PrecondicaoErro):
            self.editor.executar_macro()

        self.assertEqual(self.doc.revisao, revisao)

    
    def test_copiar_preserva_documento_e_historico(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.alterar_linha("Casa nova")
        self.editor.desfazer()

        revisao = self.doc.revisao
        undo = self.doc.desfazer.topo
        redo = self.doc.refazer.topo

        self.assertEqual(
            self.editor.copiar_linha(), "Casa azul"
        )

        self.assertEqual(
            tuple(self.editor.clipboard), ("Casa azul",)
        )
        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertEqual(self.doc.numero_palavras, 2)
        self.assertEqual(self.doc.revisao, revisao)

        self.assertIs(self.doc.desfazer.topo, undo)
        self.assertIs(self.doc.refazer.topo, redo)
        self.assertEqual(len(self.doc.desfazer), 1)
        self.assertEqual(len(self.doc.refazer), 1)

    
    def test_recortar_colar_e_historico(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore muito verde")

        # Recortar
        self.assertEqual(
            self.editor.recortar_linha(),
            "Árvore muito verde"
        )
        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.numero_palavras, 2)
        self.assertEqual(self.doc.linhas.indice_cursor, 0)
        self.assertEqual(
            self.doc.desfazer.espiar().tipo, "apagar"
        )

        # Desfazer recorte
        self.editor.desfazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore muito verde")
        )
        self.assertEqual(self.doc.numero_palavras, 5)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)

        # Refazer recorte
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.numero_palavras, 2)
        self.assertEqual(self.doc.linhas.indice_cursor, 0)

        # Colar
        acao = self.editor.colar_linha()

        self.assertEqual(acao.tipo, "inserir")
        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore muito verde")
        )
        self.assertEqual(self.doc.numero_palavras, 5)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)

        # Desfazer colagem
        self.editor.desfazer()

        self.assertEqual(
            tuple(self.doc.linhas), ("Casa azul",)
        )
        self.assertEqual(self.doc.numero_palavras, 2)

        # Refazer colagem
        self.editor.refazer()

        self.assertEqual(
            tuple(self.doc.linhas),
            ("Casa azul", "Árvore muito verde")
        )
        self.assertEqual(self.doc.numero_palavras, 5)

        # Clipboard permanece disponível
        self.assertEqual(
            tuple(self.editor.clipboard),
            ("Árvore muito verde",)
        )

    
    def test_clipboard_sexto_recorte_e_bordas(self):
        # Operações inválidas no estado inicial
        for operacao in (
            self.editor.copiar_linha,
            self.editor.recortar_linha,
            self.editor.colar_linha
        ):
            with self.assertRaises(PrecondicaoErro):
                operacao()

        self.assertEqual(self.doc.revisao, 0)
        self.assertEqual(len(self.doc.desfazer), 0)

        # Inserir e recortar seis linhas
        for i in range(6):
            self.editor.inserir_linha(f"Linha {i}")
            self.editor.recortar_linha()

        # Apenas os cinco recortes mais recentes
        self.assertEqual(
            self.editor.clipboard.capacidade, 5
        )
        self.assertEqual(
            tuple(self.editor.clipboard),
            tuple(f"Linha {i}" for i in range(1, 6))
        )

        revisao = self.doc.revisao

        # Tentar acessar um recorte inexistente
        with self.assertRaises(PrecondicaoErro):
            self.editor.colar_linha(5)

        self.assertEqual(tuple(self.doc.linhas), ())
        self.assertEqual(self.doc.linhas.indice_cursor, -1)
        self.assertEqual(self.doc.numero_palavras, 0)
        self.assertEqual(self.doc.revisao, revisao)
        self.assertEqual(len(self.doc.desfazer), 12)
        self.assertEqual(len(self.doc.refazer), 0)

        # Colar um recorte anterior pelo índice
        self.editor.colar_linha(0)

        self.assertEqual(
            tuple(self.doc.linhas), ("Linha 1",)
        )
        self.assertEqual(self.doc.numero_palavras, 1)







    





if __name__ == "__main__":
    unittest.main()