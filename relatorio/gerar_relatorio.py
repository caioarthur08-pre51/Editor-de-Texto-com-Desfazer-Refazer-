"""Gera o relatório técnico PDF apenas a partir do código e dos CSVs medidos."""

import csv
from datetime import datetime
from html import escape
from pathlib import Path
import platform
import re
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
)


RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "benchmark" / "resultados"
DESTINO = RAIZ / "relatorio" / "relatorio_tecnico.pdf"


def ler_csv(nome):
    with (RESULTADOS / nome).open(encoding="utf-8", newline="") as arquivo:
        return tuple(csv.DictReader(arquivo))


def registrar_fontes():
    pasta = Path("C:/Windows/Fonts")
    if (pasta / "arial.ttf").exists():
        pdfmetrics.registerFont(TTFont("Texto", str(pasta / "arial.ttf")))
        pdfmetrics.registerFont(TTFont("TextoNegrito", str(pasta / "arialbd.ttf")))
    else:
        import reportlab
        fonte = Path(reportlab.__file__).parent / "fonts"
        pdfmetrics.registerFont(TTFont("Texto", str(fonte / "Vera.ttf")))
        pdfmetrics.registerFont(TTFont("TextoNegrito", str(fonte / "VeraBd.ttf")))
    pdfmetrics.registerFontFamily("Texto", normal="Texto", bold="TextoNegrito")


def estilos():
    base = getSampleStyleSheet()
    base.add(ParagraphStyle(name="TituloCapaX", fontName="TextoNegrito", fontSize=19, leading=24,
                            textColor=colors.HexColor("#123d53"), spaceAfter=14, alignment=TA_CENTER))
    base.add(ParagraphStyle(name="SubtituloX", fontName="Texto", fontSize=11, leading=16,
                            textColor=colors.HexColor("#345d6a"), alignment=TA_CENTER, spaceAfter=12))
    base.add(ParagraphStyle(name="SecaoX", fontName="TextoNegrito", fontSize=14.2, leading=19,
                            textColor=colors.HexColor("#123d53"), spaceBefore=5, spaceAfter=8))
    base.add(ParagraphStyle(name="SubsecaoX", fontName="TextoNegrito", fontSize=11.3, leading=15.5,
                            textColor=colors.HexColor("#1d5264"), spaceBefore=5, spaceAfter=5))
    base.add(ParagraphStyle(name="CorpoX", fontName="Texto", fontSize=10.1, leading=14.4,
                            spaceAfter=8))
    base.add(ParagraphStyle(name="PequenoX", fontName="Texto", fontSize=8.7, leading=12.2,
                            spaceAfter=5))
    base.add(ParagraphStyle(name="CabecalhoX", fontName="TextoNegrito", fontSize=8.1, leading=11,
                            textColor=colors.white))
    base.add(ParagraphStyle(name="CelulaX", fontName="Texto", fontSize=8.0, leading=11.2))
    return base


def p(texto, estilo="CorpoX"):
    texto = re.sub(r"`([^`]+)`", r'<font name="TextoNegrito">\1</font>', texto)
    return Paragraph(texto, ESTILOS[estilo])


def tabela(cabecalho, linhas, larguras=None):
    dados = tuple(p(escape(str(c)), "CabecalhoX") for c in cabecalho),
    dados += tuple(tuple(p(str(c), "CelulaX") for c in linha) for linha in linhas)
    objeto = Table(dados, colWidths=larguras, repeatRows=1, hAlign="LEFT")
    objeto.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1c5968")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), (colors.white, colors.HexColor("#eef4f5"))),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#123d53")),
    ]))
    return objeto


def rodape(canvas, documento):
    canvas.saveState()
    canvas.setFont("Texto", 7)
    canvas.setFillColor(colors.HexColor("#52616b"))
    canvas.drawString(1.7 * cm, 1.05 * cm, "Estrutura de Dados · Editor de texto")
    canvas.drawRightString(A4[0] - 1.7 * cm, 1.05 * cm, f"Página {documento.page}")
    canvas.restoreState()


def numero(t, casas=2):
    return f"{float(t):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def linha_medida(dados, tamanho, cenario, algoritmo):
    for linha in dados:
        if int(linha["tamanho"]) == tamanho and linha["cenario"] == cenario and linha["algoritmo"] == algoritmo:
            return float(linha["tempo_ms"])
    raise ValueError(f"Medição ausente: {tamanho}/{cenario}/{algoritmo}")


