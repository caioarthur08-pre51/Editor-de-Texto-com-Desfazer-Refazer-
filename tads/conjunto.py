"""TAD Conjunto apoiado na tabela hash própria; não utiliza set nativo."""

from tads.tabela_hash import TabelaHash
from tads.erros import PrecondicaoErro


class Conjunto:
    """TAD Conjunto (item 3.4) sobre a TabelaHash própria.

    Invariantes:
    - Cada elemento aparece uma única vez (chave da tabela; valor ignorado).
    - Operações binárias não alteram os operandos: devolvem um Conjunto novo.

    Custos (n = len(self), m = len(outro)): inserir, remover e pertence O(1)
    esperado; união O(n + m); interseção O(min(n, m)); diferença O(n).
    """

    def __init__(self):
        self._indice = TabelaHash()

    def __len__(self):
        return len(self._indice)

    def __iter__(self):
        yield from self._indice.chaves()

    def esta_vazio(self):
        """Pós: True quando o conjunto não tem elementos."""
        return len(self._indice) == 0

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
        # Percorre o menor e consulta o maior: O(min(n, m)) consultas.
        menor, maior = (self, outro) if len(self) <= len(outro) else (outro, self)
        resultado = Conjunto()
        for elemento in menor:
            if maior.pertence(elemento):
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
