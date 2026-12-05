"""Lista dupla de linhas. O cursor aponta para um nó, nunca para uma cópia."""

from dataclasses import dataclass
from tads.erros import PrecondicaoErro


@dataclass
class NoDuplo:
    texto: str
    anterior: object = None
    proximo: object = None


class ListaDupla:
    """Lista duplamente encadeada das linhas do documento (item 2.3).

    Invariantes:
    - ``inicio.anterior is None`` e ``fim.proximo is None``.
    - Para todo nó n com sucessor: ``n.proximo.anterior is n``.
    - Lista vazia: inicio, fim e cursor são ``None`` e indice_cursor == -1.
    - Lista não vazia: ``cursor`` é um nó da lista e
      ``consultar(indice_cursor)`` devolve ``cursor.texto``.

    Custos: subir/descer O(1); acesso por índice O(n/2), pois ``_no``
    parte da ponta mais próxima.
    """

    def __init__(self):
        self.inicio = None
        self.fim = None
        self.cursor = None
        self.indice_cursor = -1
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def __iter__(self):
        atual = self.inicio
        while atual is not None:
            yield atual.texto
            atual = atual.proximo

    def iterar_reverso(self):
        """Pós: produz linhas do fim ao início sem modificar referências."""
        atual = self.fim
        while atual is not None:
            yield atual.texto
            atual = atual.anterior

    def consultar(self, indice):
        """Pré: índice existente. Pós: retorna texto sem alterar a lista."""
        return self._no(indice).texto

    def inserir(self, indice, texto):
        """Pré: 0 <= índice <= tamanho. Pós: insere linha e posiciona o cursor nela."""
        if not 0 <= indice <= self.tamanho:
            raise PrecondicaoErro("Índice de inserção inválido")
        novo = NoDuplo(texto)
        if self.tamanho == 0:
            self.inicio = self.fim = novo
        elif indice == 0:
            novo.proximo = self.inicio
            self.inicio.anterior = novo
            self.inicio = novo
        elif indice == self.tamanho:
            novo.anterior = self.fim
            self.fim.proximo = novo
            self.fim = novo
        else:
            seguinte = self._no(indice)
            anterior = seguinte.anterior
            novo.anterior, novo.proximo = anterior, seguinte
            anterior.proximo = novo
            seguinte.anterior = novo
        self.tamanho += 1
        self.cursor = novo
        self.indice_cursor = indice

    def remover(self, indice):
        """Pré: índice existente. Pós: remove e leva cursor à próxima linha ou à anterior."""
        removido = self._no(indice)
        if removido.anterior is None:
            self.inicio = removido.proximo
        else:
            removido.anterior.proximo = removido.proximo
        if removido.proximo is None:
            self.fim = removido.anterior
        else:
            removido.proximo.anterior = removido.anterior
        self.tamanho -= 1
        self.cursor = removido.proximo or removido.anterior
        self.indice_cursor = min(indice, self.tamanho - 1)
        # Desliga o nó removido para que ninguém navegue a partir dele.
        removido.anterior = removido.proximo = None
        return removido.texto

    def atualizar(self, indice, texto):
        """Pré: índice existente. Pós: substitui o texto e devolve o texto anterior."""
        no = self._no(indice)
        antigo = no.texto
        no.texto = texto
        self.cursor = no
        self.indice_cursor = indice
        return antigo

    def posicionar(self, indice):
        """Pré: índice existente. Pós: cursor aponta para a linha solicitada."""
        self.cursor = self._no(indice)
        self.indice_cursor = indice
        return self.cursor.texto

    def subir(self):
        """Pré: há linha anterior. Pós: cursor recua uma linha."""
        if self.cursor is None or self.cursor.anterior is None:
            raise PrecondicaoErro("Não há linha anterior")
        self.cursor = self.cursor.anterior
        self.indice_cursor -= 1
        return self.cursor.texto

    def descer(self):
        """Pré: há próxima linha. Pós: cursor avança uma linha."""
        if self.cursor is None or self.cursor.proximo is None:
            raise PrecondicaoErro("Não há próxima linha")
        self.cursor = self.cursor.proximo
        self.indice_cursor += 1
        return self.cursor.texto

    def _no(self, indice):
        if not 0 <= indice < self.tamanho:
            raise PrecondicaoErro("Linha inexistente")
        if indice < self.tamanho // 2:
            atual = self.inicio
            for _ in range(indice):
                atual = atual.proximo
        else:
            atual = self.fim
            for _ in range(self.tamanho - 1, indice, -1):
                atual = atual.anterior
        return atual
