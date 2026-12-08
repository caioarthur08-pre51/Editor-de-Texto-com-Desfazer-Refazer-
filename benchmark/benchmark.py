"""Medições reprodutíveis exigidas pelo enunciado.

Uso: python -m benchmark.benchmark [--rapido]
O modo completo executa 5 algoritmos x 3 tamanhos x 3 cenários.
"""

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
import random
import time

from tads.lista_estatica import ListaEstatica
from tads.tabela_hash import TabelaHash
from tads.arvore_bst import ArvoreBST
from algoritmos.ordenacao import ALGORITMOS, mergesort
from algoritmos.busca import sequencial, binaria


@dataclass
class RegistroTeste:
    titulo: str
    numero_palavras: int


def chave(numero):
    return f"termo_{numero:06d}"


def criar_vetor(tamanho, cenario, semente=2026):
    vetor = ListaEstatica(tamanho)
    for i in range(tamanho):
        numero = tamanho - 1 - i if cenario == "inversa" else i
        vetor.adicionar(RegistroTeste(chave(numero), numero % 501))
    if cenario == "aleatoria":
        gerador = random.Random(semente)
        for i in range(tamanho - 1, 0, -1):
            vetor.trocar(i, gerador.randrange(i + 1))
    return vetor


def verificar_ordenacao(vetor):
    anterior = None
    for registro in vetor:
        if anterior is not None and anterior > registro.titulo:
            raise AssertionError("Ordenação incorreta")
        anterior = registro.titulo


def medir_ordenacao(tamanhos):
    for tamanho in tamanhos:
        for cenario in ("aleatoria", "ordenada", "inversa"):
            origem = criar_vetor(tamanho, cenario)
            for algoritmo in ALGORITMOS:
                copia = origem.copiar()
                inicio = time.perf_counter_ns()
                algoritmo(copia, lambda registro: registro.titulo)
                duracao = (time.perf_counter_ns() - inicio) / 1_000_000
                verificar_ordenacao(copia)
                linha = (tamanho, cenario, algoritmo.__name__, round(duracao, 4))
                print("ORDENACAO", *linha, flush=True)
                yield linha


def _consultas(tamanho):
    for i in range(100):
        yield chave((i * 97) % tamanho)
        yield chave(tamanho + i)


def medir_busca(tamanhos):
    for tamanho in tamanhos:
        origem = criar_vetor(tamanho, "aleatoria")
        ordenado = origem.copiar()
        mergesort(ordenado, lambda registro: registro.titulo)
        arvore, tabela = ArvoreBST(), TabelaHash()
        for registro in origem:
            arvore.inserir(registro.titulo, registro)
            tabela.definir(registro.titulo, registro)
        consultas = tuple(_consultas(tamanho))
        metodos = (
            ("sequencial", lambda termo: sequencial(origem, termo, lambda r: r.titulo) >= 0),
            ("binaria", lambda termo: binaria(ordenado, termo, lambda r: r.titulo) >= 0),
            ("bst", lambda termo: arvore.contem(termo)),
            ("hash", lambda termo: tabela.contem(termo)),
        )
        for nome, metodo in metodos:
            inicio = time.perf_counter_ns()
            encontrados = 0
            for termo in consultas:
                encontrados += metodo(termo)
            duracao = (time.perf_counter_ns() - inicio) / 1_000_000
            if encontrados != 100:
                raise AssertionError(f"Busca {nome} divergiu: {encontrados}")
            linha = (tamanho, nome, len(consultas), encontrados, round(duracao, 4))
            print("BUSCA", *linha, flush=True)
            yield linha


def medir_prefixo(tamanhos):
    for tamanho in tamanhos:
        vetor = criar_vetor(tamanho, "aleatoria")
        arvore, tabela = ArvoreBST(), TabelaHash()
        for registro in vetor:
            arvore.inserir(registro.titulo, True)
            tabela.definir(registro.titulo, True)
        prefixos = ("termo_000", "termo_001", "termo_999")
        esperado = None
        for nome in ("bst", "hash"):
            inicio = time.perf_counter_ns()
            total = 0
            for prefixo in prefixos:
                for _ in range(10):
                    if nome == "bst":
                        total += sum(1 for _ in arvore.prefixo(prefixo, tamanho))
                    else:
                        total += sum(1 for palavra in tabela.chaves() if palavra.startswith(prefixo))
            duracao = (time.perf_counter_ns() - inicio) / 1_000_000
            if esperado is None:
                esperado = total
            elif total != esperado:
                raise AssertionError("BST e hash divergem no autocompletar por prefixo")
            linha = (tamanho, nome, len(prefixos) * 10, total, round(duracao, 4))
            print("PREFIXO", *linha, flush=True)
            yield linha


