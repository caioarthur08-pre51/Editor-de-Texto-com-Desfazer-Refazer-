"""Pilha encadeada sem usar a pilha nativa de listas Python."""

from dataclasses import dataclass
from tads.erros import PrecondicaoErro


@dataclass
class NoPilha:
    valor: object
    anterior: object = None


class Pilha:
    def __init__(self):
        self.topo = None
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def empilhar(self, valor):
        """Pré: nenhuma. Pós: valor passa a ser o topo."""
        self.topo = NoPilha(valor, self.topo)
        self.tamanho += 1

    def desempilhar(self):
        """Pré: pilha não vazia. Pós: remove e devolve o antigo topo."""
        if self.topo is None:
            raise PrecondicaoErro("Pilha vazia")
        valor = self.topo.valor
        self.topo = self.topo.anterior
        self.tamanho -= 1
        return valor

    def espiar(self):
        """Pré: pilha não vazia. Pós: retorna topo sem removê-lo."""
        if self.topo is None:
            raise PrecondicaoErro("Pilha vazia")
        return self.topo.valor

    def limpar(self):
        """Pós: pilha vazia e tamanho zero."""
        self.topo = None
        self.tamanho = 0
