"""Cinco ordenações sobre ListaEstatica; não usam ordenação da biblioteca padrão."""

from tads.lista_estatica import ListaEstatica
from tads.pilha import Pilha


def _chave(valor):
    return valor


def bubblesort(vetor, chave=_chave):
    """Ordena in-place; melhor O(n), médio e pior O(n²), memória O(1)."""
    for fim in range(len(vetor) - 1, 0, -1):
        trocou = False
        for i in range(fim):
            if chave(vetor.consultar(i)) > chave(vetor.consultar(i + 1)):
                vetor.trocar(i, i + 1)
                trocou = True
        if not trocou:
            break
    return vetor


def selectionsort(vetor, chave=_chave):
    """Ordena in-place; O(n²) em qualquer cenário, memória O(1)."""
    for i in range(len(vetor) - 1):
        menor = i
        for j in range(i + 1, len(vetor)):
            if chave(vetor.consultar(j)) < chave(vetor.consultar(menor)):
                menor = j
        if menor != i:
            vetor.trocar(i, menor)
    return vetor


def insertionsort(vetor, chave=_chave):
    """Ordena in-place; melhor O(n), médio e pior O(n²), memória O(1)."""
    for i in range(1, len(vetor)):
        valor = vetor.consultar(i)
        j = i - 1
        while j >= 0 and chave(vetor.consultar(j)) > chave(valor):
            vetor.atualizar(j + 1, vetor.consultar(j))
            j -= 1
        vetor.atualizar(j + 1, valor)
    return vetor


def quicksort(vetor, chave=_chave):
    """Partição em três vias; médio O(n log n), pior O(n²), pilha O(log n) médio."""
    if len(vetor) < 2:
        return vetor
    pendentes = Pilha()
    pendentes.empilhar((0, len(vetor) - 1))
    while len(pendentes):
        inicio, fim = pendentes.desempilhar()
        while inicio < fim:
            pivo = chave(vetor.consultar((inicio + fim) // 2))
            menor, i, maior = inicio, inicio, fim
            while i <= maior:
                atual = chave(vetor.consultar(i))
                if atual < pivo:
                    vetor.trocar(menor, i)
                    menor += 1
                    i += 1
                elif atual > pivo:
                    vetor.trocar(i, maior)
                    maior -= 1
                else:
                    i += 1
            if menor - inicio < fim - maior:
                if maior + 1 < fim:
                    pendentes.empilhar((maior + 1, fim))
                fim = menor - 1
            else:
                if inicio < menor - 1:
                    pendentes.empilhar((inicio, menor - 1))
                inicio = maior + 1
    return vetor


def mergesort(vetor, chave=_chave):
    """Ordenação estável; O(n log n) em todos os cenários, memória O(n)."""
    if len(vetor) < 2:
        return vetor
    auxiliar = ListaEstatica(len(vetor))
    for _ in vetor:
        auxiliar.adicionar(None)

    def ordenar(inicio, fim):
        if fim - inicio < 2:
            return
        meio = (inicio + fim) // 2
        ordenar(inicio, meio)
        ordenar(meio, fim)
        i, j = inicio, meio
        for k in range(inicio, fim):
            if j >= fim or (i < meio and chave(vetor.consultar(i)) <= chave(vetor.consultar(j))):
                auxiliar.atualizar(k, vetor.consultar(i))
                i += 1
            else:
                auxiliar.atualizar(k, vetor.consultar(j))
                j += 1
        for k in range(inicio, fim):
            vetor.atualizar(k, auxiliar.consultar(k))

    ordenar(0, len(vetor))
    return vetor


ALGORITMOS = (bubblesort, selectionsort, insertionsort, quicksort, mergesort)
