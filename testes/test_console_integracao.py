"""Percurso de ponta a ponta pelo main.py, com dados fictícios e disco isolado."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RAIZ = Path(__file__).resolve().parents[1]


def executar_menu(pasta, entradas):
    resultado = subprocess.run(
        (sys.executable, "-S", str(RAIZ / "main.py")),
        input="\n".join(entradas) + "\n",
        cwd=pasta,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=30,
    )
    if resultado.returncode:
        raise AssertionError(resultado.stderr or resultado.stdout[-2000:])
    return resultado.stdout


class TestConsoleIntegrado(unittest.TestCase):
    def test_menu_principal_e_reabertura_dos_documentos(self):
        with tempfile.TemporaryDirectory() as pasta:
            primeira = executar_menu(pasta, (
                "1", "Jardim de Palavras", "Autora Exemplo",
                "2", "1",
                "6", "A casa azul.",
                "6", "A árvore cresce.",
                "9", "10",
                "7", "A árvore cresce perto.",
                "14", "15",
                "11", "12", "13",
                "16", "inserir", "Outra linha.",
                "17", "14", "15",
                "18", "casa",
                "19", "casa", "lar",
                "20",
                "22", "a\u0301rvore",
                "23", "ar", "arvore",
                "24", "titulo",
                "25", "Jardim de Palavras",
                "26", "28",
                "1", "Cidade de Ideias", "Autor Exemplo",
                "2", "2",
                "3", "2", "Cidade Nova", "",
                "6", "Uma cidade verde.",
                "6", "Texto temporário.",
                "8", "14", "15",
                "21", "1",
                "24", "palavras",
                "26",
                "27", "1", "n",
                "1", "Rascunho descartável", "Autor Exemplo",
                "4", "3",
                "0",
            ))
            for evidencia in (
                "Executados 1 comandos em lote.",
                "Substituições: 1",
                "Matriz de letras por linha",
                "BFS:", "DFS:", "BST:", "Hash",
                "bubblesort", "Sequencial:", "Binária:",
                "União:", "Jaccard:", "Versão salva:", "Documentos salvos.",
            ):
                self.assertIn(evidencia, primeira)
            self.assertNotIn("Operação não realizada:", primeira)
            self.assertIn("BFS: árvore", primeira)
            self.assertIn("DFS: árvore", primeira)

            segunda = executar_menu(pasta, ("2", "1", "5", "27", "1", "n", "18", "lar", "0"))
            self.assertIn("A lar azul.", segunda)
            self.assertIn("v1", segunda)
            self.assertIn("Total: 1", segunda)
            self.assertNotIn("Operação não realizada:", segunda)

            dados = Path(pasta) / "dados"
            self.assertTrue((dados / "catalogo.json").exists())
            self.assertTrue((dados / "documento_1.txt").exists())
            self.assertTrue((dados / "documento_2.txt").exists())
            self.assertFalse((dados / "documento_3.txt").exists())
            self.assertTrue((dados / "versoes" / "1" / "v0001.txt").exists())


if __name__ == "__main__":
    unittest.main()
