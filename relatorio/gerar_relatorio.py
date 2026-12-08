"""Gera o relatório técnico PDF apenas a partir do código e dos CSVs medidos."""

import csv
from datetime import datetime
from html import escape
from pathlib import Path
import math
import re
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, Flowable,
)


RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "benchmark" / "resultados"
DESTINO = RAIZ / "relatorio" / "relatorio_tecnico.pdf"


def ler_csv(nome):
    with (RESULTADOS / nome).open(encoding="utf-8", newline="") as arquivo:
        return tuple(csv.DictReader(arquivo))


# Diagramação da Etapa 10 (PDF de 07/12/2026): Carlito (métrica do Calibri),
# cabeçalho e rodapé corridos, capa alinhada à esquerda e paleta azul-petróleo.
COR_TEXTO = colors.HexColor("#22333A")
COR_SUAVE = colors.HexColor("#52666E")
COR_DESTAQUE = colors.HexColor("#195667")
COR_TITULO = colors.HexColor("#183B49")
COR_FILETE = colors.HexColor("#C7D7DB")
COR_ZEBRA = colors.HexColor("#E8F0F2")
MARGEM = 2.0 * cm

FONTES_CANDIDATAS = (
    # (regular, negrito): Carlito primeiro; Calibri tem as mesmas métricas.
    ("/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf", "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"),
    ("/usr/share/fonts/crosextra/Carlito-Regular.ttf", "/usr/share/fonts/crosextra/Carlito-Bold.ttf"),
    (str(Path.home() / "Library/Fonts/Carlito-Regular.ttf"), str(Path.home() / "Library/Fonts/Carlito-Bold.ttf")),
    ("/Library/Fonts/Carlito-Regular.ttf", "/Library/Fonts/Carlito-Bold.ttf"),
    ("C:/Windows/Fonts/Carlito-Regular.ttf", "C:/Windows/Fonts/Carlito-Bold.ttf"),
    ("C:/Windows/Fonts/calibri.ttf", "C:/Windows/Fonts/calibrib.ttf"),
    ("/Applications/Microsoft Word.app/Contents/Resources/DFonts/Calibri.ttf",
     "/Applications/Microsoft Word.app/Contents/Resources/DFonts/Calibrib.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
)


def registrar_fontes():
    """Pós: registra a família "Texto"; devolve o nome da fonte usada.

    Sem Carlito/Calibri a quebra de linhas muda; conferir 8–12 páginas.
    """
    escolhida = None
    for regular, negrito in FONTES_CANDIDATAS:
        if Path(regular).exists() and Path(negrito).exists():
            escolhida = (regular, negrito)
            break
    if escolhida is None:
        import reportlab
        fonte = Path(reportlab.__file__).parent / "fonts"
        escolhida = (str(fonte / "Vera.ttf"), str(fonte / "VeraBd.ttf"))
    pdfmetrics.registerFont(TTFont("Texto", escolhida[0]))
    pdfmetrics.registerFont(TTFont("TextoNegrito", escolhida[1]))
    pdfmetrics.registerFontFamily("Texto", normal="Texto", bold="TextoNegrito",
                                  italic="Texto", boldItalic="TextoNegrito")
    return Path(escolhida[0]).stem


def estilos():
    base = getSampleStyleSheet()

    def estilo(nome, fonte="Texto", tamanho=12, entrelinha=17.1, cor=COR_TEXTO, antes=0, depois=9):
        base.add(ParagraphStyle(name=nome, fontName=fonte, fontSize=tamanho, leading=entrelinha,
                                textColor=cor, spaceBefore=antes, spaceAfter=depois))

    estilo("RotuloCapaX", "TextoNegrito", 10.5, 13, COR_DESTAQUE, depois=17.2)
    estilo("TituloCapaX", "TextoNegrito", 26, 31, COR_TITULO, depois=10)
    estilo("SubtituloX", "Texto", 12, 15, COR_SUAVE, depois=6)
    estilo("BaseX", "Texto", 10.5, 13, COR_SUAVE, depois=27.8)
    estilo("SecaoX", "TextoNegrito", 19, 23, COR_DESTAQUE, depois=19)
    estilo("SubsecaoX", "TextoNegrito", 13, 16, COR_DESTAQUE, antes=0, depois=6.5)
    estilo("CorpoX")
    estilo("CorpoCompactoX", entrelinha=15.8, depois=5)
    estilo("CorpoMenorX", tamanho=10.5, entrelinha=13.8, depois=6)
    estilo("PequenoX", "Texto", 9, 12.85, COR_TEXTO, depois=8)
    estilo("CabecalhoX", "TextoNegrito", 10.5, 13.05, colors.white, depois=0)
    estilo("CelulaX", "Texto", 10.5, 13.05, depois=0)
    estilo("CabecalhoPequenoX", "TextoNegrito", 9.5, 11.8, colors.white, depois=0)
    estilo("CelulaPequenaX", "Texto", 9.5, 11.8, depois=0)
    return base


def p(texto, estilo="CorpoX"):
    # Na diagramação, nomes de código aparecem no texto corrido sem destaque.
    texto = re.sub(r"`([^`]+)`", r"\1", texto)
    return Paragraph(texto, ESTILOS[estilo])


def tabela(cabecalho, linhas, larguras=None, tamanho=10.5, respiro=6, alinhar=0):
    """Tabela com cabeçalho azul e linhas zebradas.

    ``alinhar``: 0 (esquerda) ou 2 (direita) para todas as colunas, ou uma
    tupla com um valor por coluna (texto à esquerda, números à direita).
    """
    entrelinha = round(tamanho * 1.243, 2)
    colunas = len(cabecalho)
    alinhamentos = alinhar if isinstance(alinhar, tuple) else (alinhar,) * colunas

    def estilos_coluna(base):
        return tuple(ParagraphStyle(f"{base}{i}", parent=ESTILOS[base], fontSize=tamanho,
                                    leading=entrelinha, alignment=alinhamentos[i]) for i in range(colunas))

    cab, cel = estilos_coluna("CabecalhoX"), estilos_coluna("CelulaX")
    dados = tuple(Paragraph(escape(str(c)), cab[i]) for i, c in enumerate(cabecalho)),
    dados += tuple(tuple(Paragraph(re.sub(r"`([^`]+)`", r"\1", str(c)), cel[i]) for i, c in enumerate(linha))
                   for linha in linhas)
    objeto = Table(dados, colWidths=larguras, repeatRows=1, hAlign="LEFT")
    objeto.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COR_DESTAQUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), (colors.white, COR_ZEBRA)),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
        ("TOPPADDING", (0, 0), (-1, -1), respiro),
        ("BOTTOMPADDING", (0, 0), (-1, -1), respiro),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, COR_FILETE),
    ]))
    return objeto


