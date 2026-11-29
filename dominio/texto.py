"""Tokenização comum às estruturas de vocabulário, frequência e similaridade."""

import re
import unicodedata
from tads.lista_encadeada import ListaEncadeada

PADRAO_PALAVRA = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.UNICODE)


def palavras(linha):
    """Letras Unicode; preserva acentos e hífen interno; ignora números/pontuação."""
    resultado = ListaEncadeada()
    for ocorrencia in PADRAO_PALAVRA.finditer(linha):
        resultado.inserir_fim(ocorrencia.group().casefold())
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
