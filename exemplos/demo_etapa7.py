"""Demonstração da Etapa 7 pelo console real, em duas execuções separadas.

Uso (na raiz do projeto):  python -m exemplos.demo_etapa7
Cria a pasta isolada ``dados_demo_etapa7`` (ignorada pelo Git), apaga a
anterior e imprime só as respostas do console, sem repetir o menu.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "dados_demo_etapa7"

# Cada item: (comentário mostrado na transcrição, entradas digitadas)
SESSAO_1 = (
    ("Cria um documento fictício", ("1", "Relato da Vila", "Ana Exemplo")),
    ("Seleciona o documento", ("2", "1")),
    ("Digita quatro linhas (uma em branco)", (
        "6", "A casa da vila era azul.",
        "6", "",
        "6", "Casa, CASA e casa: três vezes.",
        "6", "O casado mora na casa-azul.",
    )),
    ("Mostra o texto", ("5",)),
    ("Salva a versão 1", ("26",)),
    ("Localiza 'casa' (palavra inteira, sem diferenciar maiúsculas)", ("18", "casa")),
    ("Substitui 'casa' por 'sala'", ("19", "casa", "sala")),
    ("Localiza de novo: nenhuma ocorrência", ("18", "casa")),
    ("Um único desfazer reverte as quatro trocas", ("14", "5")),
    ("Refaz o lote", ("15", "5")),
    ("Acrescenta uma linha final", ("6", "Fim do relato.")),
    ("Salva a versão 2 e sai (o programa encerra)", ("26", "0")),
)

SESSAO_2 = (
    ("Nova execução: lista o cadastro carregado do disco", ("2", "1")),
    ("Mostra o texto (veio do .txt)", ("5",)),
    ("Desfazer não tem o que desfazer: as pilhas eram da sessão anterior", ("14",)),
    ("Lista as versões e restaura a versão 1", ("27", "1", "s", "5")),
    ("Contagem depois da restauração (17 palavras; antes eram 20)", ("2", "")),
    ("Desfaz a restauração (volta ao texto da versão 2, 20 palavras)", ("14", "5", "2", "")),
    ("Versão inexistente", ("27", "9")),
    ("Sai salvando", ("0",)),
)


def rodar(sessao):
    entradas = "\n".join(valor for _, passo in sessao for valor in passo) + "\n"
    ambiente = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    codigo = "from dominio.console import executar; import sys; executar(sys.argv[1])"
    resultado = subprocess.run(
        (sys.executable, "-c", codigo, str(PASTA)), input=entradas, cwd=RAIZ,
        capture_output=True, text=True, encoding="utf-8", env=ambiente, timeout=60,
    )
    return resultado.stdout


def limpar(saida):
    """Remove o menu repetido e os prompts, deixando só o que o console respondeu."""
    ignorar = False
    for linha in saida.splitlines():
        if linha.startswith("1  Criar documento"):
            ignorar = True
        if ignorar:
            if linha.startswith("0  Salvar e sair"):
                ignorar = False
            continue
        linha = linha.replace("Opção: ", "").strip()
        if linha and not linha.startswith("Documento ativo:"):
            yield linha


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    shutil.rmtree(PASTA, ignore_errors=True)
    for numero, sessao in enumerate((SESSAO_1, SESSAO_2), 1):
        print(f"===== Execução {numero} =====")
        print("Roteiro:")
        for comentario, passo in sessao:
            print(f"  - {comentario}: {' | '.join(repr(v) for v in passo)}")
        print("Saída do console:")
        for linha in limpar(rodar(sessao)):
            print(f"  {linha}")
    print(f"Arquivos gravados em {PASTA.name}/:")
    for arquivo in sorted(PASTA.rglob("*")):
        if arquivo.is_file():
            print(f"  {arquivo.relative_to(PASTA).as_posix()}")


if __name__ == "__main__":
    main()
