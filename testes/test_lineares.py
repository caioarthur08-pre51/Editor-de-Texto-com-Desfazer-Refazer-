"""Etapa 2 — casos de borda das estruturas lineares e do cadastro.

Cada classe cobre: estrutura vazia, um elemento, vários elementos,
início/meio/fim e elemento inexistente (pré-condição violada).
"""

import unittest

from dominio.catalogo import Catalogo
from dominio.editor import Editor
from tads.erros import PrecondicaoErro
from tads.fila import Fila
from tads.lista_dupla import ListaDupla
from tads.lista_encadeada import ListaEncadeada
from tads.lista_estatica import ListaEstatica
from tads.pilha import Pilha


def verificar_encadeamento_duplo(teste, lista):
    """Confere os invariantes de ponteiros da lista dupla nos dois sentidos."""
    if lista.tamanho == 0:
        teste.assertIsNone(lista.inicio)
        teste.assertIsNone(lista.fim)
        teste.assertIsNone(lista.cursor)
        teste.assertEqual(lista.indice_cursor, -1)
        return
    teste.assertIsNone(lista.inicio.anterior)
    teste.assertIsNone(lista.fim.proximo)
    contagem, atual = 0, lista.inicio
    while atual is not None:
        if atual.proximo is not None:
            teste.assertIs(atual.proximo.anterior, atual)
        contagem += 1
        atual = atual.proximo
    teste.assertEqual(contagem, lista.tamanho)
    teste.assertEqual(tuple(lista.iterar_reverso()), tuple(lista)[::-1])
    teste.assertEqual(lista.consultar(lista.indice_cursor), lista.cursor.texto)


class TestListaEstaticaBordas(unittest.TestCase):
    def test_capacidade_invalida(self):
        for capacidade in (0, -1, 2.5):
            with self.assertRaises(PrecondicaoErro):
                ListaEstatica(capacidade)

    def test_vazia(self):
        vetor = ListaEstatica(3)
        self.assertTrue(vetor.esta_vazia())
        for operacao in (lambda: vetor.consultar(0), lambda: vetor.remover(0),
                         lambda: vetor.atualizar(0, "x")):
            with self.assertRaises(PrecondicaoErro):
                operacao()
        with self.assertRaises(PrecondicaoErro):
            vetor.inserir(1, "fora")  # só o índice 0 é válido numa lista vazia

    def test_insercao_e_remocao_no_meio_deslocam(self):
        vetor = ListaEstatica(5)
        for letra in "ace":
            vetor.adicionar(letra)
        vetor.inserir(1, "b")
        vetor.inserir(3, "d")
        self.assertEqual(tuple(vetor), tuple("abcde"))
        self.assertTrue(vetor.esta_cheia())
        self.assertEqual(vetor.remover(2), "c")
        self.assertEqual(tuple(vetor), tuple("abde"))
        # a posição que ficou livre no fim volta a guardar None
        self.assertIsNone(vetor._dados[4])

    def test_limite_de_capacidade(self):
        vetor = ListaEstatica(2)
        vetor.adicionar(1)
        vetor.adicionar(2)
        with self.assertRaises(PrecondicaoErro):
            vetor.inserir(0, 0)
        self.assertEqual(tuple(vetor), (1, 2))  # nada muda após a falha
        self.assertEqual(vetor.atualizar(1, 20), 2)
        self.assertEqual(vetor.consultar(1), 20)
        self.assertEqual(vetor.remover(1), 20)
        vetor.adicionar(3)  # volta a aceitar após liberar espaço
        self.assertEqual(tuple(vetor), (1, 3))


