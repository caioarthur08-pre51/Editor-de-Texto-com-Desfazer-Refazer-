"""Buscas sobre vetor de registros próprio."""


def sequencial(vetor, procurado, chave=lambda registro: registro):
    """Pós: índice da primeira ocorrência ou -1; O(n)."""
    for i, registro in enumerate(vetor):
        if chave(registro) == procurado:
            return i
    return -1


def binaria(vetor_ordenado, procurado, chave=lambda registro: registro):
    """Pré: vetor crescente pela chave. Pós: índice encontrado ou -1; O(log n)."""
    inicio, fim = 0, len(vetor_ordenado) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        atual = chave(vetor_ordenado.consultar(meio))
        if atual == procurado:
            return meio
        if atual < procurado:
            inicio = meio + 1
        else:
            fim = meio - 1
    return -1
