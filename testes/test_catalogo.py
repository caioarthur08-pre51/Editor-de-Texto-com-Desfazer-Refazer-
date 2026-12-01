"""Cadastro de documentos exigido pelo item 1.4 do enunciado."""

import unittest

from dominio.catalogo import Catalogo
from tads.erros import PrecondicaoErro


class TestCatalogo(unittest.TestCase):
    def test_criar_listar_alterar_excluir_e_limite(self):
        catalogo = Catalogo(capacidade=2)
        primeiro = catalogo.criar("Primeiro", "Autor fictício")
        segundo = catalogo.criar("Segundo", "Pessoa fictícia")

        self.assertEqual(tuple(doc.id for doc in catalogo.listar()), (1, 2))
        self.assertEqual(catalogo.buscar(primeiro.id), primeiro)
        catalogo.alterar(primeiro.id, titulo="Revisado")
        self.assertEqual(catalogo.buscar(primeiro.id).titulo, "Revisado")
        with self.assertRaises(PrecondicaoErro):
            catalogo.criar("Sem vaga")

        self.assertIs(catalogo.excluir(segundo.id), segundo)
        with self.assertRaises(PrecondicaoErro):
            catalogo.buscar(segundo.id)
        terceiro = catalogo.criar("Terceiro")
        self.assertEqual(terceiro.id, 3)
        self.assertEqual(tuple(doc.titulo for doc in catalogo.listar()), ("Revisado", "Terceiro"))


if __name__ == "__main__":
    unittest.main()
