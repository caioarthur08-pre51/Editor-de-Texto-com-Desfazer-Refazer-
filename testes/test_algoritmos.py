import unittest

from algoritmos.ordenacao import ALGORITMOS
from algoritmos.busca import sequencial, binaria
from tads.lista_estatica import ListaEstatica


class TestAlgoritmos(unittest.TestCase):
    def test_cinco_ordenacoes_e_dois_campos(self):
        registros = (("z", 2), ("a", 7), ("m", 1), ("a", 3))
        for algoritmo in ALGORITMOS:
            for campo, esperado in ((lambda r: r[0], ("a", "a", "m", "z")),
                                    (lambda r: r[1], (1, 2, 3, 7))):
                with self.subTest(algoritmo=algoritmo.__name__, campo=esperado):
                    vetor = ListaEstatica(4)
                    for registro in registros:
                        vetor.adicionar(registro)
                    algoritmo(vetor, campo)
                    self.assertEqual(tuple(campo(r) for r in vetor), esperado)

    def test_busca_ausente_presente(self):
        vetor = ListaEstatica(3)
        for valor in (1, 3, 5):
            vetor.adicionar(valor)
        self.assertEqual(sequencial(vetor, 3), 1)
        self.assertEqual(binaria(vetor, 3), 1)
        self.assertEqual(sequencial(vetor, 2), -1)
        self.assertEqual(binaria(vetor, 2), -1)


if __name__ == "__main__":
    unittest.main()