def medir_desbalanceamento(tamanhos=(1000, 3000, 5000)):
    for tamanho in tamanhos:
        for cenario in ("ordenada", "aleatoria"):
            vetor = criar_vetor(tamanho, cenario)
            arvore = ArvoreBST()
            for registro in vetor:
                arvore.inserir(registro.titulo, True)
            procurado = chave(tamanho - 1)
            inicio = time.perf_counter_ns()
            for _ in range(500):
                if not arvore.contem(procurado):
                    raise AssertionError("Busca BST incorreta")
            duracao = (time.perf_counter_ns() - inicio) / 500
            linha = (tamanho, cenario, arvore.altura(), round(duracao, 2))
            print("DESBALANCEAMENTO", *linha, flush=True)
            yield linha


def gravar_csv(destino, cabecalho, linhas):
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(cabecalho)
        for linha in linhas:
            escritor.writerow(linha)


def gerar_graficos(pasta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with (pasta / "ordenacao.csv").open(encoding="utf-8", newline="") as arquivo:
        dados = tuple(csv.DictReader(arquivo))
    fig, eixos = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
    for eixo, cenario in zip(eixos, ("aleatoria", "ordenada", "inversa")):
        for algoritmo in ("bubblesort", "selectionsort", "insertionsort", "quicksort", "mergesort"):
            pares = tuple((int(linha["tamanho"]), float(linha["tempo_ms"]))
                          for linha in dados if linha["cenario"] == cenario and linha["algoritmo"] == algoritmo)
            eixo.plot(tuple(x for x, _ in pares), tuple(y for _, y in pares), marker="o", label=algoritmo)
        eixo.set_title(cenario.capitalize())
        eixo.set_xlabel("Registros")
        eixo.set_yscale("log")
        eixo.grid(True, alpha=0.3)
    eixos[0].set_ylabel("Tempo (ms, escala log)")
    eixos[-1].legend(fontsize=8)
    fig.suptitle("Cinco ordenações por tamanho e cenário")
    fig.tight_layout()
    fig.savefig(pasta / "ordenacao.png", dpi=180)
    plt.close(fig)

    with (pasta / "busca.csv").open(encoding="utf-8", newline="") as arquivo:
        dados = tuple(csv.DictReader(arquivo))
    fig, eixo = plt.subplots(figsize=(8, 4.5))
    for metodo in ("sequencial", "binaria", "bst", "hash"):
        pares = tuple((int(linha["tamanho"]), float(linha["tempo_ms"]))
                      for linha in dados if linha["metodo"] == metodo)
        eixo.plot(tuple(x for x, _ in pares), tuple(y for _, y in pares), marker="o", label=metodo)
    eixo.set(xlabel="Registros", ylabel="Tempo para 200 consultas (ms)", title="Quatro formas de busca")
    eixo.set_yscale("log")
    eixo.grid(True, alpha=0.3)
    eixo.legend()
    fig.tight_layout()
    fig.savefig(pasta / "busca.png", dpi=180)
    plt.close(fig)


def executar(rapido=False, pasta=None):
    pasta = pasta_destino(rapido, pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    tamanhos = (100, 500) if rapido else (1000, 10000, 50000)
    gravar_csv(pasta / "ordenacao.csv", ("tamanho", "cenario", "algoritmo", "tempo_ms"), medir_ordenacao(tamanhos))
    gravar_csv(pasta / "busca.csv", ("tamanho", "metodo", "consultas", "encontrados", "tempo_ms"), medir_busca(tamanhos))
    gravar_csv(pasta / "prefixo.csv", ("tamanho", "metodo", "consultas", "correspondencias", "tempo_ms"), medir_prefixo(tamanhos))
    gravar_csv(pasta / "bst_desbalanceamento.csv", ("tamanho", "cenario", "altura", "ns_por_busca"), medir_desbalanceamento((100, 500) if rapido else (1000, 3000, 5000)))
    gerar_graficos(pasta)
    print(f"Resultados em {pasta.resolve()}")


PASTA_OFICIAL = Path("benchmark/resultados")
PASTA_RAPIDA = Path("benchmark/resultados_rapido")


def pasta_destino(rapido, pasta=None):
    """Pós: pasta onde gravar; o modo rápido nunca cai na pasta oficial por padrão.

    Os CSVs/PNGs oficiais sustentam as tabelas do relatório; sobrescrevê-los
    com 100/500 itens faria o PDF divergir dos arquivos entregues.
    """
    if pasta is not None:
        return Path(pasta)
    return PASTA_RAPIDA if rapido else PASTA_OFICIAL


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rapido", action="store_true",
                        help="verifica a execução com tamanhos reduzidos (grava em benchmark/resultados_rapido)")
    parser.add_argument("--pasta", type=Path, default=None,
                        help="pasta de saída; padrão: benchmark/resultados, ou resultados_rapido com --rapido")
    argumentos = parser.parse_args()
    executar(argumentos.rapido, pasta_destino(argumentos.rapido, argumentos.pasta))