class TestCatalogoBordas(unittest.TestCase):
    def test_campos_vazios_e_inexistentes(self):
        catalogo = Catalogo(capacidade=3)
        with self.assertRaises(PrecondicaoErro):
            catalogo.criar("   ")
        with self.assertRaises(PrecondicaoErro):
            catalogo.criar("Título", "  ")
        doc = catalogo.criar("Título", "Autor fictício")
        with self.assertRaises(PrecondicaoErro):
            catalogo.alterar(doc.id, autor="")
        with self.assertRaises(PrecondicaoErro):
            catalogo.alterar(doc.id, titulo="Novo título", autor="   ")
        self.assertEqual((doc.titulo, doc.autor), ("Título", "Autor fictício"))
        for operacao in (catalogo.buscar, catalogo.excluir):
            with self.assertRaises(PrecondicaoErro):
                operacao(99)

    def test_ids_unicos_e_carga_duplicada(self):
        catalogo = Catalogo(capacidade=4)
        ids = tuple(catalogo.criar(f"Doc {i}").id for i in range(3))
        self.assertEqual(ids, (1, 2, 3))
        catalogo.excluir(3)
        self.assertEqual(catalogo.criar("Novo").id, 4)  # 3 não é reaproveitado
        with self.assertRaises(PrecondicaoErro):
            catalogo.carregar(catalogo.buscar(1))

    def test_numero_palavras_acompanha_edicao(self):
        editor = Editor()
        doc = editor.criar_documento("Contagem", "Autor fictício")
        self.assertEqual(doc.numero_palavras, 0)
        editor.inserir_linha("uma duas três")
        editor.inserir_linha("quatro")
        self.assertEqual(doc.numero_palavras, 4)
        editor.apagar_linha()
        self.assertEqual(doc.numero_palavras, 3)
        editor.desfazer()
        self.assertEqual(doc.numero_palavras, 4)

    def test_clipboard_descarta_o_mais_antigo(self):
        editor = Editor()
        editor.criar_documento("Recortes", "Autor fictício")
        with self.assertRaises(PrecondicaoErro):
            editor.colar_linha()  # clipboard vazio
        for i in range(7):
            editor.inserir_linha(f"linha {i}")
            editor.copiar_linha()
        self.assertEqual(editor.clipboard.capacidade, 5)
        self.assertEqual(tuple(editor.clipboard), tuple(f"linha {i}" for i in range(2, 7)))
        with self.assertRaises(PrecondicaoErro):
            editor.colar_linha(5)  # recorte inexistente


class TestListaEncadeadaBordas(unittest.TestCase):
    def test_vazia_e_inexistente(self):
        lista = ListaEncadeada()
        self.assertTrue(lista.esta_vazia())
        self.assertEqual(lista.buscar("x"), -1)
        self.assertEqual(tuple(lista), ())
        for operacao in (lambda: lista.remover(0), lambda: lista.consultar(0),
                         lambda: lista.inserir(1, "x"), lambda: lista.inserir(-1, "x")):
            with self.assertRaises(PrecondicaoErro):
                operacao()

    def test_um_no_inicio_e_fim_coincidem(self):
        lista = ListaEncadeada()
        lista.inserir_fim("único")
        self.assertIs(lista.inicio, lista.fim)
        self.assertEqual(lista.remover(0), "único")
        self.assertIsNone(lista.inicio)
        self.assertIsNone(lista.fim)
        lista.inserir(0, "de novo")  # continua utilizável depois de esvaziar
        self.assertIs(lista.inicio, lista.fim)

    def test_insercao_no_meio_nao_perde_a_cadeia(self):
        lista = ListaEncadeada()
        for valor in (1, 2, 4, 5):
            lista.inserir_fim(valor)
        lista.inserir(2, 3)
        self.assertEqual(tuple(lista), (1, 2, 3, 4, 5))
        self.assertEqual(lista.fim.valor, 5)
        self.assertEqual(len(lista), 5)

    def test_remover_ultimo_atualiza_fim(self):
        lista = ListaEncadeada()
        for valor in "abc":
            lista.inserir_fim(valor)
        self.assertEqual(lista.remover(2), "c")
        self.assertEqual(lista.fim.valor, "b")
        lista.inserir_fim("d")  # se fim estivesse errado, "d" sumiria
        self.assertEqual(tuple(lista), ("a", "b", "d"))
        self.assertEqual(lista.buscar("d"), 2)