def moldura(canvas, documento):
    """Cabeçalho e rodapé corridos de todas as páginas."""
    largura, altura = A4
    canvas.saveState()
    canvas.setFillColor(COR_SUAVE)
    canvas.setFont("TextoNegrito", 8.5)
    canvas.drawString(MARGEM, altura - 30.8, "UNI-CET  /  ESTRUTURA DE DADOS")
    canvas.setStrokeColor(COR_FILETE)
    canvas.setLineWidth(0.6)
    canvas.line(MARGEM, altura - 37, largura - MARGEM, altura - 37)
    canvas.setFont("Texto", 8.5)
    canvas.drawString(MARGEM, 28.2, "Grupo 2  ·  Editor de texto")
    canvas.setFont("Texto", 12)
    canvas.setFillColor(COR_TEXTO)
    numero_pagina = str(documento.page)
    canvas.drawRightString(largura - MARGEM, 28.2, numero_pagina)
    deslocamento = pdfmetrics.stringWidth(numero_pagina, "Texto", 12) + 3
    canvas.setFont("Texto", 8.5)
    canvas.setFillColor(COR_SUAVE)
    canvas.drawRightString(largura - MARGEM - deslocamento, 28.2, "Página")
    canvas.restoreState()


class Filete(Flowable):
    """Linha horizontal sob o título da capa."""

    def __init__(self, espessura=0.8, antes=0, depois=8):
        super().__init__()
        self.espessura, self.antes, self.depois = espessura, antes, depois

    def wrap(self, largura_disponivel, altura_disponivel):
        self.largura = largura_disponivel
        return largura_disponivel, self.antes + self.depois

    def draw(self):
        self.canv.setStrokeColor(COR_SUAVE)
        self.canv.setLineWidth(self.espessura)
        self.canv.line(0, self.depois, self.largura, self.depois)


