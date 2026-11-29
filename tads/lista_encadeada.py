"""Lista simples usada para representar as palavras de uma linha."""

from dataclasses import dataclass
from tads.erros import PrecondicaoErro


@dataclass
class No:
    valor: object
    proximo: object = None


class ListaEncadeada:
    def __init__(self):
        self.inicio = None
        self.fim = None
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def __iter__(self):
        atual = self.inicio
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def inserir_inicio(self, valor):
        """Pré: nenhuma. Pós: o novo nó é o primeiro e tamanho cresce em um."""
        novo = No(valor, self.inicio)
        self.inicio = novo
        if self.fim is None:
            self.fim = novo
        self.tamanho += 1

    def inserir_fim(self, valor):
        """Pré: nenhuma. Pós: o novo nó é o último e tamanho cresce em um."""
        novo = No(valor)
        if self.fim is None:
            self.inicio = novo
        else:
            self.fim.proximo = novo
        self.fim = novo
        self.tamanho += 1

    def inserir(self, indice, valor):
        """Pré: 0 <= índice <= tamanho. Pós: insere sem perder o restante da cadeia."""
        if not 0 <= indice <= self.tamanho:
            raise PrecondicaoErro("Índice de inserção inválido")
        if indice == 0:
            self.inserir_inicio(valor)
        elif indice == self.tamanho:
            self.inserir_fim(valor)
        else:
            anterior = self._no(indice - 1)
            anterior.proximo = No(valor, anterior.proximo)
            self.tamanho += 1

    def remover(self, indice):
        """Pré: índice existente. Pós: devolve o item, religa os nós e reduz tamanho."""
        if not 0 <= indice < self.tamanho:
            raise PrecondicaoErro("Índice inexistente")
        if indice == 0:
            removido = self.inicio
            self.inicio = removido.proximo
            if self.tamanho == 1:
                self.fim = None
        else:
            anterior = self._no(indice - 1)
            removido = anterior.proximo
            anterior.proximo = removido.proximo
            if removido is self.fim:
                self.fim = anterior
        self.tamanho -= 1
        return removido.valor

    def consultar(self, indice):
        """Pré: índice existente. Pós: retorna valor sem alterar a cadeia."""
        return self._no(indice).valor

    def buscar(self, valor):
        """Pós: devolve o primeiro índice correspondente ou -1."""
        for i, atual in enumerate(self):
            if atual == valor:
                return i
        return -1

    def _no(self, indice):
        if not 0 <= indice < self.tamanho:
            raise PrecondicaoErro("Índice inexistente")
        atual = self.inicio
        for _ in range(indice):
            atual = atual.proximo
        return atual
