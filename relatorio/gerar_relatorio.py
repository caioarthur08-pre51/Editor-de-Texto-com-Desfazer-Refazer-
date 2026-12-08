"""Gera o relatório técnico PDF apenas a partir do código e dos CSVs medidos."""

import csv
from datetime import datetime
from html import escape
from pathlib import Path
import math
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
    base.add(ParagraphStyle(name="CorpoX", fontName="Texto", fontSize=10.7, leading=15.2,
                            spaceAfter=8))
    base.add(ParagraphStyle(name="PequenoX", fontName="Texto", fontSize=8.7, leading=12.2,
                            spaceAfter=5))
    base.add(ParagraphStyle(name="CabecalhoX", fontName="TextoNegrito", fontSize=8.1, leading=11,
                            textColor=colors.white))
    base.add(ParagraphStyle(name="CelulaX", fontName="Texto", fontSize=8.6, leading=11.6))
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
    if presentes != esperados or len(ordenacao) != len(esperados):
        raise ValueError("Benchmark incompleto: relatório exige 45 medições de ordenação")
    if len(busca) != 12 or len(prefixo) != 6 or len(bst) != 6:
        raise ValueError("Benchmark de buscas, prefixos ou desbalanceamento incompleto")
    tamanhos = (1000, 10000, 50000)
    for dados, campo, esperado in (
        (busca, "metodo", {(n, m) for n in tamanhos for m in ("sequencial", "binaria", "bst", "hash")}),
        (prefixo, "metodo", {(n, m) for n in tamanhos for m in ("bst", "hash")}),
        (bst, "cenario", {(n, c) for n in (1000, 3000, 5000) for c in ("ordenada", "aleatoria")}),
    ):
        chaves = {(int(r["tamanho"]), r[campo]) for r in dados}
        if chaves != esperado or len(dados) != len(esperado):
            raise ValueError("Combinações ausentes ou duplicadas no benchmark")
    for dados, campo in ((ordenacao, "tempo_ms"), (busca, "tempo_ms"),
                         (prefixo, "tempo_ms"), (bst, "ns_por_busca")):
        if any(not math.isfinite(float(r[campo])) or float(r[campo]) <= 0 for r in dados):
            raise ValueError("Tempo de medição inválido")
    if any(int(r["encontrados"]) != 100 or int(r["consultas"]) != 200 for r in busca):
        raise ValueError("Comparação de busca com acertos divergentes")
    if any(int(r["consultas"]) != 30 for r in prefixo):
        raise ValueError("Número de consultas por prefixo divergente")
    for n in tamanhos:
        contagens = tuple(int(r["correspondencias"]) for r in prefixo if int(r["tamanho"]) == n)
        if len(contagens) != 2 or contagens[0] != contagens[1]:
            raise ValueError(f"BST e hash divergem no prefixo com {n} termos")
    for figura in ("ordenacao.png", "busca.png"):
        if not (RESULTADOS / figura).exists():
            raise ValueError(f"Gráfico ausente: {figura}")

    historia = []
    historia += [Spacer(1, 1.7 * cm), p("TRABALHO FINAL — ESTRUTURA DE DADOS", "SubtituloX"),
                 p("Editor de texto com desfazer e refazer", "TituloCapaX"),
                 p(f"Relatório técnico · {data_relatorio}", "SubtituloX"), p("Base técnica: 1ebdfbf · Grupo 2 · UNI-CET", "SubtituloX"), Spacer(1, 0.5 * cm),
                 p("<b>Equipe:</b> Caio Rocha, Guilherme Almeida, Letícia Costa e Larissa Costa."),
                 p("<b>Aplicação:</b> editor em console para criar e modificar documentos fictícios, navegar entre linhas, desfazer/refazer, executar macros, analisar vocabulário e comparar textos."),
                 p("<b>Complementares escolhidas:</b> localizar/substituir com contagem de ocorrências e histórico de versões salvas. A equipe trabalha com quatro integrantes e escolheu duas complementares. O enunciado lista cinco integrantes para o tema; a composição e a aceitação de localizar/substituir como complementar distinta devem ser confirmadas pelo professor."),
                 p("<b>Escopo:</b> os TADs centrais foram implementados em módulos próprios. A lista nativa aparece como vetor fixo, matriz ou baldes da hash; registros de persistência usam JSON. O modo console opera por linha."),
                 p("<b>Produtos:</b> repositório com código Python e README, testes unittest, benchmark com CSVs e gráficos, e este relatório em PDF."),
                 p("<b>Resumo técnico:</b> a lista dupla mantém referências anterior/próximo e cursor; duas pilhas registram alterações; fila FIFO executa macros; BST e hash indexam termos; Conjunto permite união/interseção/diferença; bag-of-words e Jaccard conectam o projeto a IA e Ciência de Dados."),
                 PageBreak()]

    historia += [p("1. Mapeamento da ementa ao código", "SecaoX")]
    mapa = (
        ("1.1", "tads/lista_dupla.py; dominio/editor.py", "ListaDupla.inserir/remover; Editor._inserir/_alterar; test_fluxo_edicao"),
        ("1.2", "dominio/texto.py; tads/lista_dupla.py; tads/lista_estatica.py", "matriz_letras; NoDuplo; ListaEstatica.inserir; test_texto"),
        ("1.3", "main.py; dominio/console.py", "executar; test_console_integracao (opções 0–28)"),
        ("1.4", "dominio/catalogo.py", "Catalogo.criar/listar/alterar/excluir; test_catalogo"),
        ("1.5", "tads/lista_estatica.py; dominio/editor.py", "inserir, remover, atualizar, consultar; copiar_linha; test_lineares"),
        ("2.1", "tads/lista_encadeada.py; dominio/texto.py", "No; inserir_inicio/inserir_fim; palavras; test_lineares"),
        ("2.2", "tads/lista_encadeada.py", "inserir, remover, buscar, __iter__; test_lineares"),
        ("2.3", "tads/lista_dupla.py", "subir, descer, iterar_reverso; test_fluxo_edicao"),
        ("2.4", "tads/pilha.py; tads/fila.py; dominio/editor.py", "Pilha.empilhar/desempilhar; Fila.enfileirar/desenfileirar; Editor.desfazer/refazer/executar_macro"),
        ("2.5", "tads/arvore_bst.py; tads/grafo.py", "ArvoreBST.inserir, buscar, remover, em_ordem, pre_ordem, pos_ordem; Grafo.bfs/dfs; test_indexacao/test_grafo"),
        ("3.1", "algoritmos/ordenacao.py", "bubblesort, selectionsort, insertionsort; test_algoritmos"),
        ("3.2", "algoritmos/ordenacao.py; benchmark/benchmark.py", "quicksort, mergesort, medir_ordenacao; ordenacao.csv"),
        ("3.3", "algoritmos/busca.py; tads/tabela_hash.py; dominio/analise.py", "sequencial, binaria; dispersao/definir/obter; bag_of_words/autocompletar_hash; busca.csv"),
        ("3.4", "tads/conjunto.py; tads/arvore_bst.py; benchmark/benchmark.py", "inserir/remover/pertence/uniao/intersecao/diferenca; altura; medir_desbalanceamento"),
        ("3.5", "dominio/analise.py", "bag_of_words, vocabulario, comparar (Jaccard); test_analise"),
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
                 p("Exemplo verificável: em `test_insercao_invalida_preserva_estado` (test_fluxo_edicao.py), após inserir Casa azul, inserir o inteiro 123 deve lançar PrecondicaoErro antes de modificar as linhas. O teste confere conteúdo, cursor 0, duas palavras, uma ação de undo, redo vazio e revisão intacta. Na hash, `test_colisao_real_e_ambas_acessiveis` verifica Aa/BB no mesmo balde e recuperação de ambas. Na pilha, `test_pilha_vazia_e_um_elemento` verifica rejeição de remoção vazia. A busca de chave ausente na BST retorna o padrão; a remoção ausente é rejeitada."),
                 PageBreak()]

    historia += [p("3. Modelo do editor e funcionalidades", "SecaoX"),
                 p("Cadastro, linhas e cursor", "SubsecaoX"),
                 p("`Catalogo` guarda registros `Documento` num vetor de capacidade fixa (100) e oferece inclusão, listagem, alteração e exclusão. Cada documento guarda linhas numa lista duplamente encadeada. Inserir ocorre depois do cursor; remover seleciona a próxima linha ou, no fim, a anterior. O contador de palavras é recalculado após edições e pode ser conferido pelo bag-of-words."),
                 p("Undo/redo, macros e recortes", "SubsecaoX"),
                 p("`Editor` registra deltas (`Acao`) para inserção, alteração e remoção; cada delta contém quantidade constante de campos e referências, sem copiar todo o documento; os textos retidos pelo histórico podem variar em comprimento. Duas pilhas implementam undo/redo. Uma macro é uma fila de comandos em ordem FIFO; suas alterações viram um `Lote` desfeito de uma vez. Se um comando viola uma pré-condição, as alterações anteriores são revertidas em LIFO, o cursor é restaurado e a fila pendente é descartada. Nova edição válida limpa redo; navegar e copiar não entram no histórico. Recortar registra remoção e colar, inserção; undo atua no documento, não no clipboard. O clipboard é lista estática de cinco recortes recentes, descartando o mais antigo ao lotar."),
                 p("Complementares", "SubsecaoX"),
                 p("Localizar percorre a lista simples de palavras de cada linha. Substituir usa a palavra inteira, informa o número de ocorrências e agrupa as mudanças em um único undo. Editor.localizar/substituir_todas compartilham a tokenização; Persistencia.salvar_versao grava snapshots .txt e metadados .json (número, data, linhas e palavras). listar_versoes, ler_versao e restaurar_versao permitem consultar e restaurar um lote, com undo/redo. A persistência usa catálogo JSON e texto em disco; pilhas são da sessão."),
                 p("Nos documentos fictícios criados por `exemplos/preparar.py`, o primeiro contém 23 palavras, o segundo 14; a união tem 21 termos e a interseção 10. A similaridade de Jaccard calculada pelo TAD Conjunto é 10/21 = 0,4762."),
                 p("Normalização, matriz e relações", "SubsecaoX"),
                 p("A tokenização usa letras Unicode, hífen interno e `casefold`; preserva acentos compostos, ignora números e pontuação; a equivalência Unicode decomposto/composto (NFC) não está coberta. A matriz linha × 26 conta letras, dobrando acentos apenas nessa estatística. O grafo não dirigido liga palavras distintas presentes na mesma linha; BFS/DFS navegam os componentes. O corretor consulta o léxico inicial fictício e palavras do documento; sugere termos por distância de edição até 2. ranking ordena termos por frequência ou chave alfabética via Merge Sort. Os índices BST e hash são mantidos em cache por revisão do documento e reconstruídos após alteração de conteúdo."),
                 PageBreak()]

    historia += [p("4. Complexidade teórica e método experimental", "SecaoX"),
                 tabela(("Operação", "Tempo típico / pior", "Memória adicional"), (
                     ("Lista dupla: mover cursor", "O(1) / O(1)", "O(1)"),
                     ("Lista simples: buscar", "O(n) / O(n)", "O(1)"),
                     ("Pilha/fila: inserir ou retirar", "O(1) / O(1)", "O(1) por nó"),
                     ("BST: busca exata", "O(h); h = O(log V) se bem distribuída, O(V) se degenerada", "O(V) índice"),
                     ("Hash: busca/contagem", "O(1) esperado / O(V); inserção amortizada", "O(V) índice"),
                     ("Conjunto: união/interseção", "O(|A|+|B|) esperado", "O(|A|+|B|)"),
                     ("BFS/DFS", "O(V+E) esperado, com hash", "BFS O(V); DFS até O(E+V) (duplicatas na pilha)"),
                     ("Bubble/Selection/Insertion", "O(n²), salvo melhor O(n) em Bubble/Insertion", "O(1)"),
                     ("Quick/Merge", "Quick médio O(n log n), pior O(n²); Merge O(n log n)", "Quick O(log n) pilha; Merge O(n)"),
                 ), (5.1 * cm, 8 * cm, 3.8 * cm)),
                 Spacer(1, 0.25 * cm),
                 p("No aplicativo, o menu 24 aplica os cinco algoritmos ao vetor de registros `Documento` por título ou número de palavras. O benchmark usa `perf_counter_ns`, semente 2026 e registros sintéticos com chave única. Cada ordenação recebe uma cópia do mesmo vetor de seu tamanho/cenário; a validação da ordem ocorre fora do tempo medido. São 45 medições: 5 algoritmos × 3 tamanhos × 3 cenários. Cada busca usa 100 chaves presentes e 100 ausentes; a construção dos índices não entra no tempo da consulta."),
                 p("<b>Ambiente das medições (Etapa 6):</b> Windows 11, Python 3.13.14, Intel Core i5-10210U, 4 núcleos e 8 processadores lógicos, conforme docs/etapa6_analise_benchmark.md. Uma execução por combinação; não há desvio-padrão ou intervalo de confiança. Hardware, carga e comprimento das chaves podem influir nos resultados. Nesta revisão, os CSVs existentes foram conferidos, não repetidos integralmente."),
                 p("n = registros/linhas, V = termos ou vértices, E = arestas, h = altura. Custos de hash pressupõem chaves de tamanho limitado e dispersão adequada. Undo/redo não são O(1) como um todo: além das pilhas, há acesso por índice (até O(n)) e nova tokenização do texto. A fila da macro e a pilha de rollback processam k registros em O(k), além das operações sobre as linhas. A pilha explícita do Quick processa primeiro a partição menor, limitando as pendências a O(log n).", "PequenoX"),
                 PageBreak()]

    nomes = (("bubblesort", "Bubble"), ("selectionsort", "Selection"), ("insertionsort", "Insertion"),
             ("quicksort", "Quick"), ("mergesort", "Merge"))
    historia += [p("5. Resultados das cinco ordenações", "SecaoX"),
                 p("Tabela: tempo em segundos, arredondado a três casas; o CSV conserva milissegundos. Os três cenários e os três tamanhos foram executados integralmente."),
                 tabela(("n", "Cenário", "Bubble", "Selection", "Insertion", "Quick", "Merge"),
                        tuple((str(n), c, *(numero(linha_medida(ordenacao, n, c, a) / 1000, 3) for a, _ in nomes))
                              for n in (1000, 10000, 50000) for c in ("aleatoria", "ordenada", "inversa")),
                        (1.65 * cm, 2.0 * cm, 2.65 * cm, 2.65 * cm, 2.65 * cm, 2.65 * cm, 2.65 * cm)),
                 Spacer(1, 0.3 * cm),
                 Image(str(RESULTADOS / "ordenacao.png"), width=16.4 * cm, height=4.9 * cm),
                 p("<b>Figura 1.</b> Tempos em milissegundos, eixo vertical logarítmico. Fonte: ordenacao.png e ordenacao.csv (Etapa 6). A tabela acima converte os mesmos valores para segundos.", "PequenoX"),
                 p(f"<b>Aleatória:</b> em 50.000 registros, Bubble levou {numero(linha_medida(ordenacao,50000,'aleatoria','bubblesort')/1000,3)} s, contra {numero(linha_medida(ordenacao,50000,'aleatoria','quicksort')/1000,3)} s do Quick e {numero(linha_medida(ordenacao,50000,'aleatoria','mergesort')/1000,3)} s do Merge. O contraste é compatível com O(n²) versus O(n log n) médio/garantido, não uma prova assintótica isolada."),
                 p(f"<b>Ordenada:</b> Bubble encerra sem trocas e Insertion não desloca elementos (O(n)); para 50.000, {numero(linha_medida(ordenacao,50000,'ordenada','bubblesort'),4)} e {numero(linha_medida(ordenacao,50000,'ordenada','insertionsort'),4)} ms, frente a {numero(linha_medida(ordenacao,50000,'ordenada','selectionsort')/1000,3)} s do Selection, que continua comparando todos os pares restantes."),
                 p("<b>Inversa:</b> Bubble e Insertion realizam muitas trocas/deslocamentos; Selection mantém O(n²). Quick usa pivô central e partição em três vias: a entrada inversa ou ordenada não implica automaticamente pior caso. Merge mantém O(n log n) e vetor auxiliar O(n); Quick tem pior caso O(n²). Os tempos de 1.000 e 10.000 também constam da tabela; pequenas inversões de desempenho não invalidam a teoria."),
                 PageBreak()]

    historia += [p("6. Busca exata: quatro métodos", "SecaoX"),
                 p("Cada linha abaixo é o tempo total de 200 consultas em milissegundos, com 100 acertos e 100 ausências."),
                 tabela(("Registros", "Sequencial", "Binária", "BST", "Hash"),
                        tuple((str(n), *(numero(next(float(r["tempo_ms"]) for r in busca
                                                  if int(r["tamanho"]) == n and r["metodo"] == metodo))
                                        for metodo in ("sequencial", "binaria", "bst", "hash")))
                              for n in (1000, 10000, 50000)),
                        (2.4 * cm, 3.3 * cm, 3.3 * cm, 3.3 * cm, 3.3 * cm)),
                 Spacer(1, 0.2 * cm),
                 Image(str(RESULTADOS / "busca.png"), width=12.7 * cm, height=6.8 * cm),
                 p("<b>Figura 2.</b> Tempo para 200 consultas (ms), escala logarítmica. Fonte: busca.png e busca.csv (Etapa 6).", "PequenoX"),
                 p("Sequencial percorre até n registros (O(n)); binária divide o espaço de busca (O(log n)) e exige ordenação pela mesma chave. A BST depende da altura; hash depende da dispersão e das colisões. A preparação do vetor/índices não foi cronometrada, logo o resultado representa consultas sobre estruturas prontas."),
                 p("Para 50.000 registros, os CSVs indicam 2.720,9116 ms (sequencial), 1,4010 ms (binária), 0,6509 ms (BST) e 0,8256 ms (hash). A BST foi a mais rápida nos três tamanhos nesta execução; isso não invalida o O(1) esperado da hash, pois calcular o hash polinomial e percorrer colisões tem custo constante não desprezível. Nenhuma dessas observações garante a mesma ordem em outro ambiente."),
                 PageBreak()]

    historia += [p("7. Prefixo e desbalanceamento da BST", "SecaoX"),
                 p("A tabela de prefixo soma 30 consultas por método, três prefixos repetidos dez vezes. O número de correspondências acumuladas foi conferido entre BST e hash; a comparação conta resultados, não inclui ordenação extra na hash."),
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
                 p("Em 1.000 termos, hash (5,9197 ms) superou BST (12,8391 ms). Em 10.000 e 50.000, a BST foi mais rápida: 22,8811 ms contra 397,6262 ms no maior tamanho, com 20.000 correspondências acumuladas em ambos. A árvore poda ramos fora do intervalo, enquanto a hash varre os baldes e chaves. A quantidade de resultados e a forma da árvore afetam o custo."),
                 p("A inserção ordenada gera uma cadeia: para 5.000 termos, altura 5.000 contra 30 na aleatória, com 505.983,8 ns/busca contra 918,2 ns/busca. São médias de 500 buscas pela última chave, não médias de todas as chaves nem medições para um milhão. A BST não se balanceia automaticamente."),
                 PageBreak(),
                 p("8. Estudo de caso ENADE", "SecaoX"),
                 p("<b>Situação-problema (estilo ENADE):</b> um editor colaborativo passa a manter um milhão de palavras distintas. Ele precisa atualizar contagens, buscar termos exatos e oferecer sugestões por prefixo em ordem lexicográfica das chaves normalizadas. Parte do vocabulário chega já em ordem alfabética. Compare BST simples e tabela hash quanto a tempo, memória e escalabilidade e indique a estrutura para cada operação."),
                 p("<b>Resposta fundamentada:</b> para contar frequência e localizar palavra exata, a tabela hash é recomendada: O(1) esperado por atualização/consulta, memória O(V), com controle de fator de carga e colisões. A atualização pode exigir redimensionamento O(V) pontual; a inserção tem custo esperado amortizado O(1). A BST simples tem O(log V) quando bem distribuída, mas a inserção ordenada produz altura V e busca/inserção O(V); construir a árvore assim pode custar O(V²). As alturas e tempos medidos acima ilustram a degradação antes mesmo da escala de um milhão."),
                 p("Para autocompletar por prefixo com saída alfabética, a BST permite localizar a faixa e percorrer k resultados, O(h+k) em condições adequadas; a hash simples examina V chaves e ainda exige ordenação da saída. Como a entrada pode vir ordenada, a BST não balanceada é inadequada nessa escala. Uma AVL manteria h = O(log V), mas não foi implementada. A solução recomendada combina hash para contagem exata e um índice ordenado balanceado para prefixos, aceitando memória linear para ambos os índices. O custo em bytes não foi medido: a hash reserva baldes e nós encadeados (com redimensionamento temporário); a BST usa nós com chave, valor e dois filhos. Manter ambos aumenta a constante de memória e exige sincronizar inserções/remoções. Considerando chaves de comprimento variável, o custo também depende dos caracteres processados. Para um milhão de palavras, não se extrapolam tempos dos experimentos menores; a recomendação decorre da complexidade e do padrão de acesso."),
                 PageBreak()]

    historia += [p("9. Validação, limites e reprodutibilidade", "SecaoX"),
                 p("A auditoria integrada de 07/12/2026 (Python 3.12.13 sem pacotes externos) registrou 135 testes: 134 aprovados e 1 ignorado (NFC). A base 1ebdfbf foi também testada nesta revisão com Python 3.13.5 em Linux: mesmo resultado, 135 testes, 134 aprovados e 1 ignorado. `python -m unittest discover -s testes -v` executa testes para lista estática, lista simples, lista dupla, pilha, fila, BST, hash, Conjunto e grafo. Exercita estrutura vazia, capacidade cheia, elemento ausente, colisão, remoção de raiz da BST, percursos, BFS/DFS, undo/redo, macro falha, substituição em lote, persistência e restauração de versão. O benchmark verifica a ordem produzida antes de gravar cada medição."),
                 p("Para repetir os números: instalar `requirements-benchmark.txt`, executar `python -m benchmark.benchmark` e consultar os CSVs/PNGs em `benchmark/resultados/`. O README descreve a execução do console e o exemplo fictício (`python -m exemplos.preparar`). A execução completa pode ser longa por causa dos algoritmos O(n²) em 50 mil registros."),
                 p("Limites conhecidos: a ordenação do prefixo da BST segue a comparação lexicográfica de strings, sem colação linguística completa. O cadastro de documentos tem capacidade 100, o clipboard 5; o léxico inicial do corretor é pequeno e fictício; a coocorrência de todas as palavras numa linha longa pode gerar muitas arestas. O editor é por linha e não oferece colaboração simultânea. Dados dos exemplos são fictícios. Para os dois documentos vazios, Jaccard foi definido como 1. A equivalência entre acento decomposto e composto permanece pendente; o teste específico foi ignorado. A versão mínima Python 3.9 indicada no README não foi verificada na auditoria."),
                 p("<b>Revisão de origem:</b> 1ebdfbf702ed0f214fd90c73e2e247ba90b30081. Merges #2 (a8e6417), #3 (a4983d6), #4 (35deee1), #5 (4843728), #6 (9c5e185) e #7 (1ebdfbf). Evidências em CONTRIBUICOES.md e docs/etapa6_analise_benchmark.md, etapa7_demonstracao.md, etapa8_integracao.md e etapa9_auditoria.md. O PDF é atualizado nesta etapa; revisão cruzada e autoria pendente devem ser conferidas antes da entrega."),
                 PageBreak()]

    historia += [p("10. Contribuições efetivas e uso de IA", "SecaoX"),
                 p("A distribuição abaixo distingue tarefas verificadas de responsabilidades ainda planejadas. Os identificadores provêm de CONTRIBUICOES.md e da auditoria; commits de assistente ou merge não são autoria de programação pessoal."),
                 tabela(("Integrante / etapas", "Contribuição registrada", "Commits / evidência"), (
                     ("Caio Rocha · 1, 8, 9; 12 pendente", "Definição de escopo, coordenação e direção da auditoria e integração. Código e documentação das etapas 8–9 produzidos pelo Codex. Não há alteração técnica pessoal comprovada nesta base.", "e875805, 9ff317e, 6bcdb9e e 8e41af1: registros do assistente; não atribuir ao aluno. Defesa ainda não realizada."),
                     ("Guilherme Almeida · 2, 3, 7; 11 pendente", "Contratos TAD, testes lineares e de índices, integração do corretor; localizar/substituir e histórico de versões, testes e demonstração.", "373573c, 1d08aeb, 9c68923, 55a44ca, f55e3a5, 75419a9; a0b650a, ae52443, ce8ac57, 3a69454, af650b3."),
                     ("Letícia Costa · 5, 10", "Pré-condições do editor, 15 testes de fluxo e demonstração de rollback; 77 testes na revisão isolada. Etapa 10: atualização deste gerador e PDF, com validação a registrar em commit próprio.", "513d645, 914a4d8, af368b8. Commit da Etapa 10 ainda não registrado nesta base."),
                     ("Larissa Costa · 4, 6", "Testes de texto, grafo, análise, busca e exemplos; medições completas de ordenação e busca, prefixo e altura; gráficos, análise e teste de ordenação de documentos.", "faac8c5, 85338c4, 9b11c46, 75d9608, e73be4e, 4d3b030, 079c3ae; 63a2398."),
                 ), (3.5 * cm, 8.1 * cm, 5.3 * cm)),
                 Spacer(1, 0.2 * cm),
                 p("<b>Uso de IA:</b> Codex apoiou planejamento, implementação inicial de tads/, algoritmos/, dominio/, benchmark/, testes, README e gerador do relatório; produziu também ajustes e auditoria/integração das etapas 8–9. Claude Opus 5.5 foi declarado por Guilherme nas etapas 2–3; Claude foi declarado nas etapas 4 (Larissa, testes/regras textuais) e 7 (Guilherme, editor/persistência/testes/demonstração). ChatGPT apoiou Letícia na Etapa 5 (dominio/editor.py, testes/test_fluxo_edicao.py, explicação, documentação e Git) e na Etapa 10 (relatorio/gerar_relatorio.py, análise dos dados e revisão/geração do PDF). A aplicação e validação local da Etapa 10 devem ser registradas pela integrante. O uso ou não de IA na Etapa 6 ainda precisa de confirmação de Larissa, conforme CONTRIBUICOES.md."),
                 p("<b>Pendências para entrega:</b> registrar contribuição técnica própria de Caio; confirmar declaração de IA da Etapa 6, composição da equipe e aceitação da complementar de substituição; revisar o PDF e a versão integrada final na Etapa 11. Não confundir apoio de IA com autoria humana comprovada."),
                 p("<b>Conclusão:</b> o editor integra estruturas próprias, análise textual e experimentação de desempenho. A escolha de estruturas deve considerar operação, volume, ordem da entrada e memória; a defesa deve demonstrar o código real e suas limitações."),
                 p("<b>Referências:</b> UNI-CET, Trabalho Final — Estrutura de Dados (2026), seções 3–9; código, README, matriz de requisitos, CONTRIBUICOES.md, registros de etapas 4–9 e CSVs/PNGs da base identificada.", "PequenoX")]

    documento = SimpleDocTemplate(str(DESTINO), pagesize=A4, rightMargin=1.7 * cm,
                                  leftMargin=1.7 * cm, topMargin=1.6 * cm, bottomMargin=1.55 * cm,
                                  title="Relatório técnico — Editor de texto", author="Equipe do Editor")
    documento.build(historia, onFirstPage=rodape, onLaterPages=rodape)
    print(DESTINO)


if __name__ == "__main__":
    gerar()
