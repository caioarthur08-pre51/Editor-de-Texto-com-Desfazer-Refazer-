"""Etapa 11 — o modo rápido do benchmark não pode sobrescrever os resultados oficiais."""

import unittest
from pathlib import Path

from benchmark.benchmark import PASTA_OFICIAL, PASTA_RAPIDA, pasta_destino


class TestPastaDoBenchmark(unittest.TestCase):
    def test_modo_completo_grava_na_pasta_oficial(self):
        self.assertEqual(pasta_destino(False), PASTA_OFICIAL)

    def test_modo_rapido_grava_em_pasta_separada(self):
        self.assertEqual(pasta_destino(True), PASTA_RAPIDA)
        self.assertNotEqual(PASTA_RAPIDA, PASTA_OFICIAL)

    def test_pasta_explicita_prevalece(self):
        self.assertEqual(pasta_destino(True, "saida_teste"), Path("saida_teste"))


if __name__ == "__main__":
    unittest.main()
