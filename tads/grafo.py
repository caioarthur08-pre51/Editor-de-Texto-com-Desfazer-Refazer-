"""Grafo não dirigido de coocorrência em lista de adjacência encadeada."""

from dataclasses import dataclass
from tads.lista_estatica import ListaEstatica
from tads.tabela_hash import TabelaHash
from tads.conjunto import Conjunto
from tads.fila import Fila
from tads.pilha import Pilha
from tads.erros import PrecondicaoErro


@dataclass
class Aresta:
    destino: int
    proxima: object = None


@dataclass
class Vertice:
    palavra: str
    arestas: object = None


class Grafo:
    def __init__(self, capacidade=64):
        self.vertices = ListaEstatica(capacidade)
        self.indice = TabelaHash()
        self.arestas = 0

    def adicionar_vertice(self, palavra):
        """Pré: há capacidade. Pós: palavra ganha índice estável; duplicatas são ignoradas."""
        existente = self.indice.obter(palavra)
        if existente is not None:
            return existente
        novo = len(self.vertices)
        self.vertices.adicionar(Vertice(palavra))
        self.indice.definir(palavra, novo)
        return novo

    def adicionar_aresta(self, palavra_a, palavra_b):
        """Pré: palavras distintas e cadastradas. Pós: aresta bidirecional única."""
        a = self.indice.obter(palavra_a)
        b = self.indice.obter(palavra_b)
        if a is None or b is None or a == b:
            raise PrecondicaoErro("Vértices inválidos")
        if self._adjacente(a, b):
            return False
        va, vb = self.vertices.consultar(a), self.vertices.consultar(b)
        va.arestas = Aresta(b, va.arestas)
        vb.arestas = Aresta(a, vb.arestas)
        self.arestas += 1
        return True

    def _adjacente(self, a, b):
        atual = self.vertices.consultar(a).arestas
        while atual is not None:
            if atual.destino == b:
                return True
            atual = atual.proxima
        return False

    def _vizinhos(self, indice):
        atual = self.vertices.consultar(indice).arestas
        while atual is not None:
            yield atual.destino
            atual = atual.proxima

    def bfs(self, origem):
        """Pré: origem cadastrada. Pós: produz palavras alcançáveis por camadas."""
        indice = self.indice.obter(origem)
        if indice is None:
            raise PrecondicaoErro("Palavra ausente do grafo")
        vistos = Conjunto()
        fila = Fila()
        vistos.inserir(origem)
        fila.enfileirar(indice)
        while len(fila):
            atual = fila.desenfileirar()
            yield self.vertices.consultar(atual).palavra
            for vizinho in self._vizinhos(atual):
                palavra = self.vertices.consultar(vizinho).palavra
                if vistos.inserir(palavra):
                    fila.enfileirar(vizinho)

    def dfs(self, origem):
        """Pré: origem cadastrada. Pós: produz palavras alcançáveis em profundidade."""
        indice = self.indice.obter(origem)
        if indice is None:
            raise PrecondicaoErro("Palavra ausente do grafo")
        vistos = Conjunto()
        pilha = Pilha()
        pilha.empilhar(indice)
        while len(pilha):
            atual = pilha.desempilhar()
            palavra = self.vertices.consultar(atual).palavra
            if not vistos.inserir(palavra):
                continue
            yield palavra
            for vizinho in self._vizinhos(atual):
                pilha.empilhar(vizinho)
