"""Etapa 3 — BST, tabela hash, Conjunto, autocompletar e corretor.

Mostra os casos pedidos na arguição: remoção com zero/um/dois filhos,
colisão real, redimensionamento sem perda de chave, as seis operações
do Conjunto e o cache do dicionário após edição, desfazer e refazer.
"""

import unittest

from dominio.analise import autocompletar, autocompletar_hash, construir_dicionario, corrigir
from dominio.editor import Editor
from tads.arvore_bst import ArvoreBST
from tads.conjunto import Conjunto
from tads.erros import PrecondicaoErro
from tads.tabela_hash import TabelaHash


def chaves(percurso):
    return tuple(chave for chave, _ in percurso)


def verificar_propriedade_bst(teste, no, minimo=None, maximo=None):
    """Confere recursivamente: esquerda < nó < direita em toda a árvore."""
    if no is None:
        return 0
    if minimo is not None:
        teste.assertGreater(no.chave, minimo)
    if maximo is not None:
        teste.assertLess(no.chave, maximo)
    return (1 + verificar_propriedade_bst(teste, no.esquerda, minimo, no.chave)
              + verificar_propriedade_bst(teste, no.direita, no.chave, maximo))


class TestBST(unittest.TestCase):
    def setUp(self):
        #            m
        #         /     \
        #        f       t
        #       / \     / \
        #      c   h   p   w
        #     /         \
        #    a           r
        self.arvore = ArvoreBST()
        for chave in ("m", "f", "t", "c", "h", "p", "w", "a", "r"):
            self.arvore.inserir(chave, chave.upper())

    def test_tres_percursos(self):
        self.assertEqual(chaves(self.arvore.em_ordem()), tuple("acfhmprtw"))
        self.assertEqual(chaves(self.arvore.pre_ordem()), tuple("mfcahtprw"))
        self.assertEqual(chaves(self.arvore.pos_ordem()), tuple("achfrpwtm"))

    def test_vazia(self):
        vazia = ArvoreBST()
        self.assertEqual(vazia.altura(), 0)
        self.assertEqual(chaves(vazia.em_ordem()), ())
        self.assertEqual(chaves(vazia.pre_ordem()), ())
        self.assertEqual(chaves(vazia.pos_ordem()), ())
        self.assertIsNone(vazia.buscar("x"))
        with self.assertRaises(PrecondicaoErro):
            vazia.remover("x")

    def test_busca_e_atualizacao_sem_duplicar(self):
        self.assertEqual(self.arvore.buscar("p"), "P")
        self.assertEqual(self.arvore.buscar("z", "ausente"), "ausente")
        self.assertEqual(self.arvore.inserir("p", "novo"), "P")
        self.assertEqual(len(self.arvore), 9)
        with self.assertRaises(PrecondicaoErro):
            self.arvore.inserir(10)

    def test_remover_folha(self):
        self.assertEqual(self.arvore.remover("a"), "A")
        self.assertIsNone(self.arvore.raiz.esquerda.esquerda.esquerda)
        self.assertEqual(verificar_propriedade_bst(self, self.arvore.raiz), 8)

    def test_remover_um_filho(self):
        self.arvore.remover("p")  # só tem filho à direita (r), que sobe
        self.assertEqual(self.arvore.raiz.direita.esquerda.chave, "r")
        self.assertEqual(chaves(self.arvore.em_ordem()), tuple("acfhmrtw"))
        self.assertEqual(verificar_propriedade_bst(self, self.arvore.raiz), 8)

    def test_remover_raiz_com_dois_filhos_usa_sucessor(self):
        self.assertEqual(self.arvore.remover("m"), "M")
        # sucessor em ordem de "m" = menor chave da subárvore direita = "p"
        self.assertEqual(self.arvore.raiz.chave, "p")
        self.assertEqual(self.arvore.raiz.valor, "P")
        self.assertEqual(self.arvore.raiz.direita.esquerda.chave, "r")
        self.assertEqual(chaves(self.arvore.em_ordem()), tuple("acfhprtw"))
        self.assertEqual(verificar_propriedade_bst(self, self.arvore.raiz), 8)
        self.assertFalse(self.arvore.contem("m"))

    def test_esvaziar_ate_o_fim(self):
        for chave in "mftchpwar":
            self.arvore.remover(chave)
        self.assertIsNone(self.arvore.raiz)
        self.assertEqual(len(self.arvore), 0)

    def test_dados_ordenados_degeneram_altura(self):
        ordenada, embaralhada = ArvoreBST(), ArvoreBST()
        termos = tuple(f"p{i:03d}" for i in range(127))
        for termo in termos:
            ordenada.inserir(termo)
        # ordem que gera árvore cheia: meio primeiro, depois metades
        def meio_primeiro(inicio, fim):
            if inicio > fim:
                return
            meio = (inicio + fim) // 2
            embaralhada.inserir(termos[meio])
            meio_primeiro(inicio, meio - 1)
            meio_primeiro(meio + 1, fim)
        meio_primeiro(0, len(termos) - 1)
        self.assertEqual(ordenada.altura(), 127)   # h = n
        self.assertEqual(embaralhada.altura(), 7)  # h = log2(n + 1)

    def test_prefixo_em_ordem_e_limite(self):
        arvore = ArvoreBST()
        for termo in ("casa", "casaco", "cama", "carro", "caso", "dado"):
            arvore.inserir(termo)
        self.assertEqual(chaves(arvore.prefixo("cas")), ("casa", "casaco", "caso"))
        self.assertEqual(chaves(arvore.prefixo("cas", 2)), ("casa", "casaco"))
        self.assertEqual(chaves(arvore.prefixo("x")), ())
        with self.assertRaises(PrecondicaoErro):
            tuple(arvore.prefixo("c", -1))


