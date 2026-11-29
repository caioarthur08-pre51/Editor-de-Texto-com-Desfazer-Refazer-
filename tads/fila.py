"""Fila FIFO encadeada para comandos de macro e BFS."""

from dataclasses import dataclass
from tads.erros import PrecondicaoErro


@dataclass
class NoFila:
    valor: object
    proximo: object = None


class Fila:
    def __init__(self):
        self.inicio = None
        self.fim = None
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def enfileirar(self, valor):
        """Pré: nenhuma. Pós: valor torna-se último na ordem FIFO."""
        novo = NoFila(valor)
        if self.fim is None:
            self.inicio = novo
        else:
            self.fim.proximo = novo
        self.fim = novo
        self.tamanho += 1

    def desenfileirar(self):
        """Pré: fila não vazia. Pós: devolve e remove o primeiro valor."""
        if self.inicio is None:
            raise PrecondicaoErro("Fila vazia")
        valor = self.inicio.valor
        self.inicio = self.inicio.proximo
        self.tamanho -= 1
        if self.inicio is None:
            self.fim = None
        return valor

    def limpar(self):
        """Pós: fila vazia e extremos nulos."""
        self.inicio = self.fim = None
        self.tamanho = 0
