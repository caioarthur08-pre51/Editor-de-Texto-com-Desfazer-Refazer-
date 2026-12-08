"""Cadastro principal de documentos em vetor de registros de capacidade fixa."""

from dataclasses import dataclass, field
from datetime import date
from tads.lista_estatica import ListaEstatica
from tads.lista_dupla import ListaDupla
from tads.pilha import Pilha
from tads.fila import Fila
from tads.erros import PrecondicaoErro


@dataclass
class Documento:
    id: int
    titulo: str
    autor: str
    data: str
    numero_palavras: int = 0
    linhas: ListaDupla = field(default_factory=ListaDupla)
    desfazer: Pilha = field(default_factory=Pilha)
    refazer: Pilha = field(default_factory=Pilha)
    macro: Fila = field(default_factory=Fila)
    proxima_versao: int = 1
    revisao: int = 0
    indice_bst: object = None
    indice_hash: object = None
    indice_revisao: int = -1


class Catalogo:
    """Cadastro de documentos: vetor de registros (item 1.4) sobre ListaEstatica.

    Invariantes:
    - Nenhum id se repete no vetor.
    - ``proximo_id`` é maior que todo id já usado, então um id excluído
      nunca é reaproveitado.
    - Título e autor de todo registro são textos não vazios.
    """

    def __init__(self, capacidade=100):
        self.registros = ListaEstatica(capacidade)
        self.proximo_id = 1

    def criar(self, titulo, autor="Autor fictício", data=None):
        """Pré: título e autor não vazios e vaga no vetor. Pós: novo registro com id único."""
        if not titulo.strip():
            raise PrecondicaoErro("Título vazio")
        if not autor.strip():
            raise PrecondicaoErro("Autor vazio")
        if self.registros.esta_cheia():
            raise PrecondicaoErro("Cadastro cheio")
        novo = Documento(self.proximo_id, titulo.strip(), autor.strip(), data or date.today().isoformat())
        self.registros.adicionar(novo)
        self.proximo_id += 1
        return novo

    def listar(self):
        """Pós: produz os registros na ordem do vetor, sem alterá-lo."""
        yield from self.registros

    def buscar(self, identificador):
        """Pré: id cadastrado. Pós: devolve o registro (busca sequencial, O(n))."""
        for documento in self.registros:
            if documento.id == identificador:
                return documento
        raise PrecondicaoErro("Documento inexistente")

    def alterar(self, identificador, titulo=None, autor=None):
        """Pré: registro existe. Pós: atualiza somente os campos fornecidos."""
        documento = self.buscar(identificador)
        novo_titulo = titulo.strip() if titulo is not None else None
        novo_autor = autor.strip() if autor is not None else None
        if novo_titulo == "":
            raise PrecondicaoErro("Título vazio")
        if novo_autor == "":
            raise PrecondicaoErro("Autor vazio")
        if novo_titulo is not None:
            documento.titulo = novo_titulo
        if novo_autor is not None:
            documento.autor = novo_autor
        return documento

    def excluir(self, identificador):
        """Pré: registro existe. Pós: remove registro e compacta o vetor."""
        for i, documento in enumerate(self.registros):
            if documento.id == identificador:
                return self.registros.remover(i)
        raise PrecondicaoErro("Documento inexistente")

    def carregar(self, documento):
        """Pré: id ainda não cadastrado. Pós: registro persistido entra no vetor."""
        for existente in self.registros:
            if existente.id == documento.id:
                raise PrecondicaoErro("ID duplicado")
        self.registros.adicionar(documento)
        if documento.id >= self.proximo_id:
            self.proximo_id = documento.id + 1