class TestTabelaHash(unittest.TestCase):
    def test_dispersao_polinomio_31(self):
        tabela = TabelaHash(101)
        esperado = 0
        for caractere in "editor":
            esperado = esperado * 31 + ord(caractere)
        self.assertEqual(tabela.dispersao("editor"), esperado % 101)
        self.assertNotEqual(tabela.dispersao("amor"), tabela.dispersao("roma"))
        with self.assertRaises(PrecondicaoErro):
            tabela.dispersao(42)

    def test_colisao_real_e_ambas_acessiveis(self):
        tabela = TabelaHash(97)
        # "Aa" e "BB" colidem em qualquer capacidade: 65*31+97 == 66*31+66
        tabela.definir("Aa", 1)
        tabela.definir("BB", 2)
        self.assertEqual(tabela.dispersao("Aa"), tabela.dispersao("BB"))
        self.assertEqual(tabela.colisoes, 1)
        self.assertEqual(set_de(tabela.primeira_colisao()), set_de(("Aa", "BB")))
        self.assertEqual((tabela.obter("Aa"), tabela.obter("BB")), (1, 2))
        # remover o primeiro da cadeia não pode perder o segundo
        tabela.remover("BB")
        self.assertEqual(tabela.obter("Aa"), 1)
        self.assertIsNone(tabela.primeira_colisao())

    def test_redimensiona_acima_de_075_sem_perder_chaves(self):
        tabela = TabelaHash(7)
        palavras = tuple(f"palavra{i}" for i in range(40))
        capacidades = (tabela.capacidade,)
        for i, palavra in enumerate(palavras):
            tabela.definir(palavra, i)
            if capacidades[-1] != tabela.capacidade:
                capacidades += (tabela.capacidade,)
            self.assertLessEqual(tabela.fator_carga, 0.75)
        self.assertEqual(capacidades, (7, 15, 31, 63))  # 2c + 1
        self.assertEqual(len(tabela), 40)
        for i, palavra in enumerate(palavras):
            self.assertEqual(tabela.obter(palavra), i)
        self.assertEqual(len(tuple(tabela.chaves())), 40)

    def test_atualizar_nao_duplica_e_inexistente(self):
        tabela = TabelaHash()
        self.assertIsNone(tabela.definir("casa", 1))
        self.assertEqual(tabela.definir("casa", 2), 1)
        self.assertEqual(len(tabela), 1)
        self.assertIsNone(tabela.obter("lar"))
        self.assertEqual(tabela.obter("lar", 0), 0)
        with self.assertRaises(PrecondicaoErro):
            tabela.remover("lar")
        with self.assertRaises(PrecondicaoErro):
            TabelaHash(2)


def set_de(par):
    """Ordena o par sem usar set nativo, para comparar independente da ordem."""
    a, b = par
    return (a, b) if a <= b else (b, a)


