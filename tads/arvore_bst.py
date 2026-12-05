"""Árvore binária de busca não balanceada para o dicionário."""

from dataclasses import dataclass
from tads.erros import PrecondicaoErro
from tads.fila import Fila
from tads.pilha import Pilha


@dataclass
class NoBST:
    chave: str
    valor: object
    esquerda: object = None
    direita: object = None


class ArvoreBST:
    """Árvore binária de busca não balanceada (item 2.5): dicionário do editor.

    Invariantes:
    - Para todo nó n: chaves da subárvore esquerda < n.chave < chaves da direita.
    - Não há chaves repetidas; inserir chave existente só atualiza o valor.
    - ``tamanho`` é o número de nós alcançáveis a partir da raiz.

    Custos: inserir, buscar e remover O(h), onde h é a altura.
    h ≈ log2(n) com chaves em ordem aleatória, mas h = n quando as chaves
    chegam já ordenadas (a árvore vira uma "lista" só para a direita).
    O percurso em-ordem devolve as chaves em ordem alfabética.
    """

    def __init__(self):
        self.raiz = None
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def inserir(self, chave, valor=True):
        """Pré: chave textual. Pós: insere ou atualiza preservando a ordem da BST."""
        self._validar_chave(chave)
        if self.raiz is None:
            self.raiz = NoBST(chave, valor)
            self.tamanho = 1
            return None
        atual = self.raiz
        while True:
            if chave == atual.chave:
                anterior = atual.valor
                atual.valor = valor
                return anterior
            if chave < atual.chave:
                if atual.esquerda is None:
                    atual.esquerda = NoBST(chave, valor)
                    break
                atual = atual.esquerda
            else:
                if atual.direita is None:
                    atual.direita = NoBST(chave, valor)
                    break
                atual = atual.direita
        self.tamanho += 1
        return None

    def buscar(self, chave, padrao=None):
        """Pré: chave textual. Pós: valor da chave ou padrão, sem alterar a árvore."""
        self._validar_chave(chave)
        atual = self.raiz
        while atual is not None:
            if chave == atual.chave:
                return atual.valor
            atual = atual.esquerda if chave < atual.chave else atual.direita
        return padrao

    def contem(self, chave):
        """Pré: chave textual. Pós: verdadeiro se ela está cadastrada."""
        self._validar_chave(chave)
        atual = self.raiz
        while atual is not None:
            if chave == atual.chave:
                return True
            atual = atual.esquerda if chave < atual.chave else atual.direita
        return False

    def remover(self, chave):
        """Pré: chave presente. Pós: remove e preserva a propriedade de busca."""
        self._validar_chave(chave)
        pai = None
        atual = self.raiz
        while atual is not None and atual.chave != chave:
            pai = atual
            atual = atual.esquerda if chave < atual.chave else atual.direita
        if atual is None:
            raise PrecondicaoErro("Chave inexistente")
        valor = atual.valor
        # Dois filhos: copia o sucessor em ordem (menor chave da subárvore
        # direita) para este nó e passa a remover o sucessor, que tem no
        # máximo um filho (à direita). Zero ou um filho: o filho sobe.
        if atual.esquerda is not None and atual.direita is not None:
            pai_sucessor = atual
            sucessor = atual.direita
            while sucessor.esquerda is not None:
                pai_sucessor = sucessor
                sucessor = sucessor.esquerda
            atual.chave, atual.valor = sucessor.chave, sucessor.valor
            pai, atual = pai_sucessor, sucessor
        filho = atual.esquerda or atual.direita
        if pai is None:
            self.raiz = filho
        elif pai.esquerda is atual:
            pai.esquerda = filho
        else:
            pai.direita = filho
        self.tamanho -= 1
        return valor

    def em_ordem(self):
        """Pós: produz (chave, valor) em ordem crescente: esquerda, raiz, direita.

        Iterativo, com Pilha própria, para não estourar a recursão do Python
        em árvores degeneradas (altura = n).
        """
        pilha = Pilha()
        atual = self.raiz
        while atual is not None or len(pilha):
            while atual is not None:
                pilha.empilhar(atual)
                atual = atual.esquerda
            atual = pilha.desempilhar()
            yield atual.chave, atual.valor
            atual = atual.direita

    def pre_ordem(self):
        """Pós: produz raiz, esquerda e direita sem modificar a árvore."""
        if self.raiz is None:
            return
        pilha = Pilha()
        pilha.empilhar(self.raiz)
        while len(pilha):
            atual = pilha.desempilhar()
            yield atual.chave, atual.valor
            if atual.direita is not None:
                pilha.empilhar(atual.direita)
            if atual.esquerda is not None:
                pilha.empilhar(atual.esquerda)

    def pos_ordem(self):
        """Pós: produz esquerda, direita e raiz sem modificar a árvore."""
        if self.raiz is None:
            return
        entrada, saida = Pilha(), Pilha()
        entrada.empilhar(self.raiz)
        while len(entrada):
            atual = entrada.desempilhar()
            saida.empilhar(atual)
            if atual.esquerda is not None:
                entrada.empilhar(atual.esquerda)
            if atual.direita is not None:
                entrada.empilhar(atual.direita)
        while len(saida):
            atual = saida.desempilhar()
            yield atual.chave, atual.valor

    def altura(self):
        """Altura em nós; árvore vazia tem altura zero."""
        if self.raiz is None:
            return 0
        fila = Fila()
        fila.enfileirar((self.raiz, 1))
        altura = 0
        while len(fila):
            atual, nivel = fila.desenfileirar()
            altura = nivel
            if atual.esquerda is not None:
                fila.enfileirar((atual.esquerda, nivel + 1))
            if atual.direita is not None:
                fila.enfileirar((atual.direita, nivel + 1))
        return altura

    def prefixo(self, prefixo, limite=10):
        """Pós: produz até limite chaves com o prefixo em ordem alfabética."""
        self._validar_chave(prefixo)
        if limite < 0:
            raise PrecondicaoErro("Limite negativo")
        if limite == 0:
            return
        superior = prefixo + chr(0x10ffff)
        emitidos = 0
        for chave, valor in self._faixa(prefixo, superior):
            if chave.startswith(prefixo):
                yield chave, valor
                emitidos += 1
                if emitidos >= limite:
                    return

    def _faixa(self, minimo, maximo):
        pilha = Pilha()
        atual = self.raiz
        while atual is not None or len(pilha):
            while atual is not None:
                if atual.chave < minimo:
                    atual = atual.direita
                else:
                    pilha.empilhar(atual)
                    atual = atual.esquerda
            if not len(pilha):
                break
            atual = pilha.desempilhar()
            if atual.chave > maximo:
                break
            yield atual.chave, atual.valor
            atual = atual.direita

    @staticmethod
    def _validar_chave(chave):
        if not isinstance(chave, str):
            raise PrecondicaoErro("Chave deve ser texto")
