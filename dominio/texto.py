"""Tokenização comum às estruturas de vocabulário, frequência e similaridade."""

import unicodedata
from tads.lista_encadeada import ListaEncadeada


def _letra(caractere):
    return unicodedata.category(caractere).startswith("L")


def _marca(caractere):
    return unicodedata.category(caractere).startswith("M")


def normalizar_palavra(texto):
    """Unifica formas Unicode equivalentes sem remover acentos."""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", texto).casefold())


def trechos_palavras(linha):
    """Produz os índices das palavras no texto original, inclusive acentos decompostos.

    Uma marca combinante pertence à letra anterior. O hífen só permanece
    quando liga duas sequências iniciadas por letras. Índices originais
    permitem substituir palavras sem alterar pontuação ou espaços.
    """
    indice = 0
    while indice < len(linha):
        if not _letra(linha[indice]):
            indice += 1
            continue
        inicio = indice
        indice += 1
        while indice < len(linha):
            caractere = linha[indice]
            if _letra(caractere) or _marca(caractere):
                indice += 1
            elif caractere == "-" and indice + 1 < len(linha) and _letra(linha[indice + 1]):
                indice += 1
            else:
                break
        yield inicio, indice


def palavras(linha):
    """Letras Unicode; preserva acentos e hífen interno; ignora números/pontuação."""
    resultado = ListaEncadeada()
    for inicio, fim in trechos_palavras(linha):
        resultado.inserir_fim(normalizar_palavra(linha[inicio:fim]))
    return resultado


def contar_palavras(documento):
    total = 0
    for linha in documento.linhas:
        total += len(palavras(linha))
    return total


def chave_alfabetica(texto):
    """Compara letras acentuadas pela letra base, com desempate pelo original."""
    base = "".join(caractere for caractere in unicodedata.normalize("NFD", texto.casefold())
                   if not unicodedata.combining(caractere))
    return base, texto.casefold()


def matriz_letras(documento):
    """Matriz linha x 26 letras; apenas nesta estatística as letras acentuadas colapsam."""
    matriz = [[0] * 26 for _ in documento.linhas]
    for i, linha in enumerate(documento.linhas):
        for letra in unicodedata.normalize("NFD", linha.casefold()):
            if "a" <= letra <= "z":
                matriz[i][ord(letra) - ord("a")] += 1
    return matriz