class TestConjunto(unittest.TestCase):
    def criar(self, *elementos):
        conjunto = Conjunto()
        for elemento in elementos:
            conjunto.inserir(elemento)
        return conjunto

    def ordenados(self, conjunto):
        arvore = ArvoreBST()  # ordena com a BST própria, sem sorted
        for elemento in conjunto:
            arvore.inserir(elemento)
        return chaves(arvore.em_ordem())

    def test_inserir_duplicata_pertence_remover(self):
        a = self.criar("x")
        self.assertTrue(a.inserir("y"))
        self.assertFalse(a.inserir("y"))
        self.assertEqual(len(a), 2)
        self.assertTrue(a.pertence("y"))
        self.assertFalse(a.pertence("z"))
        a.remover("y")
        self.assertFalse(a.pertence("y"))
        with self.assertRaises(PrecondicaoErro):
            a.remover("y")
        with self.assertRaises(PrecondicaoErro):
            a.inserir(1)

    def test_seis_operacoes(self):
        a = self.criar("casa", "azul", "mar")
        b = self.criar("mar", "azul", "sol", "lua")
        self.assertEqual(self.ordenados(a.uniao(b)), ("azul", "casa", "lua", "mar", "sol"))
        self.assertEqual(self.ordenados(a.intersecao(b)), ("azul", "mar"))
        self.assertEqual(self.ordenados(b.intersecao(a)), ("azul", "mar"))
        self.assertEqual(self.ordenados(a.diferenca(b)), ("casa",))
        self.assertEqual(self.ordenados(b.diferenca(a)), ("lua", "sol"))
        self.assertEqual(len(a), 3)  # operandos não mudam
        self.assertEqual(len(b), 4)

    def test_conjunto_vazio(self):
        a, vazio = self.criar("x", "y"), Conjunto()
        self.assertTrue(vazio.esta_vazio())
        self.assertEqual(self.ordenados(a.uniao(vazio)), ("x", "y"))
        self.assertTrue(a.intersecao(vazio).esta_vazio())
        self.assertEqual(self.ordenados(a.diferenca(vazio)), ("x", "y"))
        self.assertTrue(vazio.diferenca(a).esta_vazio())
        with self.assertRaises(PrecondicaoErro):
            a.uniao(("x",))


class TestDicionario(unittest.TestCase):
    def setUp(self):
        self.editor = Editor()
        self.doc = self.editor.criar_documento("Dicionário", "Autor fictício")

    def test_autocompletar_bst_e_hash_concordam(self):
        self.editor.inserir_linha("Cascata cascalho casa")
        por_bst = autocompletar(self.doc, "cas")
        self.assertEqual(por_bst, ("casa", "cascalho", "cascata"))  # em ordem
        por_hash = autocompletar_hash(self.doc, "CAS")
        self.assertEqual(len(por_hash), len(por_bst))
        for palavra in por_hash:
            self.assertIn(palavra, por_bst)
        self.assertEqual(autocompletar(self.doc, "zzz"), ())

    def test_acento_decomposto_no_dicionario_e_corretor(self):
        self.editor.inserir_linha("ma\u0301quina")
        self.assertEqual(autocompletar(self.doc, "ma\u0301q"), ("máquina",))
        self.assertEqual(autocompletar_hash(self.doc, "ma\u0301q"), ("máquina",))
        self.assertEqual(corrigir("ma\u0301quina", documento=self.doc), (True, ()))

    def test_cache_invalida_em_edicao_undo_e_redo(self):
        inicial, _ = construir_dicionario(self.doc)
        self.assertIs(construir_dicionario(self.doc)[0], inicial)  # sem mudança, reaproveita
        self.editor.inserir_linha("xilogravura")
        self.assertIn("xilogravura", autocompletar(self.doc, "xilo"))
        self.editor.desfazer()
        self.assertEqual(autocompletar(self.doc, "xilo"), ())
        self.editor.refazer()
        self.assertEqual(autocompletar(self.doc, "xilo"), ("xilogravura",))

    def test_corretor_usa_vocabulario_base_e_do_documento(self):
        self.assertEqual(corrigir("Editor"), (True, ()))
        conhecida, sugestoes = corrigir("pilhq")  # distância 1 de "pilha"
        self.assertFalse(conhecida)
        self.assertEqual(sugestoes[0], "pilha")
        self.assertFalse(corrigir("xilogravura")[0])
        self.editor.inserir_linha("xilogravura")
        self.assertEqual(corrigir("xilogravura", documento=self.doc), (True, ()))
        self.assertIn("xilogravura", corrigir("xilogravra", documento=self.doc)[1])

    def test_corretor_limite_e_precondicoes(self):
        _, sugestoes = corrigir("lixta", limite=1)
        self.assertEqual(len(sugestoes), 1)
        self.assertEqual(corrigir("qwertyuiop"), (False, ()))
        with self.assertRaises(PrecondicaoErro):
            corrigir("   ")
        with self.assertRaises(PrecondicaoErro):
            corrigir("casa", limite=0)


if __name__ == "__main__":
    unittest.main()