def numero(t, casas=2):
    return f"{float(t):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def linha_medida(dados, tamanho, cenario, algoritmo):
    for linha in dados:
        if int(linha["tamanho"]) == tamanho and linha["cenario"] == cenario and linha["algoritmo"] == algoritmo:
            return float(linha["tempo_ms"])
    raise ValueError(f"Medição ausente: {tamanho}/{cenario}/{algoritmo}")


def gerar(destino=DESTINO):
    global ESTILOS
    fonte = registrar_fontes()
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
    historia += [Spacer(1, 36.4), p("TRABALHO FINAL — ESTRUTURA DE DADOS", "RotuloCapaX"),
                 p("Editor de texto com desfazer e refazer", "TituloCapaX"), Filete(),
                 p(f"Relatório técnico · {data_relatorio}", "SubtituloX"), p("Código validado: b440ed6 · Grupo 2 · UNI-CET", "BaseX"),
                 p("Apresentação do projeto", "SubsecaoX"),
                 p("<b>Equipe:</b> Caio Rocha, Guilherme Almeida, Letícia Costa e Larissa Costa."),
                 p("<b>Aplicação:</b> editor em console para criar e modificar documentos fictícios, navegar entre linhas, desfazer/refazer, executar macros, analisar vocabulário e comparar textos."),
                 p("<b>Complementares escolhidas:</b> localizar/substituir com contagem de ocorrências e histórico de versões salvas. O coordenador informou autorização do professor para a equipe de quatro integrantes, embora a tabela do enunciado liste cinco no tema. Para grupos de quatro, a seção 2 exige uma complementar, cumprida pelo histórico de versões; a segunda foi entregue como ampliação funcional."),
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
    historia += [tabela(("Item", "Módulo", "Função ou evidência"), mapa, (31.1, 198.4, 252.2), respiro=5.75),
                 Spacer(1, 12.6),
                 p("A classificação de 2.1 e 2.2 foi separada apesar de o enunciado apresentá-las numa mesma linha. A BST e o grafo são ambos obrigatórios no item 2.5.", "PequenoX"),
                 PageBreak()]

    historia += [p("2. Interfaces e contratos de três TADs", "SecaoX"),
                 p("ListaDupla", "SubsecaoX"),
                 p("<b>Estado:</b> início, fim, cursor, índice do cursor e tamanho. Invariante: os ponteiros anterior/próximo são recíprocos; em lista vazia, os três nós são nulos e índice = -1. `inserir(i,texto)` exige 0 ≤ i ≤ tamanho e posiciona o cursor no novo nó. `remover(i)` exige uma linha existente e liga os vizinhos sem perder a cadeia. `subir/descer` exigem vizinho e deslocam o cursor exatamente um nó. `consultar(i)` não modifica a lista."),
                 p("Pilha", "SubsecaoX"),
                 p("<b>Estado:</b> topo e tamanho. `empilhar(x)` aceita qualquer registro de ação e torna x o topo; `desempilhar()` exige pilha não vazia, devolve o topo anterior e reduz o tamanho. A estrutura LIFO permite reverter a última edição; uma nova edição limpa a pilha de refazer. O lote de uma macro guarda suas ações e é revertido em ordem inversa."),
                 p("TabelaHash", "SubsecaoX"),
                 p("<b>Estado:</b> vetor de baldes, tamanho e contagem de colisões. `dispersao(chave)` exige string e devolve um índice válido pelo polinômio 31. `definir` insere ou atualiza; uma colisão cria entrada encadeada no mesmo balde. `remover` exige chave existente e preserva as ligações. A tabela redimensiona ao ultrapassar fator de carga 0,75, mantendo todas as entradas."),
                 p("Outros contratos e casos de borda", "SubsecaoX"),
                 p("<b>Exemplo verificável:</b> em `test_insercao_invalida_preserva_estado` (test_fluxo_edicao.py), após inserir Casa azul, inserir o inteiro 123 deve lançar PrecondicaoErro antes de modificar as linhas. O teste confere conteúdo, cursor 0, duas palavras, uma ação de undo, redo vazio e revisão intacta. Na hash, `test_colisao_real_e_ambas_acessiveis` verifica Aa/BB no mesmo balde e recuperação de ambas. Na pilha, `test_pilha_vazia_e_um_elemento` verifica rejeição de remoção vazia. A busca de chave ausente na BST retorna o padrão; a remoção ausente é rejeitada."),
                 PageBreak()]

    historia += [p("3. Modelo do editor e funcionalidades", "SecaoX"),
                 p("Cadastro, linhas e cursor", "SubsecaoX"),
                 p("`Catalogo` guarda registros `Documento` num vetor de capacidade fixa (100) e oferece inclusão, listagem, alteração e exclusão. Cada documento guarda linhas numa lista duplamente encadeada. Inserir ocorre depois do cursor; remover seleciona a próxima linha ou, no fim, a anterior. O contador de palavras é recalculado após edições e pode ser conferido pelo bag-of-words."),
                 p("Undo/redo, macros e recortes", "SubsecaoX"),
                 p("`Editor` registra deltas (`Acao`) para inserção, alteração e remoção; cada delta contém quantidade constante de campos e referências, sem copiar todo o documento; os textos retidos pelo histórico podem variar em comprimento. Duas pilhas implementam undo/redo. Uma macro é uma fila de comandos em ordem FIFO; suas alterações viram um `Lote` desfeito de uma vez. Se um comando viola uma pré-condição, as alterações anteriores são revertidas em LIFO, o cursor é restaurado e a fila pendente é descartada. Nova edição válida limpa redo; navegar e copiar não entram no histórico. Recortar registra remoção e colar, inserção; undo atua no documento, não no clipboard. O clipboard é lista estática de cinco recortes recentes, descartando o mais antigo ao lotar."),
                 p("Complementares", "SubsecaoX"),
                 p("Localizar percorre a lista simples de palavras de cada linha. Substituir usa a palavra inteira, informa o número de ocorrências e agrupa as mudanças em um único undo. Editor.localizar/substituir_todas compartilham a tokenização; Persistencia.salvar_versao grava snapshots .txt e metadados .json (número, data, linhas e palavras)."),
                 p("listar_versoes, ler_versao e restaurar_versao permitem consultar e restaurar um lote, com undo/redo. A persistência usa catálogo JSON e texto em disco; pilhas são da sessão."),
                 p("Nos documentos fictícios criados por `exemplos/preparar.py`, o primeiro contém 23 palavras, o segundo 14; a união tem 21 termos e a interseção 10. A similaridade de Jaccard calculada pelo TAD Conjunto é 10/21 = 0,4762."),
                 p("Normalização, matriz e relações", "SubsecaoX"),
                 p("A tokenização usa letras Unicode, hífen interno, `casefold` e NFC; preserva acentos, inclusive na forma decomposta, e ignora números e pontuação. A matriz linha × 26 conta letras, dobrando acentos apenas nessa estatística. O grafo não dirigido liga palavras distintas presentes na mesma linha; BFS/DFS navegam os componentes. O corretor consulta o léxico inicial fictício e palavras do documento; sugere termos por distância de edição até 2. ranking ordena termos por frequência ou chave alfabética via Merge Sort. Os índices BST e hash são mantidos em cache por revisão do documento e reconstruídos após alteração de conteúdo."),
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
                 ), (147.3, 215.4, 119.0), respiro=5.2),
                 Spacer(1, 0.25 * cm),
                 p("No aplicativo, o menu 24 aplica os cinco algoritmos ao vetor de registros `Documento` por título ou número de palavras. O benchmark usa `perf_counter_ns`, semente 2026 e registros sintéticos com chave única. Cada ordenação recebe uma cópia do mesmo vetor de seu tamanho/cenário; a validação da ordem ocorre fora do tempo medido. São 45 medições: 5 algoritmos × 3 tamanhos × 3 cenários. Cada busca usa 100 chaves presentes e 100 ausentes; a construção dos índices não entra no tempo da consulta."),
                 p("<b>Ambiente das medições (Etapa 6):</b> Windows 11, Python 3.13.14, Intel Core i5-10210U, 4 núcleos e 8 processadores lógicos, conforme docs/etapa6_analise_benchmark.md. Uma execução por combinação; não há desvio-padrão ou intervalo de confiança. Hardware, carga e comprimento das chaves podem influir nos resultados. Nesta revisão, os CSVs existentes foram conferidos, não repetidos integralmente."),
                 p("n = registros/linhas, V = termos ou vértices, E = arestas, h = altura. Custos de hash pressupõem chaves de tamanho limitado e dispersão adequada. Undo/redo não são O(1) como um todo: além das pilhas, há acesso por índice (até O(n)) e nova tokenização do texto. A fila da macro e a pilha de rollback processam k registros em O(k), além das operações sobre as linhas. A pilha explícita do Quick processa primeiro a partição menor, limitando as pendências a O(log n).", "PequenoX"),
                 PageBreak()]

    nomes = (("bubblesort", "Bubble"), ("selectionsort", "Selection"), ("insertionsort", "Insertion"),
             ("quicksort", "Quick"), ("mergesort", "Merge"))
    historia += [p("5. Resultados das cinco ordenações", "SecaoX"),
                 p("Tabela: tempo em segundos, arredondado a três casas; o CSV conserva milissegundos. Os três cenários e os três tamanhos foram executados integralmente.", "CorpoCompactoX"),
                 tabela(("n", "Cenário", "Bubble", "Selection", "Insertion", "Quick", "Merge"),
                        tuple((str(n), c, *(numero(linha_medida(ordenacao, n, c, a) / 1000, 3) for a, _ in nomes))
                              for n in (1000, 10000, 50000) for c in ("aleatoria", "ordenada", "inversa")),
                        (56.6, 75.0, 69.8, 70.0, 70.0, 70.0, 70.0), tamanho=10, respiro=3.23, alinhar=(2, 0, 2, 2, 2, 2, 2)),
                 Spacer(1, 18.5),
                 Image(str(RESULTADOS / "ordenacao.png"), width=481.9, height=144.55),
                 p("<b>Figura 1.</b> Tempos em milissegundos, eixo vertical logarítmico. Fonte: ordenacao.png e ordenacao.csv (Etapa 6). A tabela acima converte os mesmos valores para segundos.", "PequenoX"),
                 p(f"<b>Aleatória:</b> em 50.000 registros, Bubble levou {numero(linha_medida(ordenacao,50000,'aleatoria','bubblesort')/1000,3)} s, contra {numero(linha_medida(ordenacao,50000,'aleatoria','quicksort')/1000,3)} s do Quick e {numero(linha_medida(ordenacao,50000,'aleatoria','mergesort')/1000,3)} s do Merge. O contraste é compatível com O(n²) versus O(n log n) médio/garantido, não uma prova assintótica isolada.", "CorpoCompactoX"),
                 p(f"<b>Ordenada:</b> Bubble encerra sem trocas e Insertion não desloca elementos (O(n)); para 50.000, {numero(linha_medida(ordenacao,50000,'ordenada','bubblesort'),4)} e {numero(linha_medida(ordenacao,50000,'ordenada','insertionsort'),4)} ms, frente a {numero(linha_medida(ordenacao,50000,'ordenada','selectionsort')/1000,3)} s do Selection, que continua comparando todos os pares restantes.", "CorpoCompactoX"),
                 p("<b>Inversa:</b> Bubble e Insertion realizam muitas trocas/deslocamentos; Selection mantém O(n²). Quick usa pivô central e partição em três vias: a entrada inversa ou ordenada não implica automaticamente pior caso. Merge mantém O(n log n) e vetor auxiliar O(n); Quick tem pior caso O(n²). Os tempos de 1.000 e 10.000 também constam da tabela; pequenas inversões de desempenho não invalidam a teoria.", "CorpoCompactoX"),
                 PageBreak()]

    historia += [p("6. Busca exata: quatro métodos", "SecaoX"),
                 p("Cada linha abaixo é o tempo total de 200 consultas em milissegundos, com 100 acertos e 100 ausências."),
                 tabela(("Registros", "Sequencial", "Binária", "BST", "Hash"),
                        tuple((str(n), *(numero(next(float(r["tempo_ms"]) for r in busca
                                                  if int(r["tamanho"]) == n and r["metodo"] == metodo))
                                        for metodo in ("sequencial", "binaria", "bst", "hash")))
                              for n in (1000, 10000, 50000)),
                        (96.3, 96.3, 96.3, 96.3, 96.3), respiro=4.97, alinhar=2),
                 Spacer(1, 18.3),
                 Image(str(RESULTADOS / "busca.png"), width=481.9, height=271.1),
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
                        (113.3, 113.3, 113.3, 141.7), tamanho=11, respiro=7.2, alinhar=2),
                 Spacer(1, 0.2 * cm),
                 p("<b>Desbalanceamento:</b> altura em nós e tempo médio de 500 buscas pela última chave. A inserção ordenada cria uma cadeia, enquanto a ordem aleatória tende a árvore bem mais baixa."),
                 tabela(("V", "Inserção", "Altura", "ns/busca"),
                        tuple((r["tamanho"], r["cenario"], r["altura"], numero(r["ns_por_busca"])) for r in bst),
                        (113.3, 113.3, 113.3, 141.7), tamanho=11, respiro=6.77, alinhar=(2, 0, 2, 2)),
                 Spacer(1, 8.25),
                 p("Em 1.000 termos, hash (5,9197 ms) superou BST (12,8391 ms). Em 10.000 e 50.000, a BST foi mais rápida: 22,8811 ms contra 397,6262 ms no maior tamanho, com 20.000 correspondências acumuladas em ambos. A árvore poda ramos fora do intervalo, enquanto a hash varre os baldes e chaves. A quantidade de resultados e a forma da árvore afetam o custo."),
                 p("A inserção ordenada gera uma cadeia: para 5.000 termos, altura 5.000 contra 30 na aleatória, com 505.983,8 ns/busca contra 918,2 ns/busca. São médias de 500 buscas pela última chave, não médias de todas as chaves nem medições para um milhão. A BST não se balanceia automaticamente."),
                 PageBreak(),
                 p("8. Estudo de caso ENADE", "SecaoX"),
                 p("<b>Situação-problema (estilo ENADE):</b> um editor colaborativo passa a manter um milhão de palavras distintas. Ele precisa atualizar contagens, buscar termos exatos e oferecer sugestões por prefixo em ordem lexicográfica das chaves normalizadas. Parte do vocabulário chega já em ordem alfabética. Compare BST simples e tabela hash quanto a tempo, memória e escalabilidade e indique a estrutura para cada operação."),
                 p("<b>Resposta fundamentada:</b> para contar frequência e localizar palavra exata, a tabela hash é recomendada: O(1) esperado por atualização/consulta, memória O(V), com controle de fator de carga e colisões. A atualização pode exigir redimensionamento O(V) pontual; a inserção tem custo esperado amortizado O(1). A BST simples tem O(log V) quando bem distribuída, mas a inserção ordenada produz altura V e busca/inserção O(V); construir a árvore assim pode custar O(V²). As alturas e tempos medidos acima ilustram a degradação antes mesmo da escala de um milhão."),
                 p("Consulta por prefixo e escalabilidade", "SubsecaoX"),
                 p("Para autocompletar por prefixo com saída alfabética, a BST permite localizar a faixa e percorrer k resultados, O(h+k) em condições adequadas; a hash simples examina V chaves e ainda exige ordenação da saída. Como a entrada pode vir ordenada, a BST não balanceada é inadequada nessa escala. Uma AVL manteria h = O(log V), mas não foi implementada. A solução recomendada combina hash para contagem exata e um índice ordenado balanceado para prefixos, aceitando memória linear para ambos os índices. O custo em bytes não foi medido: a hash reserva baldes e nós encadeados (com redimensionamento temporário); a BST usa nós com chave, valor e dois filhos. Manter ambos aumenta a constante de memória e exige sincronizar inserções/remoções."),
                 p("Considerando chaves de comprimento variável, o custo também depende dos caracteres processados. Para um milhão de palavras, não se extrapolam tempos dos experimentos menores; a recomendação decorre da complexidade e do padrão de acesso."),
                 PageBreak()]

    historia += [p("9. Validação, limites e reprodutibilidade", "SecaoX"),
                 p("Testes integrados", "SubsecaoX"),
                 p("A auditoria integrada de 07/12/2026 (Python 3.12.13 sem pacotes externos) registrou 135 testes: 134 aprovados e 1 ignorado (NFC). A base 1ebdfbf foi também testada nesta revisão com Python 3.13.5 em Linux: mesmo resultado, 135 testes, 134 aprovados e 1 ignorado. Na revisão cruzada da Etapa 11 (base 3ca4e65, Python 3.13 em Linux), com 3 testes novos do benchmark, foram 138 testes: 137 aprovados e 1 ignorado. Após corrigir a normalização Unicode em 08/12/2026 (Python 3.12 em Windows), 142 testes passaram sem ignorados. `python -m unittest discover -s testes -v` executa testes para lista estática, lista simples, lista dupla, pilha, fila, BST, hash, Conjunto e grafo. Exercita estrutura vazia, capacidade cheia, elemento ausente, colisão, remoção de raiz da BST, percursos, BFS/DFS, undo/redo, macro falha, substituição em lote, persistência e restauração de versão. O benchmark verifica a ordem produzida antes de gravar cada medição."),
                 p("Reprodução das medições", "SubsecaoX"),
                 p("<b>Para repetir os números:</b> instalar `requirements-benchmark.txt`, executar `python -m benchmark.benchmark` e consultar os CSVs/PNGs em `benchmark/resultados/`; o modo `--rapido` grava em `benchmark/resultados_rapido/` e não altera esses arquivos. O README descreve a execução do console e o exemplo fictício (`python -m exemplos.preparar`). A execução completa pode ser longa por causa dos algoritmos O(n²) em 50 mil registros."),
                 p("Limitações e rastreabilidade", "SubsecaoX"),
                 p("<b>Limites conhecidos:</b> a ordenação do prefixo da BST segue a comparação lexicográfica de strings, sem colação linguística completa. O cadastro de documentos tem capacidade 100, o clipboard 5; o léxico inicial do corretor é pequeno e fictício; a coocorrência de todas as palavras numa linha longa pode gerar muitas arestas. O editor é por linha e não oferece colaboração simultânea. Dados dos exemplos são fictícios. Para os dois documentos vazios, Jaccard foi definido como 1. A versão mínima Python 3.9 indicada no README não foi verificada na auditoria."),
                 p("<b>Revisão de origem:</b> 1ebdfbf702ed0f214fd90c73e2e247ba90b30081. Merges #2 (a8e6417), #3 (a4983d6), #4 (35deee1), #5 (4843728), #6 (9c5e185) e #7 (1ebdfbf); Etapa 10 em 40c969e (PR #8); Etapa 11 em 3ca4e65 (benchmark), ba29615 (gerador), dc09c63 (relatório) e 3c41b59 (revisão). Depois, PR #11 (0f9d993) corrigiu NFC, PR #12 (948af6d) preparou a defesa e PR #13 (b440ed6) publicou a main. Evidências em CONTRIBUICOES.md e docs/etapa6_analise_benchmark.md, etapa7_demonstracao.md, etapa8_integracao.md, etapa9_auditoria.md e etapa11_revisao_cruzada.md."),
                 PageBreak()]

    historia += [p("10. Contribuições efetivas e uso de IA", "SecaoX"),
                 p("A distribuição abaixo distingue tarefas verificadas de responsabilidades ainda planejadas. Os identificadores provêm de CONTRIBUICOES.md e da auditoria; commits de assistente ou merge não são autoria de programação pessoal.", "CorpoCompactoX"),
                 tabela(("Integrante / etapas", "Contribuição registrada", "Commits / evidência"), (
                     ("Caio Rocha · 1, 8, 9; 12 pendente", "Definição de escopo, coordenação e direção da auditoria e integração. Código e documentação das etapas 8–9 produzidos pelo Codex. Não há alteração técnica pessoal comprovada nesta base.", "e875805, 9ff317e, 6bcdb9e e 8e41af1: registros do assistente; não atribuir ao aluno. Defesa ainda não realizada."),
                     ("Guilherme Almeida · 2, 3, 7, 11", "Contratos TAD, testes lineares e de índices, integração do corretor; localizar/substituir e histórico de versões, testes e demonstração. Etapa 11: revisão cruzada, sincronização do gerador e correção do modo rápido do benchmark.", "373573c, 1d08aeb, 9c68923, 55a44ca, f55e3a5, 75419a9; a0b650a, ae52443, ce8ac57, 3a69454, af650b3; 3ca4e65, ba29615, dc09c63 e 3c41b59."),
                     ("Letícia Costa · 5, 10", "Pré-condições do editor, 15 testes de fluxo e demonstração de rollback; 77 testes na revisão isolada. Etapa 10: atualização da análise técnica, diagramação do PDF e versão editável em Word.", "513d645, 914a4d8, af368b8; Etapa 10: 40c969e."),
                     ("Larissa Costa · 4, 6", "Testes de texto, grafo, análise, busca e exemplos; medições completas de ordenação e busca, prefixo e altura; gráficos, análise e teste de ordenação de documentos.", "faac8c5, 85338c4, 9b11c46, 75d9608, e73be4e, 4d3b030, 079c3ae; 63a2398."),
                 ), (95.0, 205.3, 181.4), tamanho=9.5, respiro=3.5),
                 Spacer(1, 12.7),
                 p("<b>Uso de IA:</b> Codex apoiou planejamento, implementação inicial de tads/, algoritmos/, dominio/, benchmark/, testes, README e gerador do relatório; produziu também ajustes e auditoria/integração das etapas 8–9. Claude Opus 5.5 foi declarado por Guilherme nas etapas 2–3; Claude foi declarado nas etapas 4 (Larissa, testes/regras textuais) e 7 (Guilherme, editor/persistência/testes/demonstração). ChatGPT apoiou Letícia na Etapa 5 (dominio/editor.py, testes/test_fluxo_edicao.py, explicação) e na Etapa 10 (relatorio/gerar_relatorio.py, análise dos dados e revisão/aperfeiçoamento do PDF), registrada no commit 40c969e. Claude apoiou Guilherme na Etapa 11 (revisão cruzada, sincronização do gerador, benchmark e registro). Na Etapa 6, Larissa utilizou Codex apenas para revisão ou orientação, conforme confirmação do coordenador; medições e gráficos permanecem registrados nos commits da integrante. Após a Etapa 11, Codex corrigiu NFC na análise textual e atualizou testes e relatório; também preparou o material provisório da Etapa 12. Esse trabalho não é contribuição técnica pessoal de Caio.", "CorpoMenorX"),
                 p("<b>Pendências para defesa:</b> registrar contribuição técnica própria de Caio e realizar um simulado cronometrado. O coordenador informou autorização do professor para três participantes e 20 minutos de apresentação preparada antes das perguntas, cuja duração não foi definida. As falas serão atribuídas depois; por enquanto, são identificadas por amarelo, laranja e azul. O projeto estava na main em dd1b25d antes deste ajuste documental. O prazo final do enunciado é 09/12/2026 às 23:59, com defesa no mesmo dia.", "CorpoMenorX"),
                 p("<b>Conclusão:</b> o editor integra estruturas próprias, análise textual e experimentação de desempenho. A escolha de estruturas deve considerar operação, volume, ordem da entrada e memória; a defesa deve demonstrar o código real e suas limitações.", "CorpoMenorX"),
                 p("<b>Referências:</b> UNI-CET, Trabalho Final — Estrutura de Dados (2026), seções 3–9; código, README, matriz de requisitos, CONTRIBUICOES.md, registros de etapas 4–9 e CSVs/PNGs da base identificada.", "PequenoX")]

    documento = SimpleDocTemplate(str(destino), pagesize=A4, rightMargin=51.3,
                                  leftMargin=50.8, topMargin=49.8, bottomMargin=2.0 * cm,
                                  title="Editor de texto com desfazer e refazer — Relatório técnico",
                                  author="Grupo 2", subject="Trabalho final de Estrutura de Dados — Grupo 2")
    documento.build(historia, onFirstPage=moldura, onLaterPages=moldura)
    print(f"{destino} (fonte: {fonte})")
    return destino


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Gera o relatório técnico a partir dos CSVs medidos.")
    parser.add_argument("--saida", type=Path, default=DESTINO,
                        help="arquivo PDF de saída (padrão: relatorio/relatorio_tecnico.pdf)")
    gerar(parser.parse_args().saida)