class TestListaDuplaBordas(unittest.TestCase):
    def test_vazia(self):
        lista = ListaDupla()
        verificar_encadeamento_duplo(self, lista)
        with self.assertRaises(PrecondicaoErro):
            lista.subir()
        with self.assertRaises(PrecondicaoErro):
            lista.descer()
        with self.assertRaises(PrecondicaoErro):
            lista.remover(0)

    def test_um_no(self):
        lista = ListaDupla()
        lista.inserir(0, "só")
        verificar_encadeamento_duplo(self, lista)
        self.assertIs(lista.inicio, lista.fim)
        with self.assertRaises(PrecondicaoErro):
            lista.subir()
        with self.assertRaises(PrecondicaoErro):
            lista.descer()
        self.assertEqual(lista.remover(0), "só")
        verificar_encadeamento_duplo(self, lista)

    def test_cursor_percorre_os_dois_sentidos(self):
        lista = ListaDupla()
        for i, texto in enumerate(("a", "b", "c", "d")):
            lista.inserir(i, texto)
        lista.posicionar(0)
        self.assertEqual(tuple(lista.descer() for _ in range(3)), ("b", "c", "d"))
        self.assertEqual(tuple(lista.subir() for _ in range(3)), ("c", "b", "a"))
        self.assertEqual(lista.indice_cursor, 0)

    def test_cursor_valido_apos_remover_primeira_meio_e_ultima(self):
        lista = ListaDupla()
        for i, texto in enumerate(("a", "b", "c", "d", "e")):
            lista.inserir(i, texto)
        lista.remover(0)          # primeira: cursor vai para a nova primeira
        self.assertEqual((lista.indice_cursor, lista.cursor.texto), (0, "b"))
        verificar_encadeamento_duplo(self, lista)
        lista.remover(1)          # meio: cursor vai para a seguinte
        self.assertEqual((lista.indice_cursor, lista.cursor.texto), (1, "d"))
        verificar_encadeamento_duplo(self, lista)
        lista.remover(2)          # última: cursor volta para a anterior
        self.assertEqual((lista.indice_cursor, lista.cursor.texto), (1, "d"))
        verificar_encadeamento_duplo(self, lista)
        self.assertEqual(lista.subir(), "b")

    def test_no_removido_fica_desligado(self):
        lista = ListaDupla()
        for i, texto in enumerate("xyz"):
            lista.inserir(i, texto)
        meio = lista.inicio.proximo
        lista.remover(1)
        self.assertIsNone(meio.anterior)
        self.assertIsNone(meio.proximo)


class TestPilhaFilaBordas(unittest.TestCase):
    def test_pilha_vazia_e_um_elemento(self):
        pilha = Pilha()
        self.assertTrue(pilha.esta_vazia())
        with self.assertRaises(PrecondicaoErro):
            pilha.espiar()
        pilha.empilhar("x")
        self.assertEqual(pilha.espiar(), "x")
        self.assertEqual(len(pilha), 1)  # espiar não remove
        self.assertEqual(pilha.desempilhar(), "x")
        self.assertTrue(pilha.esta_vazia())

    def test_fila_vazia_e_reuso(self):
        fila = Fila()
        self.assertTrue(fila.esta_vazia())
        with self.assertRaises(PrecondicaoErro):
            fila.espiar()
        fila.enfileirar(1)
        self.assertEqual(fila.espiar(), 1)
        self.assertEqual(fila.desenfileirar(), 1)
        self.assertIsNone(fila.fim)  # esvaziou: fim também volta a None
        fila.enfileirar(2)
        fila.enfileirar(3)
        self.assertEqual((fila.desenfileirar(), fila.desenfileirar()), (2, 3))

    def test_limpar(self):
        pilha, fila = Pilha(), Fila()
        for valor in range(3):
            pilha.empilhar(valor)
            fila.enfileirar(valor)
        pilha.limpar()
        fila.limpar()
        self.assertTrue(pilha.esta_vazia())
        self.assertTrue(fila.esta_vazia())
        self.assertEqual((len(pilha), len(fila)), (0, 0))


if __name__ == "__main__":
    unittest.main()
