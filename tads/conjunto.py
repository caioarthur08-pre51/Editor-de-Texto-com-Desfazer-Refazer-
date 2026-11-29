"""TAD Conjunto apoiado na tabela hash própria; não utiliza set nativo."""

from tads.tabela_hash import TabelaHash
from tads.erros import PrecondicaoErro


class Conjunto:
    def __init__(self):
        self._indice = TabelaHash()

    def __len__(self):
        return len(self._indice)

    def __iter__(self):
        yield from self._indice.chaves()

    def inserir(self, elemento):
        """Pré: texto. Pós: elemento pertence ao conjunto; não duplica."""
        if not isinstance(elemento, str):
            raise PrecondicaoErro("Elemento deve ser texto")
        if self._indice.contem(elemento):
            return False
        self._indice.definir(elemento, True)
        return True

    def remover(self, elemento):
        """Pré: elemento presente. Pós: elemento deixa de pertencer ao conjunto."""
        self._indice.remover(elemento)

    def pertence(self, elemento):
        """Pré: elemento textual. Pós: retorna pertinência sem alterar o conjunto."""
        return self._indice.contem(elemento)

    def uniao(self, outro):
        """Pré: outro Conjunto. Pós: novo conjunto com elementos de ambos."""
        self._validar_outro(outro)
        resultado = Conjunto()
        for elemento in self:
            resultado.inserir(elemento)
        for elemento in outro:
            resultado.inserir(elemento)
        return resultado

    def intersecao(self, outro):
        """Pré: outro Conjunto. Pós: novo conjunto com elementos comuns."""
        self._validar_outro(outro)
        resultado = Conjunto()
        for elemento in self:
            if outro.pertence(elemento):
                resultado.inserir(elemento)
        return resultado

    def diferenca(self, outro):
        """Pré: outro Conjunto. Pós: novo conjunto com elementos só de self."""
        self._validar_outro(outro)
        resultado = Conjunto()
        for elemento in self:
            if not outro.pertence(elemento):
                resultado.inserir(elemento)
        return resultado

    @staticmethod
    def _validar_outro(outro):
        if not isinstance(outro, Conjunto):
            raise PrecondicaoErro("Operação exige outro Conjunto")
