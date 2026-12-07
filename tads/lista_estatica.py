"""Vetor sequencial de capacidade fixa. A única lista Python é o vetor interno."""

from tads.erros import PrecondicaoErro


class ListaEstatica:
    """Lista sequencial estática (item 1.5).

    Invariantes:
    - ``_dados`` tem sempre ``capacidade`` posições; o vetor nunca cresce.
    - 0 <= ``_tamanho`` <= ``capacidade``.
    - As posições 0..tamanho-1 estão ocupadas e contíguas (sem buracos);
      as posições tamanho..capacidade-1 guardam ``None``.

    Custos: consultar/atualizar O(1); inserir/remover O(n) porque deslocam
    os elementos à direita do índice; adicionar no fim O(1).
    """

    def __init__(self, capacidade):
        """Pré: capacidade inteira >= 1. Pós: vetor vazio com a capacidade dada."""
        if not isinstance(capacidade, int) or capacidade < 1:
            raise PrecondicaoErro("A capacidade deve ser um inteiro positivo")
        self._dados = [None] * capacidade
        self._tamanho = 0

    def esta_vazia(self):
        """Pós: True quando não há elementos."""
        return self._tamanho == 0

    def esta_cheia(self):
        """Pós: True quando tamanho == capacidade."""
        return self._tamanho == len(self._dados)

    @property
    def capacidade(self):
        """Pós: devolve a capacidade fixa, inclusive quando a lista está vazia."""
        return len(self._dados)

    def __len__(self):
        return self._tamanho

    def __iter__(self):
        for i in range(self._tamanho):
            yield self._dados[i]

    def consultar(self, indice):
        """Pré: 0 <= índice < tamanho. Pós: retorna o item sem modificar o vetor."""
        self._validar_indice(indice)
        return self._dados[indice]

    def inserir(self, indice, valor):
        """Pré: há espaço e 0 <= índice <= tamanho. Pós: desloca e insere o valor."""
        if self.esta_cheia():
            raise PrecondicaoErro("Lista estática cheia")
        if not 0 <= indice <= self._tamanho:
            raise PrecondicaoErro("Índice de inserção inválido")
        for i in range(self._tamanho, indice, -1):
            self._dados[i] = self._dados[i - 1]
        self._dados[indice] = valor
        self._tamanho += 1

    def adicionar(self, valor):
        """Pré: há espaço. Pós: valor é acrescentado ao fim do vetor."""
        self.inserir(self._tamanho, valor)

    def remover(self, indice):
        """Pré: índice existente. Pós: remove, desloca e devolve o item removido."""
        self._validar_indice(indice)
        valor = self._dados[indice]
        for i in range(indice, self._tamanho - 1):
            self._dados[i] = self._dados[i + 1]
        self._tamanho -= 1
        self._dados[self._tamanho] = None
        return valor

    def atualizar(self, indice, valor):
        """Pré: índice existente. Pós: substitui e devolve o valor anterior."""
        self._validar_indice(indice)
        anterior = self._dados[indice]
        self._dados[indice] = valor
        return anterior

    def trocar(self, a, b):
        """Pré: ambos índices existentes. Pós: valores trocam de posição."""
        self._validar_indice(a)
        self._validar_indice(b)
        self._dados[a], self._dados[b] = self._dados[b], self._dados[a]

    def copiar(self):
        """Pós: devolve novo vetor de mesma capacidade e conteúdo."""
        copia = ListaEstatica(self.capacidade)
        for valor in self:
            copia.adicionar(valor)
        return copia

    def limpar(self):
        """Pós: tamanho zero e nenhuma posição ocupada."""
        while self._tamanho:
            self.remover(self._tamanho - 1)

    def _validar_indice(self, indice):
        if not 0 <= indice < self._tamanho:
            raise PrecondicaoErro("Índice inexistente")
