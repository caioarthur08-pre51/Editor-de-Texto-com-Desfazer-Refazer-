"""Passo 3 da Etapa 4: tads/grafo.py e grafo_coocorrencia (BFS e DFS)."""

import unittest
from types import SimpleNamespace

from dominio.analise import grafo_coocorrencia
from tads.grafo import Grafo
from tads.erros import PrecondicaoErro


def doc(*linhas):
    return SimpleNamespace(linhas=list(linhas))


def grafo_manual():
    """a-b, a-c, b-d, c-e, com ordem de inserção fixa (percursos determinísticos)."""
    g = Grafo(5)
    for p in "abcde":
        g.adicionar_vertice(p)
    for x, y in (("a", "b"), ("a", "c"), ("b", "d"), ("c", "e")):
        g.adicionar_aresta(x, y)
    return g


class TestGrafoManual(unittest.TestCase):
    def test_bfs_ordem_por_camadas(self):
        # a lista de adjacência insere na cabeça: vizinhos de a saem como c, b
        self.assertEqual(list(grafo_manual().bfs("a")), ["a", "c", "b", "e", "d"])

    def test_dfs_ordem(self):
        self.assertEqual(list(grafo_manual().dfs("a")), ["a", "b", "d", "c", "e"])

    def test_origem_inexistente(self):
        g = grafo_manual()
        with self.assertRaises(PrecondicaoErro):
            list(g.bfs("zebra"))   # gerador: só falha ao iterar
        with self.assertRaises(PrecondicaoErro):
            list(g.dfs("zebra"))

    def test_aresta_bidirecional_e_unica(self):
        g = grafo_manual()
        self.assertFalse(g.adicionar_aresta("a", "b"))
        self.assertFalse(g.adicionar_aresta("b", "a"))
        self.assertEqual(g.arestas, 4)
        self.assertIn("a", list(g.bfs("b")))

    def test_aresta_invalida(self):
        g = grafo_manual()
        with self.assertRaises(PrecondicaoErro):
            g.adicionar_aresta("a", "a")      # laço
        with self.assertRaises(PrecondicaoErro):
            g.adicionar_aresta("a", "zebra")  # vértice inexistente

    def test_vertice_duplicado_mantem_indice(self):
        g = Grafo(3)
        self.assertEqual(g.adicionar_vertice("x"), g.adicionar_vertice("x"))
        self.assertEqual(len(g.vertices), 1)


class TestCoocorrencia(unittest.TestCase):
    def test_duas_linhas_dois_componentes(self):
        g = grafo_coocorrencia(doc("gato come peixe", "cão corre rápido"))
        self.assertEqual(g.arestas, 6)
        for percurso in (g.bfs, g.dfs):
            self.assertEqual(set(percurso("gato")), {"gato", "come", "peixe"})
            self.assertEqual(set(percurso("cão")), {"cão", "corre", "rápido"})

    def test_repeticao_na_linha_nao_cria_laco_nem_duplicata(self):
        g = grafo_coocorrencia(doc("gato gato come", "come gato"))
        self.assertEqual((len(g.vertices), g.arestas), (2, 1))

    def test_palavra_compartilhada_une_componentes(self):
        g = grafo_coocorrencia(doc("gato come", "come peixe"))
        self.assertEqual(g.arestas, 2)
        self.assertEqual(set(g.bfs("gato")), {"gato", "come", "peixe"})

    def test_linha_de_uma_palavra_gera_vertice_isolado(self):
        g = grafo_coocorrencia(doc("sozinha", "a b"))
        self.assertEqual(list(g.bfs("sozinha")), ["sozinha"])

    def test_origem_inexistente_no_grafo_de_documento(self):
        g = grafo_coocorrencia(doc("gato come"))
        with self.assertRaises(PrecondicaoErro):
            list(g.bfs("zebra"))


if __name__ == "__main__":
    unittest.main()
