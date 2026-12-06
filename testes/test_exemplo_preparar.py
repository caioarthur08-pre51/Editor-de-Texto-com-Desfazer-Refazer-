"""Passo 5 da Etapa 4: exemplos/preparar.py (valores do relatório)."""

import contextlib
import io
import tempfile
import unittest
from types import SimpleNamespace

from dominio.analise import bag_of_words, comparar, vocabulario
from dominio.texto import contar_palavras
from exemplos.preparar import preparar


def doc(*linhas):
    return SimpleNamespace(linhas=list(linhas))


# Texto final de cada documento de preparar.py (a macro "alterar" troca a 3ª linha).
DOC1 = doc("A casa azul guarda uma árvore e uma história.",
           "A árvore cresce perto da casa.",
           "O texto reúne palavras e ideias no jardim.")
DOC2 = doc("A cidade reúne ideias, ciência e texto.",
           "Uma casa perto da cidade guarda memória.")


class TestValoresFicticios(unittest.TestCase):
    """Não dependem do Editor: fixam o cálculo manual do relatório."""

    def test_numero_de_palavras(self):
        self.assertEqual(contar_palavras(DOC1), 23)
        self.assertEqual(contar_palavras(DOC2), 14)

    def test_frequencia_de_casa(self):
        self.assertEqual(bag_of_words(DOC1).obter("casa"), 2)

    def test_tamanho_dos_vocabularios(self):
        self.assertEqual(len(vocabulario(DOC1)), 18)
        self.assertEqual(len(vocabulario(DOC2)), 13)

    def test_uniao_intersecao_diferenca_jaccard(self):
        uniao, inter, dif, sim = comparar(DOC1, DOC2)
        self.assertEqual(len(uniao), 21)
        self.assertEqual(set(inter), {"a", "casa", "guarda", "uma", "e", "perto",
                                      "da", "texto", "reúne", "ideias"})
        self.assertEqual(set(dif), {"azul", "árvore", "história", "cresce",
                                    "o", "palavras", "no", "jardim"})
        self.assertAlmostEqual(sim, 10 / 21)
        self.assertEqual(round(sim, 4), 0.4762)

    def test_diferenca_inversa_e_jaccard_simetrico(self):
        _, _, dif, sim = comparar(DOC2, DOC1)
        self.assertEqual(set(dif), {"cidade", "ciência", "memória"})
        self.assertAlmostEqual(sim, 10 / 21)


class TestPrepararIntegrado(unittest.TestCase):
    """Roda preparar() de verdade (Editor, macro, Persistencia) em pasta temporária."""

    def test_saida_confere_com_relatorio(self):
        saida = io.StringIO()
        with tempfile.TemporaryDirectory() as pasta:
            with contextlib.redirect_stdout(saida):
                preparar(pasta)
        texto = saida.getvalue()
        self.assertIn("Documento 1: 23 palavras; 'casa' = 2", texto)
        self.assertIn("Documento 2: 14 palavras", texto)
        self.assertIn("União 21, interseção 10, Jaccard 0.4762", texto)


if __name__ == "__main__":
    unittest.main()
