from contextlib import redirect_stdout
from io import StringIO
import tempfile
import unittest

from tads.erros import PrecondicaoErro
from dominio.editor import Editor
from dominio.persistencia import Persistencia
from dominio.analise import bag_of_words, comparar, ranking, grafo_coocorrencia, autocompletar, corrigir, construir_dicionario
from dominio.texto import matriz_letras
from exemplos.preparar import preparar


class TestEditor(unittest.TestCase):
    def setUp(self):
        self.editor = Editor()
        self.doc = self.editor.criar_documento("Ensaio", "Pessoa fictícia")

    def test_undo_redo_e_cursor(self):
        self.editor.inserir_linha("Casa azul")
        self.editor.inserir_linha("Árvore verde")
        self.editor.mover_cursor("subir")
        self.editor.alterar_linha("Casa nova")
        self.assertEqual(tuple(self.doc.linhas), ("Casa nova", "Árvore verde"))
        self.editor.desfazer()
        self.assertEqual(tuple(self.doc.linhas), ("Casa azul", "Árvore verde"))
        self.editor.refazer()
        self.assertEqual(tuple(self.doc.linhas), ("Casa nova", "Árvore verde"))
        self.assertEqual(self.doc.numero_palavras, 4)
        self.editor.inserir_linha("Terceira linha")
        with self.assertRaises(PrecondicaoErro):
            self.editor.refazer()

    def test_macro_atomica_falha_e_undo(self):
        self.editor.enfileirar_macro("inserir", "primeira")
        self.editor.enfileirar_macro("inserir", "segunda")
        self.assertEqual(self.editor.executar_macro(), 2)
        self.assertEqual(tuple(self.doc.linhas), ("primeira", "segunda"))
        self.editor.desfazer()
        self.assertEqual(tuple(self.doc.linhas), ())
        self.editor.refazer()
        self.assertEqual(tuple(self.doc.linhas), ("primeira", "segunda"))
        self.editor.enfileirar_macro("apagar")
        self.editor.enfileirar_macro("apagar")
        self.editor.enfileirar_macro("apagar")
        with self.assertRaises(PrecondicaoErro):
            self.editor.executar_macro()
        self.assertEqual(tuple(self.doc.linhas), ("primeira", "segunda"))
        self.assertEqual(len(self.doc.macro), 0)

    def test_clipboard_e_substituicao(self):
        for i in range(6):
            self.editor.inserir_linha(f"casa {i}")
            self.editor.copiar_linha()
        self.assertEqual(len(self.editor.clipboard), 5)
        self.assertEqual(self.editor.clipboard.consultar(0), "casa 1")
        self.assertEqual(self.editor.substituir_todas("casa", "lar"), 6)
        self.assertEqual(tuple(self.editor.localizar("lar")), tuple((i, 1) for i in range(6)))
        self.editor.desfazer()
        self.assertEqual(self.doc.linhas.consultar(0), "casa 0")
        self.editor.refazer()
        self.assertEqual(self.doc.linhas.consultar(0), "lar 0")

    def test_analise_e_grafo(self):
        self.editor.inserir_linha("Casa casa, árvore!")
        self.editor.inserir_linha("Árvore e casa")
        outro = self.editor.criar_documento("Outro")
        self.editor.inserir_linha("Casa e texto")
        self.assertEqual(bag_of_words(self.doc).obter("casa"), 3)
        self.assertEqual(tuple(item.palavra for item in ranking(self.doc, "alfabetica")), ("árvore", "casa", "e"))
        uniao, intersecao, diferenca, indice = comparar(self.doc, outro)
        self.assertEqual(len(intersecao), 2)
        self.assertEqual(len(uniao), 4)
        self.assertEqual(indice, 0.5)
        self.assertEqual(len(matriz_letras(self.doc)), 2)
        self.assertEqual(matriz_letras(self.doc)[0][0], 5)  # Duas vezes "casa" (4) mais "árvore" (1)
        self.assertEqual(len(tuple(grafo_coocorrencia(self.doc).bfs("casa"))), 3)
        self.assertIn("casa", autocompletar(self.doc, "cas"))
        self.assertTrue(corrigir("casa")[0])
        self.assertFalse(corrigir("csa")[0])

    def test_persistencia_e_versoes(self):
        self.editor.inserir_linha("Texto original")
        with tempfile.TemporaryDirectory() as pasta:
            armazenamento = Persistencia(pasta)
            armazenamento.salvar_versao(self.editor)
            self.editor.alterar_linha("Texto alterado")
            armazenamento.salvar(self.editor)
            carregado = armazenamento.carregar()
            carregado.selecionar_documento(self.doc.id)
            self.assertEqual(tuple(carregado.ativo.linhas), ("Texto alterado",))
            armazenamento.restaurar_versao(carregado, 1)
            self.assertEqual(tuple(carregado.ativo.linhas), ("Texto original",))
            carregado.desfazer()
            self.assertEqual(tuple(carregado.ativo.linhas), ("Texto alterado",))

    def test_id_nao_reutilizado_apos_exclusao_e_recarga(self):
        segundo = self.editor.criar_documento("Segundo")
        self.editor.excluir_documento(segundo.id)
        with tempfile.TemporaryDirectory() as pasta:
            armazenamento = Persistencia(pasta)
            armazenamento.salvar(self.editor)
            carregado = armazenamento.carregar()
            self.assertGreater(carregado.criar_documento("Terceiro").id, segundo.id)

    def test_substituicao_respeita_palavra_composta(self):
        self.editor.inserir_linha("casa casa-azul casado")
        self.assertEqual(self.editor.substituir_todas("casa", "lar"), 1)
        self.assertEqual(tuple(self.doc.linhas), ("lar casa-azul casado",))

    def test_dicionario_cache_invalida_em_edicao_e_undo(self):
        arvore, tabela = construir_dicionario(self.doc)
        self.assertIs(construir_dicionario(self.doc)[0], arvore)
        self.editor.inserir_linha("palavra inédita")
        nova_arvore, _ = construir_dicionario(self.doc)
        self.assertIsNot(nova_arvore, arvore)
        self.assertTrue(nova_arvore.contem("inédita"))
        self.editor.desfazer()
        self.assertFalse(construir_dicionario(self.doc)[0].contem("inédita"))

    def test_jaccard_de_dois_vazios(self):
        outro = self.editor.criar_documento("Outro")
        uniao, intersecao, _, indice = comparar(self.doc, outro)
        self.assertEqual(len(uniao), 0)
        self.assertEqual(len(intersecao), 0)
        self.assertEqual(indice, 1.0)

    def test_exemplo_ficticio_do_relatorio(self):
        with tempfile.TemporaryDirectory() as pasta:
            with redirect_stdout(StringIO()):
                editor = preparar(pasta)
            primeiro = editor.catalogo.buscar(1)
            segundo = editor.catalogo.buscar(2)
            uniao, intersecao, _, indice = comparar(primeiro, segundo)
            self.assertEqual((primeiro.numero_palavras, segundo.numero_palavras), (23, 14))
            self.assertEqual((len(uniao), len(intersecao)), (21, 10))
            self.assertAlmostEqual(indice, 10 / 21)


if __name__ == "__main__":
    unittest.main()
