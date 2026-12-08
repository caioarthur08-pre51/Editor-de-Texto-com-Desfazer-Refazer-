"""Sequência única de demonstração para os três cadernos coloridos.

As ações são metas de ensaio, não tempos medidos. A preparação ocorre antes
do relógio; a ordem de execução é amarelo, laranja e azul, sem reiniciar o
console entre os blocos.
"""

PREPARO = (
    'python -c "from exemplos.preparar import preparar; preparar(\'dados_defesa_ensaio\')"',
    'python -c "from dominio.console import executar; executar(\'dados_defesa_ensaio\')"',
)

COMANDOS = {
    "AMARELO": [
        dict(janela="0:00-1:20", segundos=25,
             entrada="`2` -> ID `1`; `5`",
             efeito="Seleciona Jardim de Palavras e mostra as três linhas; a seta marca o cursor.",
             codigo="`dominio/console.py` 69-82; `dominio/catalogo.py` 13-27; `main.py` 3-7"),
        dict(janela="1:20-2:40", segundos=8,
             entrada="`2` -> `Enter`",
             efeito="Lista os dois documentos e seus IDs sem trocar o documento ativo.",
             codigo="`dominio/console.py` 69-74; `dominio/catalogo.py` 44-64"),
        dict(janela="2:40-4:00", segundos=25,
             entrada="`6` -> `Linha de ensaio.`; `5`",
             efeito="Insere uma quarta linha após o cursor e mostra a nova seta.",
             codigo="`dominio/editor.py` 65-78; `tads/lista_dupla.py` 55-79"),
        dict(janela="4:00-5:20", segundos=20,
             entrada="`9`; `5`; `10`; `5`",
             efeito="Sobe e desce uma linha; só a posição da seta muda, não o texto.",
             codigo="`dominio/editor.py` 120-126; `tads/lista_dupla.py` 113-127"),
        dict(janela="5:20-6:40", segundos=15,
             entrada="`14`; `5`",
             efeito="Desfaz a inserção; o documento volta às três linhas originais.",
             codigo="`dominio/editor.py` 55-78, 256-269; `tads/pilha.py` 35-46"),
    ],
    "LARANJA": [
        dict(janela="6:40-8:00", segundos=35,
             entrada="`16` -> `inserir` -> `Linha de ensaio.`; `16` -> `alterar` -> `Linha de ensaio revisada.`; `17`; `5`",
             efeito="A fila executa dois comandos FIFO; a linha final já aparece revisada.",
             codigo="`dominio/console.py` 103-108; `tads/fila.py` 42-60; `dominio/editor.py` 222-254"),
        dict(janela="8:00-9:20", segundos=20,
             entrada="`14`; `5`; `15`; `5`; `14`; `5`",
             efeito="Um undo remove todo o lote; redo reaplica; o segundo undo restaura o original.",
             codigo="`dominio/editor.py` 222-269; `tads/pilha.py` 35-46"),
        dict(janela="9:20-10:40", segundos=30,
             entrada="`18` -> `casa`; `19` -> `casa` -> `lar`; `5`; `14`; `5`",
             efeito="Localiza duas ocorrências, troca as duas e as restaura em um undo.",
             codigo="`dominio/console.py` 109-123; `dominio/editor.py` 192-220; `dominio/texto.py` 20-50"),
        dict(janela="10:40-12:00", segundos=14,
             entrada="`27` -> versão `1` -> `n`",
             efeito="Lê o snapshot numerado sem restaurá-lo; o texto ativo permanece igual.",
             codigo="`dominio/console.py` 176-187; `dominio/persistencia.py` 98-125, 139-158"),
        dict(janela="12:00-13:20", segundos=20,
             entrada="Console: `28`; `5`; segundo PowerShell: `Get-Content .\\dados_defesa_ensaio\\documento_1.txt`",
             efeito="Salva em disco, confirma o texto no console e no arquivo .txt; entrega o original ao azul.",
             codigo="`dominio/console.py` 188-190; `dominio/persistencia.py` 54-79"),
    ],
    "AZUL": [
        dict(janela="13:20-14:40", segundos=15,
             entrada="`20`",
             efeito="Mostra linhas, 23 palavras, ranking, ordem alfabética e matriz de letras.",
             codigo="`dominio/console.py` 124-133; `dominio/texto.py` 15-50; `dominio/analise.py` 29-65"),
        dict(janela="14:40-16:00", segundos=15,
             entrada="`21` -> outro ID `2`",
             efeito="Exibe união 21, interseção 10 e Jaccard 0,4762.",
             codigo="`dominio/console.py` 134-141; `dominio/analise.py` 35-51; `tads/conjunto.py`"),
        dict(janela="16:00-17:20", segundos=32,
             entrada="`22` -> `árvore`; `23` -> prefixo `ár` -> correção `arvore`",
             efeito="Mostra BFS/DFS, sugestões BST/hash e correção sem alterar o documento.",
             codigo="`dominio/console.py` 142-157; `dominio/analise.py` 68-116; `tads/grafo.py`; `tads/arvore_bst.py`; `tads/tabela_hash.py`"),
        dict(janela="17:20-18:40", segundos=18,
             entrada="`24` -> campo `palavras`; apontar CSVs já abertos",
             efeito="Ordena o cadastro com os cinco algoritmos; compara a pequena execução aos dados de 50.000 registros.",
             codigo="`dominio/console.py` 158-166; `algoritmos/ordenacao.py`; `benchmark/resultados/ordenacao.csv` 32-36; `benchmark/resultados/bst_desbalanceamento.csv` 6-7"),
        dict(janela="18:40-20:00", segundos=10,
             entrada="Apontar `relatorio/relatorio_tecnico.pdf` páginas 8-9; sem novo comando no menu",
             efeito="Relaciona as medições ao uso de hash e índice ordenado; conclui com o programa ainda aberto.",
             codigo="`relatorio/relatorio_tecnico.pdf` páginas 8-9; `dominio/analise.py` 85-116"),
    ],
}

assert tuple(COMANDOS) == ("AMARELO", "LARANJA", "AZUL")
assert all(len(passos) == 5 for passos in COMANDOS.values())
