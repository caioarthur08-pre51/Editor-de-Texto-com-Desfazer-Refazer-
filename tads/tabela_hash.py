"""Tabela hash de encadeamento separado com vetor fixo de baldes e redimensionamento."""

from dataclasses import dataclass
from tads.erros import PrecondicaoErro


@dataclass
class Entrada:
    chave: str
    valor: object
    proximo: object = None


class TabelaHash:
    def __init__(self, capacidade=17):
        if capacidade < 3:
            raise PrecondicaoErro("Capacidade insuficiente")
        self._baldes = [None] * capacidade
        self.tamanho = 0
        self.colisoes = 0

    def __len__(self):
        return self.tamanho

    @property
    def capacidade(self):
        return len(self._baldes)

    def dispersao(self, chave):
        """Pré: chave é str. Pós: devolve índice válido pelo polinômio 31."""
        if not isinstance(chave, str):
            raise PrecondicaoErro("Chave deve ser texto")
        valor = 0
        for caractere in chave:
            valor = (valor * 31 + ord(caractere)) % self.capacidade
        return valor

    def definir(self, chave, valor):
        """Pós: insere ou atualiza a chave; colisões são mantidas numa cadeia."""
        indice = self.dispersao(chave)
        atual = self._baldes[indice]
        while atual is not None:
            if atual.chave == chave:
                antigo = atual.valor
                atual.valor = valor
                return antigo
            atual = atual.proximo
        if self._baldes[indice] is not None:
            self.colisoes += 1
        self._baldes[indice] = Entrada(chave, valor, self._baldes[indice])
        self.tamanho += 1
        if self.tamanho * 4 > self.capacidade * 3:
            self._redimensionar()
        return None

    def obter(self, chave, padrao=None):
        """Pré: chave textual. Pós: devolve valor ou padrão sem alterar a tabela."""
        indice = self.dispersao(chave)
        atual = self._baldes[indice]
        while atual is not None:
            if atual.chave == chave:
                return atual.valor
            atual = atual.proximo
        return padrao

    def contem(self, chave):
        """Pré: chave textual. Pós: informa pertinência sem alterar a tabela."""
        indice = self.dispersao(chave)
        atual = self._baldes[indice]
        while atual is not None:
            if atual.chave == chave:
                return True
            atual = atual.proximo
        return False

    def remover(self, chave):
        """Pré: chave presente. Pós: retira a entrada e preserva a cadeia."""
        indice = self.dispersao(chave)
        anterior = None
        atual = self._baldes[indice]
        while atual is not None:
            if atual.chave == chave:
                if anterior is None:
                    self._baldes[indice] = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                self.tamanho -= 1
                return atual.valor
            anterior, atual = atual, atual.proximo
        raise PrecondicaoErro("Chave inexistente")

    def itens(self):
        """Pós: produz cada par chave/valor uma vez, sem alterar a tabela."""
        for balde in self._baldes:
            atual = balde
            while atual is not None:
                yield atual.chave, atual.valor
                atual = atual.proximo

    def chaves(self):
        """Pós: produz cada chave uma vez, sem alterar a tabela."""
        for chave, _ in self.itens():
            yield chave

    def primeira_colisao(self):
        """Pós: duas chaves no mesmo balde atual, ou None se não houver."""
        for balde in self._baldes:
            if balde is not None and balde.proximo is not None:
                return balde.chave, balde.proximo.chave
        return None

    def _redimensionar(self):
        antigos = self._baldes
        self._baldes = [None] * (len(antigos) * 2 + 1)
        for balde in antigos:
            atual = balde
            while atual is not None:
                proximo = atual.proximo
                indice = self.dispersao(atual.chave)
                atual.proximo = self._baldes[indice]
                self._baldes[indice] = atual
                atual = proximo
