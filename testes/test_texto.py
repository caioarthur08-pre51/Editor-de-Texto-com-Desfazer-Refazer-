"""Passos 1 e 2 da Etapa 4: dominio/texto.py (tokenização e matriz_letras)."""

import unittest
from types import SimpleNamespace

from dominio.texto import palavras, contar_palavras, matriz_letras


def doc(*linhas):
    """Documento fictício: texto.py só lê ``.linhas``."""
    return SimpleNamespace(linhas=list(linhas))


class TestTokenizacao(unittest.TestCase):
    def test_maiusculas_coincidem(self):
        self.assertEqual(list(palavras("Casa casa CASA")), ["casa", "casa", "casa"])

    def test_acentos_continuam_distintos(self):
        self.assertEqual(list(palavras("arvore árvore")), ["arvore", "árvore"])

    def test_pontuacao_e_numeros_ignorados(self):
        self.assertEqual(list(palavras("Olá, mundo! 2024 abc123def")),
                         ["olá", "mundo", "abc", "def"])

    def test_hifen_interno(self):
        self.assertEqual(list(palavras("guarda-chuva -casa casa- a--b")),
                         ["guarda-chuva", "casa", "casa", "a", "b"])

    def test_sublinhado_separa(self):
        self.assertEqual(list(palavras("a_b")), ["a", "b"])

    def test_contar_palavras(self):
        self.assertEqual(contar_palavras(doc("um dois", "três", "")), 3)

    def test_acento_decomposto_equivale_ao_composto(self):
        self.assertEqual(list(palavras("a\u0301rvore árvore arvore")),
                         ["árvore", "árvore", "arvore"])

    def test_hifen_e_marcas_unicode_mantem_limites_da_palavra(self):
        self.assertEqual(list(palavras("pre\u0301-casa -a\u0301 a\u0301- 2a\u0301 _a\u0301")),
                         ["pré-casa", "á", "á", "á", "á"])


class TestMatrizLetras(unittest.TestCase):
    def test_uma_linha_por_linha_e_26_colunas(self):
        m = matriz_letras(doc("abc", "Áá", "", "guarda-chuva 2024"))
        self.assertEqual(len(m), 4)
        self.assertTrue(all(len(l) == 26 for l in m))
        self.assertEqual((m[0][0], m[0][1], m[0][2], sum(m[0])), (1, 1, 1, 3))
        self.assertEqual((m[1][0], sum(m[1])), (2, 2))      # Á e á contam como a
        self.assertEqual(m[2], [0] * 26)                    # linha vazia
        self.assertEqual((m[3][0], sum(m[3])), (3, 11))     # hífen e números ignorados

    def test_cedilha_e_til(self):
        l = matriz_letras(doc("Maçã"))[0]
        self.assertEqual((l[0], l[ord("c") - 97], l[ord("m") - 97], sum(l)), (2, 1, 1, 4))

    def test_documento_sem_linhas(self):
        self.assertEqual(matriz_letras(doc()), [])

    def test_dobra_de_acento_so_na_matriz(self):
        self.assertEqual(matriz_letras(doc("arvore")), matriz_letras(doc("árvore")))
        self.assertNotEqual(list(palavras("arvore")), list(palavras("árvore")))


if __name__ == "__main__":
    unittest.main()
