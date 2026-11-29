import unittest

from tads.erros import PrecondicaoErro
from tads.lista_estatica import ListaEstatica
from tads.lista_encadeada import ListaEncadeada
from tads.lista_dupla import ListaDupla
from tads.pilha import Pilha
from tads.fila import Fila
from tads.arvore_bst import ArvoreBST
from tads.tabela_hash import TabelaHash
from tads.conjunto import Conjunto
from tads.grafo import Grafo


class TestListaEstatica(unittest.TestCase):
    def test_capacidade_e_operacoes(self):
        vetor = ListaEstatica(2)
        vetor.adicionar("a")
        vetor.inserir(0, "b")
        self.assertEqual(tuple(vetor), ("b", "a"))
        self.assertEqual(vetor.atualizar(1, "c"), "a")
        with self.assertRaises(PrecondicaoErro):
            vetor.adicionar("d")
        self.assertEqual(vetor.remover(0), "b")
        self.assertEqual(tuple(vetor), ("c",))
        with self.assertRaises(PrecondicaoErro):
            vetor.consultar(1)


class TestListaSimples(unittest.TestCase):
    def test_inicio_meio_fim_e_remocao(self):
        lista = ListaEncadeada()
        lista.inserir_inicio("b")
        lista.inserir_fim("d")
        lista.inserir(1, "c")
        lista.inserir_inicio("a")
        self.assertEqual(tuple(lista), ("a", "b", "c", "d"))
        self.assertEqual(lista.buscar("c"), 2)
        self.assertEqual(lista.remover(2), "c")
        self.assertEqual(lista.remover(2), "d")
        self.assertEqual(lista.remover(0), "a")
        self.assertEqual(lista.remover(0), "b")
        self.assertIsNone(lista.inicio)
        self.assertIsNone(lista.fim)
        with self.assertRaises(PrecondicaoErro):
            lista.remover(0)


class TestListaDupla(unittest.TestCase):
    def test_cursor_bidirecional_e_extremos(self):
        linhas = ListaDupla()
        linhas.inserir(0, "um")
        linhas.inserir(1, "três")
        linhas.inserir(1, "dois")
        self.assertEqual(tuple(linhas), ("um", "dois", "três"))
        self.assertEqual(tuple(linhas.iterar_reverso()), ("três", "dois", "um"))
        self.assertEqual(linhas.subir(), "um")
        self.assertEqual(linhas.descer(), "dois")
        with self.assertRaises(PrecondicaoErro):
            linhas.posicionar(3)
        self.assertEqual(linhas.remover(1), "dois")
        self.assertEqual(tuple(linhas), ("um", "três"))


class TestPilhaFila(unittest.TestCase):
    def test_lifo_fifo_vazias(self):
        pilha, fila = Pilha(), Fila()
        for valor in ("a", "b", "c"):
            pilha.empilhar(valor)
            fila.enfileirar(valor)
        self.assertEqual(tuple(pilha.desempilhar() for _ in range(3)), ("c", "b", "a"))
        self.assertEqual(tuple(fila.desenfileirar() for _ in range(3)), ("a", "b", "c"))
        with self.assertRaises(PrecondicaoErro):
            pilha.desempilhar()
        with self.assertRaises(PrecondicaoErro):
            fila.desenfileirar()


class TestBST(unittest.TestCase):
    def test_percursos_remocao_e_prefixo(self):
        arvore = ArvoreBST()
        for termo in ("m", "c", "t", "a", "e", "r", "z"):
            arvore.inserir(termo, termo)
        self.assertEqual(tuple(chave for chave, _ in arvore.em_ordem()), ("a", "c", "e", "m", "r", "t", "z"))
        self.assertEqual(tuple(chave for chave, _ in arvore.pre_ordem()), ("m", "c", "a", "e", "t", "r", "z"))
        self.assertEqual(tuple(chave for chave, _ in arvore.pos_ordem()), ("a", "e", "c", "r", "z", "t", "m"))
        self.assertEqual(tuple(chave for chave, _ in arvore.prefixo("r")), ("r",))
        self.assertEqual(tuple(arvore.prefixo("r", 0)), ())
        self.assertEqual(arvore.remover("m"), "m")
        self.assertFalse(arvore.contem("m"))
        self.assertEqual(arvore.altura(), 3)
        with self.assertRaises(PrecondicaoErro):
            arvore.remover("inexistente")
        with self.assertRaises(PrecondicaoErro):
            arvore.buscar(123)

    def test_insercao_ordenada_degrada_altura(self):
        arvore = ArvoreBST()
        for termo in ("a", "b", "c", "d"):
            arvore.inserir(termo)
        self.assertEqual(arvore.altura(), 4)


class TestHashConjunto(unittest.TestCase):
    def test_colisao_remocao_e_redimensionamento(self):
        tabela = TabelaHash(3)
        chaves = ("a", "d", "g")
        for i, chave in enumerate(chaves):
            tabela.definir(chave, i)
        self.assertGreater(tabela.colisoes, 0)
        self.assertGreater(tabela.capacidade, 3)
        self.assertEqual(tabela.remover("d"), 1)
        self.assertEqual(tabela.obter("g"), 2)
        with self.assertRaises(PrecondicaoErro):
            tabela.remover("d")

    def test_algebra_de_conjuntos(self):
        a, b = Conjunto(), Conjunto()
        for termo in ("a", "b"):
            a.inserir(termo)
        for termo in ("b", "c"):
            b.inserir(termo)
        self.assertFalse(a.inserir("a"))
        self.assertEqual(len(a.uniao(b)), 3)
        self.assertEqual(tuple(a.intersecao(b)), ("b",))
        self.assertEqual(tuple(a.diferenca(b)), ("a",))
        a.remover("a")
        with self.assertRaises(PrecondicaoErro):
            a.remover("a")


class TestGrafo(unittest.TestCase):
    def test_bfs_dfs_e_duplicata(self):
        grafo = Grafo(4)
        for termo in ("a", "b", "c", "d"):
            grafo.adicionar_vertice(termo)
        self.assertTrue(grafo.adicionar_aresta("a", "b"))
        self.assertFalse(grafo.adicionar_aresta("a", "b"))
        grafo.adicionar_aresta("b", "c")
        self.assertEqual(tuple(grafo.bfs("a")), ("a", "b", "c"))
        self.assertEqual(tuple(grafo.dfs("a")), ("a", "b", "c"))
        with self.assertRaises(PrecondicaoErro):
            tuple(grafo.bfs("x"))


if __name__ == "__main__":
    unittest.main()