def gerar():
    global ESTILOS
    registrar_fontes()
    ESTILOS = estilos()
    data_relatorio = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y")
    ordenacao = ler_csv("ordenacao.csv")
    busca = ler_csv("busca.csv")
    prefixo = ler_csv("prefixo.csv")
    bst = ler_csv("bst_desbalanceamento.csv")
    esperados = {(1000, c, a) for c in ("aleatoria", "ordenada", "inversa")
                 for a in ("bubblesort", "selectionsort", "insertionsort", "quicksort", "mergesort")}
    for n in (10000, 50000):
        esperados.update((n, c, a) for c in ("aleatoria", "ordenada", "inversa")
                         for a in ("bubblesort", "selectionsort", "insertionsort", "quicksort", "mergesort"))
    presentes = {(int(r["tamanho"]), r["cenario"], r["algoritmo"]) for r in ordenacao}
    if presentes != esperados:
        raise ValueError("Benchmark incompleto: relatório exige 45 medições de ordenação")
    if len(busca) != 12 or len(prefixo) != 6 or len(bst) != 6:
        raise ValueError("Benchmark de buscas, prefixos ou desbalanceamento incompleto")
    if any(int(r["encontrados"]) != 100 for r in busca):
        raise ValueError("Comparação de busca com acertos divergentes")
    for n in (1000, 10000, 50000):
        contagens = tuple(int(r["correspondencias"]) for r in prefixo if int(r["tamanho"]) == n)
        if len(contagens) != 2 or contagens[0] != contagens[1]:
            raise ValueError(f"BST e hash divergem no prefixo com {n} termos")
    for figura in ("ordenacao.png", "busca.png"):
        if not (RESULTADOS / figura).exists():
            raise ValueError(f"Gráfico ausente: {figura}")

    historia = []
    historia += [Spacer(1, 1.7 * cm), p("TRABALHO FINAL — ESTRUTURA DE DADOS", "SubtituloX"),
                 p("Editor de texto com desfazer e refazer", "TituloCapaX"),
                 p(f"Relatório técnico · {data_relatorio}", "SubtituloX"), Spacer(1, 0.5 * cm),
                 p("<b>Equipe:</b> Caio Rocha, Guilherme Almeida, Letícia Costa e Larissa Costa."),
                 p("<b>Aplicação:</b> editor em console para criar e modificar documentos fictícios, navegar entre linhas, desfazer/refazer, executar macros, analisar vocabulário e comparar textos."),
                 p("<b>Complementares escolhidas:</b> localizar/substituir com contagem de ocorrências e histórico de versões salvas. A equipe tem quatro integrantes e optou por duas complementares, acima do mínimo de uma previsto para grupos desse tamanho."),
                 p("<b>Escopo:</b> os TADs centrais foram implementados em módulos próprios. A lista nativa aparece como vetor fixo, matriz ou baldes da hash; registros de persistência usam JSON. O modo console opera por linha."),
                 p("<b>Produtos:</b> repositório com código Python e README, testes unittest, benchmark com CSVs e gráficos, e este relatório em PDF."),
                 p("<b>Resumo técnico:</b> a lista dupla mantém referências anterior/próximo e cursor; duas pilhas registram alterações; fila FIFO executa macros; BST e hash indexam termos; Conjunto permite união/interseção/diferença; bag-of-words e Jaccard conectam o projeto a IA e Ciência de Dados."),
                 PageBreak()]

    historia += [p("1. Mapeamento da ementa ao código", "SecaoX")]
    mapa = (
        ("1.1", "tads/lista_dupla.py; dominio/editor.py", "ListaDupla.inserir/remover; Editor.inserir_linha"),
        ("1.2", "dominio/texto.py; tads/lista_dupla.py", "matriz_letras; ListaDupla.inserir/remover (referências)"),
        ("1.3", "main.py; dominio/console.py", "executar; main só orquestra a interface"),
        ("1.4", "dominio/catalogo.py", "Catalogo.criar/listar/alterar/excluir"),
        ("1.5", "tads/lista_estatica.py", "inserir, remover, atualizar, consultar; clipboard 5"),
        ("2.1", "tads/lista_encadeada.py", "No; inserir_inicio; inserir_fim"),
        ("2.2", "tads/lista_encadeada.py", "inserir, remover, buscar, __iter__"),
        ("2.3", "tads/lista_dupla.py", "subir, descer, iterar_reverso; cursor"),
        ("2.4", "tads/pilha.py; tads/fila.py; dominio/editor.py", "Editor.desfazer/refazer; executar_macro"),
        ("2.5", "tads/arvore_bst.py; tads/grafo.py", "inserir/buscar/remover/em_ordem/pre_ordem/pos_ordem; Grafo.bfs/dfs"),
        ("3.1", "algoritmos/ordenacao.py", "bubblesort, selectionsort, insertionsort"),
        ("3.2", "algoritmos/ordenacao.py; benchmark/benchmark.py", "quicksort, mergesort, medir_ordenacao"),
        ("3.3", "algoritmos/busca.py; tads/tabela_hash.py", "sequencial, binaria, dispersao, definir"),
        ("3.4", "tads/conjunto.py; benchmark/benchmark.py", "inserir/remover/pertence/uniao/intersecao/diferenca; medir_desbalanceamento"),
        ("3.5", "dominio/analise.py", "bag_of_words, comparar (Jaccard)"),
    )
    historia += [tabela(("Item", "Módulo", "Função ou evidência"), mapa, (1.1 * cm, 6.9 * cm, 8.9 * cm)),
                 Spacer(1, 0.3 * cm),
                 p("A classificação de 2.1 e 2.2 foi separada apesar de o enunciado apresentá-las numa mesma linha. A BST e o grafo são ambos obrigatórios no item 2.5.", "PequenoX"),
                 PageBreak()]

    historia += [p("2. Interfaces e contratos de três TADs", "SecaoX"),
                 p("ListaDupla", "SubsecaoX"),
                 p("Estado: início, fim, cursor, índice do cursor e tamanho. Invariante: os ponteiros anterior/próximo são recíprocos; em lista vazia, os três nós são nulos e índice = -1. `inserir(i,texto)` exige 0 ≤ i ≤ tamanho e posiciona o cursor no novo nó. `remover(i)` exige uma linha existente e liga os vizinhos sem perder a cadeia. `subir/descer` exigem vizinho e deslocam o cursor exatamente um nó. `consultar(i)` não modifica a lista."),
                 p("Pilha", "SubsecaoX"),
                 p("Estado: topo e tamanho. `empilhar(x)` aceita qualquer registro de ação e torna x o topo; `desempilhar()` exige pilha não vazia, devolve o topo anterior e reduz o tamanho. A estrutura LIFO permite reverter a última edição; uma nova edição limpa a pilha de refazer. O lote de uma macro guarda suas ações e é revertido em ordem inversa."),
                 p("TabelaHash", "SubsecaoX"),
                 p("Estado: vetor de baldes, tamanho e contagem de colisões. `dispersao(chave)` exige string e devolve um índice válido pelo polinômio 31. `definir` insere ou atualiza; uma colisão cria entrada encadeada no mesmo balde. `remover` exige chave existente e preserva as ligações. A tabela redimensiona ao ultrapassar fator de carga 0,75, mantendo todas as entradas."),
                 p("Outros contratos e casos de borda", "SubsecaoX"),
                 p("ListaEstatica rejeita inserção cheia; listas e BST rejeitam índice/chave inexistentes; fila e pilha rejeitam remoção vazia; grafo rejeita origem ausente. As pré-condições são verificadas por `PrecondicaoErro`. Os métodos públicos têm pós-condições nas docstrings e os testes verificam os estados resultantes."),
                 PageBreak()]

    historia += [p("3. Modelo do editor e funcionalidades", "SecaoX"),
                 p("Cadastro, linhas e cursor", "SubsecaoX"),
                 p("`Catalogo` guarda registros `Documento` num vetor de capacidade fixa (100) e oferece inclusão, listagem, alteração e exclusão. Cada documento guarda linhas numa lista duplamente encadeada. Inserir ocorre depois do cursor; remover seleciona a próxima linha ou, no fim, a anterior. O contador de palavras é recalculado após edições e pode ser conferido pelo bag-of-words."),
                 p("Undo/redo, macros e recortes", "SubsecaoX"),
                 p("`Editor` registra deltas (`Acao`) para inserção, alteração e remoção; o custo de memória por edição simples é constante. Duas pilhas implementam undo/redo. Uma macro é uma fila de comandos em ordem FIFO; suas alterações viram um `Lote` desfeito de uma vez. Se um comando da macro falhar, as alterações anteriores do lote são revertidas. O clipboard é lista estática de cinco recortes recentes, descartando o mais antigo ao lotar."),
                 p("Complementares", "SubsecaoX"),
                 p("Localizar percorre a lista simples de palavras de cada linha. Substituir usa a palavra inteira, informa o número de ocorrências e agrupa as mudanças em um único undo. Versões salvas são snapshots `.txt` persistidos com metadados de linha; podem ser lidas e restauradas, e a restauração pode ser desfeita."),
                 p("Nos documentos fictícios criados por `exemplos/preparar.py`, o primeiro contém 23 palavras, o segundo 14; a união tem 21 termos e a interseção 10. A similaridade de Jaccard calculada pelo TAD Conjunto é 10/21 = 0,4762."),
                 p("Normalização, matriz e relações", "SubsecaoX"),
                 p("A tokenização usa letras Unicode, hífen interno e `casefold`; preserva acentos, ignora números e pontuação. A matriz linha × 26 conta letras, dobrando acentos apenas nessa estatística. O grafo não dirigido liga palavras distintas presentes na mesma linha; BFS/DFS navegam os componentes. O corretor consulta um pequeno léxico inicial fictício e sugere termos por distância de edição até 2. Os índices BST e hash são mantidos em cache por revisão do documento e reconstruídos após alteração de conteúdo."),
                 PageBreak()]

    historia += [p("4. Complexidade teórica e método experimental", "SecaoX"),
                 tabela(("Operação", "Tempo típico / pior", "Memória adicional"), (
                     ("Lista dupla: mover cursor", "O(1) / O(1)", "O(1)"),
                     ("Lista simples: buscar", "O(n) / O(n)", "O(1)"),
                     ("Pilha/fila: inserir ou retirar", "O(1) / O(1)", "O(1) por nó"),
                     ("BST: busca exata", "O(log V) / O(V)", "O(V) índice"),
                     ("Hash: busca/contagem", "O(1) esperado / O(V)", "O(V) índice"),
                     ("Conjunto: união/interseção", "O(|A|+|B|) esperado", "O(|A|+|B|)"),
                     ("BFS/DFS", "O(V+E)", "O(V)"),
                     ("Bubble/Selection/Insertion", "O(n²), salvo melhor O(n) em Bubble/Insertion", "O(1)"),
                     ("Quick/Merge", "Quick médio O(n log n), pior O(n²); Merge O(n log n)", "Quick pilha; Merge O(n)"),
                 ), (5.1 * cm, 8 * cm, 3.8 * cm)),
                 Spacer(1, 0.25 * cm),
                 p("No aplicativo, o menu 24 aplica os cinco algoritmos ao vetor de registros `Documento` por título ou número de palavras. O benchmark usa `perf_counter_ns`, semente 2026 e registros sintéticos com chave única. Cada ordenação recebe uma cópia do mesmo vetor de seu tamanho/cenário; a validação da ordem ocorre fora do tempo medido. São 45 medições: 5 algoritmos × 3 tamanhos × 3 cenários. Cada busca usa 100 chaves presentes e 100 ausentes; a construção dos índices não entra no tempo da consulta."),
                 p(f"Ambiente de geração deste relatório: {escape(platform.system())} {escape(platform.release())}, Python {platform.python_version()}. As medições são de uma execução nesta máquina, sem intervalos de confiança. Devem ser interpretadas junto às classes assintóticas, não como constantes universais. Para autocompletar, a BST produz intervalo por prefixo em ordem; a hash percorre todas as chaves. O benchmark de prefixo conta todas as correspondências para tornar a comparação funcionalmente equivalente."),
                 PageBreak()]

    nomes = (("bubblesort", "Bubble"), ("selectionsort", "Selection"), ("insertionsort", "Insertion"),
             ("quicksort", "Quick"), ("mergesort", "Merge"))
    historia += [p("5. Resultados das cinco ordenações", "SecaoX"),
                 p("Tabela: tempo em segundos, arredondado a três casas; o CSV conserva milissegundos. Os três cenários e os três tamanhos foram executados integralmente."),
                 tabela(("n", "Cenário", "Bubble", "Selection", "Insertion", "Quick", "Merge"),
                        tuple((str(n), c, *(numero(linha_medida(ordenacao, n, c, a) / 1000, 3) for a, _ in nomes))
                              for n in (1000, 10000, 50000) for c in ("aleatoria", "ordenada", "inversa")),
                        (1.2 * cm, 2.1 * cm, 2.7 * cm, 2.7 * cm, 2.7 * cm, 2.7 * cm, 2.7 * cm)),
                 Spacer(1, 0.3 * cm),
                 Image(str(RESULTADOS / "ordenacao.png"), width=16.4 * cm, height=4.9 * cm),
                 p("No vetor já ordenado, Bubble e Insertion terminam quase linearmente; Selection continua quadrático. Quick usa pivô central e partição de três vias, por isso a entrada ordenada não induz necessariamente o pior caso nesta implementação. Merge preserva O(n log n) em todos os cenários e usa vetor auxiliar.", "PequenoX"),
                 PageBreak()]

    historia += [p("6. Busca exata, prefixo e balanceamento", "SecaoX"),
                 p("Cada linha abaixo é o tempo total de 200 consultas em milissegundos, com 100 acertos e 100 ausências."),
                 tabela(("Registros", "Sequencial", "Binária", "BST", "Hash"),
                        tuple((str(n), *(numero(next(float(r["tempo_ms"]) for r in busca
                                                  if int(r["tamanho"]) == n and r["metodo"] == metodo))
                                        for metodo in ("sequencial", "binaria", "bst", "hash")))
                              for n in (1000, 10000, 50000)),
                        (2.4 * cm, 3.3 * cm, 3.3 * cm, 3.3 * cm, 3.3 * cm)),
                 Spacer(1, 0.2 * cm),
                 Image(str(RESULTADOS / "busca.png"), width=12.7 * cm, height=6.8 * cm),
                 p("Busca binária exige vetor previamente ordenado; a BST aleatória tende a altura logarítmica; a hash depende do fator de carga e das colisões. A comparação não inclui custo de construção, portanto descreve consultas repetidas em índices prontos."),
                 PageBreak()]

    historia += [p("7. Prefixo, BST ordenada e estudo de caso ENADE", "SecaoX"),
                 p("A tabela de prefixo soma 30 consultas por método; o número de correspondências foi conferido entre BST e hash."),
                 tabela(("V", "BST (ms)", "Hash (ms)", "Correspondências"),
                        tuple((str(n),
                               numero(next(float(r["tempo_ms"]) for r in prefixo if int(r["tamanho"]) == n and r["metodo"] == "bst")),
                               numero(next(float(r["tempo_ms"]) for r in prefixo if int(r["tamanho"]) == n and r["metodo"] == "hash")),
                               next(r["correspondencias"] for r in prefixo if int(r["tamanho"]) == n and r["metodo"] == "bst"))
                              for n in (1000, 10000, 50000)),
                        (2 * cm, 3 * cm, 3 * cm, 5 * cm)),
                 Spacer(1, 0.2 * cm),
                 p("Desbalanceamento: altura em nós e tempo médio de 500 buscas pela última chave. A inserção ordenada cria uma cadeia, enquanto a ordem aleatória tende a árvore bem mais baixa."),
                 tabela(("V", "Inserção", "Altura", "ns/busca"),
                        tuple((r["tamanho"], r["cenario"], r["altura"], numero(r["ns_por_busca"])) for r in bst),
                        (2 * cm, 3.4 * cm, 2.5 * cm, 3.3 * cm)),
                 Spacer(1, 0.15 * cm),
                 p("<b>Situação-problema (estilo ENADE):</b> um editor colaborativo passa a manter um milhão de palavras distintas. Ele precisa atualizar contagens, buscar termos exatos e oferecer sugestões por prefixo em ordem alfabética. Parte do vocabulário chega já em ordem alfabética. Compare BST simples e tabela hash quanto a tempo, memória e escalabilidade e indique a estrutura para cada operação."),
                 p("<b>Resposta fundamentada:</b> para contar frequência e localizar palavra exata, a tabela hash é recomendada: O(1) esperado por atualização/consulta, memória O(V), com controle de fator de carga e colisões. A BST simples tem O(log V) quando bem distribuída, mas a inserção ordenada produz altura V e busca/inserção O(V); construir a árvore assim pode custar O(V²). As alturas e tempos medidos acima ilustram a degradação antes mesmo da escala de um milhão."),
                 p("Para autocompletar por prefixo com saída alfabética, a BST permite localizar a faixa e percorrer k resultados, O(h+k) em condições adequadas; a hash simples examina V chaves e ainda exige ordenação da saída. Como a entrada pode vir ordenada, a BST não balanceada é inadequada nessa escala. Uma AVL manteria h = O(log V), mas não foi implementada. A solução recomendada combina hash para contagem exata e um índice ordenado balanceado para prefixos, aceitando memória linear para ambos os índices."),
                 PageBreak()]

    historia += [p("8. Validação, limites e reprodutibilidade", "SecaoX"),
                 p("`python -m unittest discover -s testes -v` executa testes para lista estática, lista simples, lista dupla, pilha, fila, BST, hash, Conjunto e grafo. Exercita estrutura vazia, capacidade cheia, elemento ausente, colisão, remoção de raiz da BST, percursos, BFS/DFS, undo/redo, macro falha, substituição em lote, persistência e restauração de versão. O benchmark verifica a ordem produzida antes de gravar cada medição."),
                 p("Para repetir os números: instalar `requirements-benchmark.txt`, executar `python -m benchmark.benchmark` e consultar os CSVs/PNGs em `benchmark/resultados/`. O README descreve a execução do console e o exemplo fictício (`python -m exemplos.preparar`). A execução completa pode ser longa por causa dos algoritmos O(n²) em 50 mil registros."),
                 p("Limites conhecidos: o cadastro de documentos tem capacidade 100, o clipboard 5; o léxico inicial do corretor é pequeno e fictício; a coocorrência de todas as palavras numa linha longa pode gerar muitas arestas. O editor é por linha e não oferece colaboração simultânea. Dados dos exemplos são fictícios. Para os dois documentos vazios, Jaccard foi definido como 1."),
                 p("<b>Uso de IA:</b> Codex apoiou o planejamento e a implementação inicial de `tads/`, `algoritmos/`, `dominio/`, `benchmark/`, testes, README e deste gerador de relatório. Nos commits das etapas 2 e 3, Guilherme declarou apoio de Claude Opus 5.5 para revisar TADs, catálogo, dicionário, testes e guia de estudo. Codex fez uma correção adicional de atualização parcial do cadastro antes do merge. Todos os integrantes devem revisar, modificar, testar e explicar o código; a autoria individual deve corresponder aos commits reais, sem atribuição fictícia."),
                 Spacer(1, 0.35 * cm)]

    historia += [p("9. Divisão planejada, conclusão e referências", "SecaoX"),
                 p("A distribuição abaixo registra responsabilidade de revisão e evolução, não comprovação de trabalho já realizado. O histórico Git e a defesa devem confirmar a contribuição efetiva de cada integrante."),
                 tabela(("Integrante", "Etapas", "Síntese"), (
                     ("Caio Rocha", "1, 9, 12", "Requisitos, auditoria e preparação da defesa"),
                     ("Guilherme Almeida", "2, 3, 7, 11", "TADs, índices, complementares e conformidade"),
                     ("Letícia Costa", "5, 10", "Fluxo de edição e relatório técnico"),
                     ("Larissa Costa", "4, 6, 8", "Análise textual, benchmark e integração"),
                 ), (4 * cm, 2.1 * cm, 10.8 * cm)),
                 Spacer(1, 0.4 * cm),
                 p("<b>Conclusão:</b> o editor demonstra as estruturas exigidas em funções do tema, e os CSVs permitem confrontar a teoria com os tempos medidos. A defesa oral deve usar a versão final do código e do relatório, nunca funcionalidades presumidas. O grupo deverá comprovar individualmente domínio das pré-condições, ponteiros, complexidades, colisões, balanceamento e possíveis alterações ao vivo."),
                 p(f"<b>Referências:</b> UNI-CET, <i>Trabalho Final — Estrutura de Dados</i>, enunciado da disciplina, 2026. Código-fonte, testes, README e arquivos CSV/PNG deste repositório, revisão de {data_relatorio}."),
                 p("<b>Distribuição detalhada:</b> `PLANO_ETAPAS.md`. Antes da entrega, conferir e atualizar a declaração de contribuições com o histórico Git real.", "PequenoX")]

    documento = SimpleDocTemplate(str(DESTINO), pagesize=A4, rightMargin=1.7 * cm,
                                  leftMargin=1.7 * cm, topMargin=1.6 * cm, bottomMargin=1.55 * cm,
                                  title="Relatório técnico — Editor de texto", author="Equipe do Editor")
    documento.build(historia, onFirstPage=rodape, onLaterPages=rodape)
    print(DESTINO)


if __name__ == "__main__":
    gerar()
