"""Passo 4 da Etapa 4: dominio/analise.py (bag_of_words, Conjunto, Jaccard)."""

import unittest
from types import SimpleNamespace

from dominio.analise import bag_of_words, vocabulario, comparar, grafo_coocorrencia


def doc(*linhas):
    return SimpleNamespace(linhas=list(linhas))


def freq(documento):
    return dict(bag_of_words(documento).itens())


class TestBagEVocabulario(unittest.TestCase):
    def test_bag_of_words(self):
        self.assertEqual(freq(doc("a b a", "c a")), {"a": 3, "b": 1, "c": 1})

    def test_vocabulario_e_unico(self):
        self.assertEqual(set(vocabulario(doc("a b a", "c a"))), {"a", "b", "c"})
        self.assertEqual(len(vocabulario(doc("a b a", "c a"))), 3)

    def test_mesma_regra_em_frequencia_vocabulario_e_grafo(self):
        d = doc("Casa casa", "árvore arvore")
        self.assertEqual(freq(d), {"casa": 2, "árvore": 1, "arvore": 1})
        self.assertEqual(set(vocabulario(d)), {"casa", "árvore", "arvore"})
        self.assertEqual(len(grafo_coocorrencia(d).vertices), 3)


class TestJaccard(unittest.TestCase):
    def test_operacoes_e_jaccard(self):
        uniao, inter, dif, sim = comparar(doc("a b a c"), doc("b c d"))
        self.assertEqual(set(uniao), {"a", "b", "c", "d"})
        self.assertEqual(set(inter), {"b", "c"})
        self.assertEqual(set(dif), {"a"})            # A \ B
        self.assertAlmostEqual(sim, 0.5)

    def test_vazios_valem_1(self):
        self.assertEqual(comparar(doc(), doc())[3], 1.0)
        self.assertEqual(comparar(doc(""), doc("123 !!!"))[3], 1.0)

    def test_um_vazio_vale_0(self):
        self.assertEqual(comparar(doc("a"), doc())[3], 0.0)

    def test_identicos_e_disjuntos(self):
        self.assertEqual(comparar(doc("a b"), doc("b a"))[3], 1.0)
        self.assertEqual(comparar(doc("a"), doc("b"))[3], 0.0)

    def test_caixa_e_acento_no_jaccard(self):
        self.assertEqual(comparar(doc("Casa"), doc("casa"))[3], 1.0)
        self.assertEqual(comparar(doc("arvore"), doc("árvore"))[3], 0.0)

    def test_acento_decomposto_concorda_em_frequencia_e_jaccard(self):
        self.assertEqual(freq(doc("a\u0301rvore árvore arvore")),
                         {"árvore": 2, "arvore": 1})
        self.assertEqual(comparar(doc("a\u0301rvore"), doc("árvore"))[3], 1.0)


if __name__ == "__main__":
    unittest.main()
