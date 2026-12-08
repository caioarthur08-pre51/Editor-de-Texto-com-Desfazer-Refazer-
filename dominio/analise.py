"""Bag-of-words, Conjunto, Jaccard, ranking, grafo e dicionário do editor."""

from dataclasses import dataclass
from tads.tabela_hash import TabelaHash
from tads.conjunto import Conjunto
from tads.arvore_bst import ArvoreBST
from tads.grafo import Grafo
from tads.lista_estatica import ListaEstatica
from tads.erros import PrecondicaoErro
from algoritmos.ordenacao import mergesort
from dominio.texto import palavras, chave_alfabetica, normalizar_palavra

VOCABULARIO_BASE = (
    "algoritmo", "análise", "árvore", "arquivo", "autor", "busca", "casa",
    "ciência", "código", "comando", "conjunto", "cursor", "dado", "defesa",
    "documento", "edição", "editor", "estrutura", "estudo", "fila", "frequência",
    "grafo", "hash", "história", "linha", "lista", "macro", "memória", "palavra",
    "pilha", "projeto", "registro", "relatório", "texto", "teste", "tempo",
    "universidade", "versão", "vocabulário",
)


@dataclass
class RegistroPalavra:
    palavra: str
    frequencia: int


def bag_of_words(documento):
    tabela = TabelaHash()
    for linha in documento.linhas:
        for palavra in palavras(linha):
            tabela.definir(palavra, tabela.obter(palavra, 0) + 1)
    return tabela


def vocabulario(documento):
    resultado = Conjunto()
    for palavra in bag_of_words(documento).chaves():
        resultado.inserir(palavra)
    return resultado


def comparar(documento_a, documento_b):
    """Jaccard de conjuntos: dois vocabulários vazios são idênticos (1,0)."""
    a, b = vocabulario(documento_a), vocabulario(documento_b)
    uniao = a.uniao(b)
    intersecao = a.intersecao(b)
    diferenca = a.diferenca(b)
    similaridade = len(intersecao) / len(uniao) if len(uniao) else 1.0
    return uniao, intersecao, diferenca, similaridade


def ranking(documento, criterio="frequencia"):
    contagem = bag_of_words(documento)
    registros = ListaEstatica(max(1, len(contagem)))
    for palavra, frequencia in contagem.itens():
        registros.adicionar(RegistroPalavra(palavra, frequencia))
    if criterio == "frequencia":
        mergesort(registros, lambda item: (-item.frequencia, chave_alfabetica(item.palavra)))
    elif criterio == "alfabetica":
        mergesort(registros, lambda item: chave_alfabetica(item.palavra))
    else:
        raise ValueError("Critério desconhecido")
    return registros


def grafo_coocorrencia(documento):
    """Conecta cada par de palavras distintas encontrado numa mesma linha."""
    universo = vocabulario(documento)
    grafo = Grafo(max(1, len(universo)))
    for palavra in universo:
        grafo.adicionar_vertice(palavra)
    for linha in documento.linhas:
        termos = Conjunto()
        for palavra in palavras(linha):
            termos.inserir(palavra)
        for a in termos:
            for b in termos:
                if a < b:
                    grafo.adicionar_aresta(a, b)
    return grafo


def construir_dicionario(documento):
    """Pós: (BST, hash) com vocabulário base + palavras do documento.

    Cache por revisão: toda edição, desfazer e refazer incrementa
    ``documento.revisao``; se ela não mudou desde a última construção,
    devolve os mesmos índices sem reconstruir.
    """
    if documento.indice_revisao == documento.revisao:
        return documento.indice_bst, documento.indice_hash
    arvore, hash_ = ArvoreBST(), TabelaHash()
    for palavra in VOCABULARIO_BASE:
        arvore.inserir(palavra)
        hash_.definir(palavra, True)
    for palavra in vocabulario(documento):
        arvore.inserir(palavra)
        hash_.definir(palavra, True)
    documento.indice_bst, documento.indice_hash = arvore, hash_
    documento.indice_revisao = documento.revisao
    return arvore, hash_


def autocompletar(documento, prefixo, limite=10):
    """Pós: até ``limite`` palavras com o prefixo, em ordem alfabética (BST)."""
    arvore, _ = construir_dicionario(documento)
    return tuple(palavra for palavra, _ in arvore.prefixo(normalizar_palavra(prefixo), limite))


def autocompletar_hash(documento, prefixo):
    """Varre todas as chaves: hash não oferece intervalo ordenado por prefixo."""
    _, hash_ = construir_dicionario(documento)
    prefixo = normalizar_palavra(prefixo)
    return tuple(palavra for palavra in hash_.chaves() if palavra.startswith(prefixo))


def _distancia(a, b):
    """Distância de edição com duas linhas de uma matriz, sem bibliotecas externas."""
    anterior = [i for i in range(len(b) + 1)]
    for i, ca in enumerate(a, 1):
        atual = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            atual[j] = min(atual[j - 1] + 1, anterior[j] + 1, anterior[j - 1] + (ca != cb))
        anterior = atual
    return anterior[-1]


def corrigir(palavra, limite=3, documento=None):
    """Corretor ortográfico apoiado na BST do dicionário.

    Pré: palavra não vazia e limite >= 1.
    Pós: (True, ()) se a palavra está no dicionário; senão (False, sugestões),
    com até ``limite`` termos a distância de edição <= 2, do mais próximo
    para o mais distante e, no empate, em ordem alfabética.
    O dicionário é o vocabulário base fictício e, se ``documento`` for
    informado, também as palavras dele (reaproveitando o cache por revisão).
    """
    if limite < 1:
        raise PrecondicaoErro("Limite deve ser positivo")
    termo = normalizar_palavra(palavra.strip())
    if not termo:
        raise PrecondicaoErro("Palavra vazia")
    if documento is not None:
        dicionario, _ = construir_dicionario(documento)
    else:
        dicionario = ArvoreBST()
        for conhecido in VOCABULARIO_BASE:
            dicionario.inserir(conhecido)
    if dicionario.contem(termo):
        return True, ()
    sugestoes = ListaEstatica(limite)
    # em_ordem já entrega os candidatos em ordem alfabética, então basta
    # posicionar por distância para manter o desempate alfabético.
    for conhecido, _ in dicionario.em_ordem():
        distancia = _distancia(termo, conhecido)
        if distancia > 2:
            continue
        posicao = 0
        while posicao < len(sugestoes) and sugestoes.consultar(posicao)[0] <= distancia:
            posicao += 1
        if posicao < sugestoes.capacidade:
            if sugestoes.esta_cheia():
                sugestoes.remover(len(sugestoes) - 1)
            sugestoes.inserir(posicao, (distancia, conhecido))
    return False, tuple(item[1] for item in sugestoes)
