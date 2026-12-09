"""Gera os três cadernos coloridos da exposição oral a partir do código real.

Execute na raiz do repositório: python -m defesa.gerar_pdfs
As falas vêm de docs/etapa12_apresentacao_400s.md; os recortes numerados
vêm dos arquivos desta revisão. Os cadernos identificam apenas as cores e
não declaram ensaio realizado.
"""

from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

from reportlab import __file__ as reportlab_file
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable, KeepTogether, PageBreak, Paragraph, Preformatted,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)

from defesa.comandos import COMANDOS, PREPARO


RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "output" / "pdf"
ROTEIRO = RAIZ / "docs" / "etapa12_apresentacao_400s.md"
LARGURA, ALTURA = A4
FONTES = Path("C:/Windows/Fonts")
VERA = Path(reportlab_file).parent / "fonts"


def primeira_existente(*caminhos):
    for caminho in caminhos:
        if caminho.exists():
            return str(caminho)
    raise FileNotFoundError(f"Nenhuma fonte encontrada: {caminhos}")


pdfmetrics.registerFont(TTFont("Calibri", primeira_existente(
    FONTES / "calibri.ttf", Path("/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf"), VERA / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("Calibri-Bold", primeira_existente(
    FONTES / "calibrib.ttf", Path("/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"), VERA / "VeraBd.ttf")))
pdfmetrics.registerFont(TTFont("Consolas", primeira_existente(
    FONTES / "consola.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"), VERA / "Vera.ttf")))


def card(arquivo, faixas, motivo, mecanismo, resultado):
    return dict(arquivo=arquivo, faixas=faixas, motivo=motivo,
                mecanismo=mecanismo, resultado=resultado)


CONFIG = [
    dict(
        cor="AMARELO", codigo="#E9BE37", fundo="#FFF8E2", escuro="#423205",
        periodo="0:00-6:40", titulo="Do documento à linha editável",
        papel="INÍCIO", arquivo_saida="defesa_amarela.pdf",
        entrega="Documento 1 aberto; cursor demonstrado; linha de ensaio inserida e desfeita.",
        arquivos=[
            ("main.py", "3-7"),
            ("dominio/catalogo.py", "13-27; 44-55"),
            ("tads/lista_dupla.py", "14-25; 55-79; 113-127"),
            ("dominio/editor.py", "55-78"),
        ],
        cards=[
            card("main.py", [(3, 7)],
                 "Separar a entrada do programa das regras de edição.",
                 "A execução chama o console; os TADs não ficam no ponto de entrada.",
                 "O público chega ao menu e pode acompanhar um documento real."),
            card("dominio/catalogo.py", [(13, 27)],
                 "Manter os estados de cada documento separados.",
                 "O registro agrupa metadados, lista dupla, duas pilhas, fila e índice de versão.",
                 "Uma troca de documento não mistura suas linhas e seus históricos."),
            card("dominio/catalogo.py", [(44, 55)],
                 "Impedir que um documento inválido entre no cadastro.",
                 "Valida título, autor e capacidade antes de inserir e avançar o ID.",
                 "O novo documento nasce com identificador único e estado válido."),
            card("tads/lista_dupla.py", [(17, 25), (55, 79)],
                 "Editar linhas e manter ligações recíprocas.",
                 "A inserção trata vazio, começo, fim e meio; no meio, religa os dois vizinhos.",
                 "O cursor aponta para a linha inserida sem perder o restante da cadeia."),
            card("tads/lista_dupla.py", [(113, 127)],
                 "Percorrer linhas nos dois sentidos sem buscar novamente pelo índice.",
                 "Subir/descer seguem anterior/próximo e ajustam o índice do cursor.",
                 "Cada passo adjacente custa O(1); extremos rejeitam a operação."),
            card("dominio/editor.py", [(55, 78)],
                 "Fazer uma edição reversível e evitar redo obsoleto.",
                 "_inserir produz uma Acao; _registrar empilha em undo, limpa redo e atualiza contagem.",
                 "Um desfazer retira a linha de ensaio e restaura o exemplo."),
        ],
    ),
    dict(
        cor="LARANJA", codigo="#E98237", fundo="#FFF0E6", escuro="#49210B",
        periodo="6:40-13:20", titulo="Da macro à recuperação persistente",
        papel="MEIO", arquivo_saida="defesa_laranja.pdf",
        entrega="Macro e substituição revertidas; versão 1 lida; documento original preservado.",
        arquivos=[
            ("tads/fila.py", "42-60"),
            ("dominio/editor.py", "192-220; 222-269"),
            ("tads/pilha.py", "35-46"),
            ("dominio/persistencia.py", "98-125; 139-158"),
        ],
        cards=[
            card("tads/fila.py", [(42, 60)],
                 "Executar os comandos da macro na ordem cadastrada.",
                 "Enfileirar põe no fim; desenfileirar remove do início.",
                 "Inserir e depois alterar produz a linha revisada (FIFO)."),
            card("dominio/editor.py", [(222, 254)],
                 "Tratar a macro como uma unidade e evitar edição parcial.",
                 "A fila executa cada comando; falha reverte ações e cursor; sucesso registra Lote.",
                 "Um desfazer remove a macro inteira; erro não deixa metade aplicada."),
            card("tads/pilha.py", [(35, 46)],
                 "Recuperar alterações na ordem inversa à execução.",
                 "Empilhar/desempilhar operam no topo encadeado.",
                 "A última ação é a primeira a ser desfeita (LIFO)."),
            card("dominio/editor.py", [(256, 269)],
                 "Permitir percorrer o histórico da sessão nos dois sentidos.",
                 "Desfazer move a ação de undo para redo; refazer faz o inverso.",
                 "Macro e substituição podem voltar e ser reaplicadas."),
            card("dominio/editor.py", [(192, 220)],
                 "Localizar e substituir palavra inteira com contagem verificável.",
                 "Percorre linhas; registra cada alteração; empilha um só lote.",
                 "Duas ocorrências de casa viram lar; um undo restaura ambas."),
            card("dominio/persistencia.py", [(98, 125), (139, 158)],
                 "Recuperar texto após encerrar e reabrir o programa.",
                 "Salva .txt e .json numerados; lê a versão; restaura como lote.",
                 "A versão 1 pode ser consultada sem modificar o texto ativo."),
        ],
    ),
    dict(
        cor="AZUL", codigo="#2F80D9", fundo="#EAF3FF", escuro="#102F50",
        periodo="13:20-20:00", titulo="Da palavra à decisão técnica",
        papel="FIM", arquivo_saida="defesa_azul.pdf",
        entrega="Jaccard 10/21, grafo, dicionário e medições apresentados; recomendação concluída.",
        arquivos=[
            ("dominio/texto.py", "15-17; 20-50"),
            ("dominio/analise.py", "29-51; 54-82; 85-116"),
            ("benchmark/resultados/ordenacao.csv", "32-36"),
            ("benchmark/resultados/bst_desbalanceamento.csv", "6-7"),
            ("relatorio/relatorio_tecnico.pdf", "páginas 8-9"),
        ],
        cards=[
            card("dominio/texto.py", [(15, 17), (20, 50)],
                 "Usar a mesma regra de palavra em todas as funcionalidades.",
                 "Aceita letras Unicode e hífen interno; aplica casefold e NFC sem tirar acentos.",
                 "Busca, frequência, corretor e Jaccard ficam comparáveis."),
            card("dominio/analise.py", [(29, 51)],
                 "Medir frequência e similaridade com estruturas distintas.",
                 "Hash conta termos; Conjunto forma vocabulários; Jaccard divide interseção por união.",
                 "Os exemplos produzem 10/21 = 0,4762."),
            card("dominio/analise.py", [(54, 82)],
                 "Ordenar palavras e visualizar relações entre elas.",
                 "Ranking ordena frequência/alfabeto; grafo conecta palavras distintas da mesma linha.",
                 "BFS e DFS partem de árvore e percorrem a componente."),
            card("dominio/analise.py", [(85, 116)],
                 "Comparar dois índices para autocompletar.",
                 "BST entrega prefixos em ordem; hash varre chaves; revisão invalida o cache.",
                 "A sugestão é coerente com o texto editado, sem troca automática."),
            card("benchmark/resultados/ordenacao.csv", [(1, 1), (32, 36)],
                 "Confrontar algoritmos com a mesma carga medida.",
                 "Cinco ordenações sobre 50.000 registros aleatórios.",
                 "Quick: 619,9659 ms; Insertion: 486.084,6726 ms neste ensaio."),
            card("benchmark/resultados/bst_desbalanceamento.csv", [(1, 1), (6, 7)],
                 "Mostrar o risco da BST simples com inserção ordenada.",
                 "Com 5.000 chaves, compara altura e busca após ordens distintas de entrada.",
                 "Altura 5.000 ordenada versus 30 aleatória nesta medição."),
            card("relatorio/relatorio_tecnico.pdf", [],
                 "Fechar o estudo de caso com evidência e limite técnico.",
                 "Abrir páginas 8-9; apontar a interpretação dos CSVs e a resposta ENADE.",
                 "Recomendar hash para frequência/exatidão e índice balanceado para prefixos em escala; AVL não foi implementada."),
        ],
    ),
]


def limpo(texto):
    """Texto legível em PDF; apenas os travessões editoriais viram hífens ASCII."""
    return texto.replace("–", "-").replace("—", "-")


def marcado(texto):
    partes = re.split(r"(`[^`]+`)", limpo(texto))
    return "".join(
        f'<font name="Consolas" size="9">{html.escape(p[1:-1])}</font>'
        if p.startswith("`") and p.endswith("`") else html.escape(p)
        for p in partes
    )


def falas_da_cor(cor):
    fonte = ROTEIRO.read_text(encoding="utf-8")
    inicio = fonte.index(f"## {cor.title()} ")
    resto = fonte[inicio + 3:]
    fim = resto.find("\n## ")
    secao = resto[:fim] if fim >= 0 else resto
    falas = []
    for linha in secao.splitlines():
        if not linha.startswith("**"):
            continue
        achado = re.fullmatch(r"\*\*(.+?)\*\* \((.+)\) “(.+)”", linha)
        if achado:
            rotulo, acao, fala = achado.groups()
            falas.append((rotulo, acao, fala))
    if len(falas) != 5:
        raise ValueError(f"Esperadas 5 falas para {cor}: {len(falas)}")
    return falas


def estilos(tema):
    tinta = colors.HexColor("#1B2635")
    cor = colors.HexColor(tema["codigo"])
    return dict(
        h1=ParagraphStyle("h1", fontName="Calibri-Bold", fontSize=20,
                          leading=23, textColor=tinta, spaceAfter=8),
        h2=ParagraphStyle("h2", fontName="Calibri-Bold", fontSize=13,
                          leading=16, textColor=colors.HexColor(tema["escuro"]),
                          spaceBefore=13, spaceAfter=7),
        h3=ParagraphStyle("h3", fontName="Calibri-Bold", fontSize=10.6,
                          leading=13, textColor=colors.HexColor(tema["escuro"]),
                          spaceBefore=10, spaceAfter=4),
        body=ParagraphStyle("body", fontName="Calibri", fontSize=10.3,
                            leading=14.2, textColor=tinta, spaceAfter=7),
        small=ParagraphStyle("small", fontName="Calibri", fontSize=9.2,
                             leading=12.2, textColor=tinta, spaceAfter=5),
        micro=ParagraphStyle("micro", fontName="Calibri", fontSize=8.5,
                             leading=10.6, textColor=tinta),
        code=ParagraphStyle("code", fontName="Consolas", fontSize=8.0,
                            leading=9.8, textColor=tinta),
        num=ParagraphStyle("num", fontName="Consolas", fontSize=7.15,
                           leading=9.8, textColor=colors.HexColor("#657486"),
                           alignment=TA_LEFT),
        badge=ParagraphStyle("badge", fontName="Calibri-Bold", fontSize=8.5,
                             leading=10, textColor=cor),
    )


def tabela_arquivos(tema, sty):
    dados = [[Paragraph("ORDEM", sty["micro"]), Paragraph("ARQUIVO EXIBIDO", sty["micro"]),
              Paragraph("LINHAS / PÁGINAS", sty["micro"])]]
    for n, (arquivo, intervalo) in enumerate(tema["arquivos"], 1):
        dados.append([Paragraph(str(n), sty["micro"]),
                      Paragraph(marcado(f"`{arquivo}`"), sty["small"]),
                      Paragraph(limpo(intervalo), sty["small"])])
    tabela = Table(dados, colWidths=[42, 295, 170], hAlign="LEFT", repeatRows=1)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(tema["fundo"])),
        ("LINEBELOW", (0, 0), (-1, 0), 1, colors.HexColor(tema["codigo"])),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tabela


def linhas_numeradas(arquivo, faixas):
    linhas = (RAIZ / arquivo).read_text(encoding="utf-8").splitlines()
    saida = []
    for comeco, fim in faixas:
        if not 1 <= comeco <= fim <= len(linhas):
            raise ValueError(f"Faixa inválida: {arquivo}:{comeco}-{fim}")
        if saida:
            saida.append(("", "..."))
        for numero in range(comeco, fim + 1):
            saida.append((str(numero), linhas[numero - 1].expandtabs(4)))
    return saida


def tabela_codigo(arquivo, faixas, sty, tema):
    dados = []
    for numero, codigo in linhas_numeradas(arquivo, faixas):
        # A quebra é apenas visual; o número permanece associado à linha-fonte.
        pedacos = [codigo[i:i + 99] for i in range(0, len(codigo), 99)] or [""]
        for indice, pedaco in enumerate(pedacos):
            rotulo = numero if indice == 0 else ""
            dados.append([Paragraph(rotulo, sty["num"]),
                          Preformatted(limpo(pedaco), sty["code"])])
    tabela = Table(dados, colWidths=[32, 475], hAlign="LEFT", splitByRow=1)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F7FA")),
        ("LINEBEFORE", (0, 0), (0, -1), 2, colors.HexColor(tema["codigo"])),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 0.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5),
    ]))
    return tabela


def sequencia_pratica(tema, sty):
    """Uma página de comandos em ordem, comum aos dois cadernos da cor."""
    cor = colors.HexColor(tema["codigo"])
    passos = COMANDOS[tema["cor"]]
    historia = [Paragraph("Comandos de demonstração na ordem real", sty["h1"])]
    if tema["cor"] == "AMARELO":
        historia.extend([
            Paragraph("Antes do relógio, na raiz do repositório, execute uma única vez. "
                      "Deixe um segundo PowerShell aberto na mesma pasta para ler o .txt salvo:", sty["small"]),
            Preformatted("\n".join(PREPARO), sty["code"]), Spacer(1, 6),
        ])
    else:
        historia.append(Paragraph(
            "Continue no console aberto pela cor anterior, com o documento 1 selecionado; "
            "não execute novamente os comandos de preparação.", sty["small"]))
    historia.extend([
                Paragraph("Cada janela dura 80 segundos. O limite indicado reserva tempo para digitar, "
                          "apontar a saída e mudar de tela; o restante pertence à fala. "
                          "As entradas após a seta são respostas aos prompts do programa, não comandos do PowerShell. "
                          "Os tempos são metas para ensaio, não medições humanas.", sty["small"]),
                Spacer(1, 7), HRFlowable(width="100%", thickness=1, color=cor)])
    for passo in passos:
        historia.append(KeepTogether([
            Paragraph(f"{passo['janela']}  |  até {passo['segundos']} s para comandos e tela", sty["h2"]),
            Paragraph("<b>Digite:</b> " + marcado(passo["entrada"]), sty["small"]),
            Paragraph("<b>Observe:</b> " + marcado(passo["efeito"]), sty["small"]),
            Paragraph("<b>Onde atua:</b> " + marcado(passo["codigo"]), sty["small"]),
        ]))
    if tema["cor"] == "AMARELO":
        saida = "Passagem: documento 1 selecionado, três linhas originais e fila de macro vazia."
    elif tema["cor"] == "LARANJA":
        saida = "Passagem: documento 1 restaurado e salvo; mantenha o mesmo console para o azul."
    else:
        saida = "Encerramento: o texto não mudou durante a análise. Só após a exposição use 0 para salvar e sair."
    historia.extend([Spacer(1, 8), Paragraph(saida, sty["small"])])
    return historia


def pagina(canvas, documento, tema):
    canvas.saveState()
    cor = colors.HexColor(tema["codigo"])
    if documento.page == 1:
        canvas.setFillColor(cor)
        canvas.rect(0, ALTURA - 139, LARGURA, 139, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor(tema["escuro"]) if tema["cor"] == "AMARELO" else colors.white)
        canvas.setFont("Calibri-Bold", 14)
        canvas.drawString(44, ALTURA - 51, f"DEFESA ORAL / {tema['cor']}")
        canvas.setFont("Calibri-Bold", 25)
        canvas.drawString(44, ALTURA - 91, tema["titulo"])
        canvas.setFont("Calibri", 12)
        canvas.drawString(44, ALTURA - 115, f"{tema['papel']}  |  {tema['periodo']}  |  400 segundos")
    else:
        canvas.setFillColor(cor)
        canvas.rect(0, ALTURA - 34, LARGURA, 34, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor(tema["escuro"]) if tema["cor"] == "AMARELO" else colors.white)
        canvas.setFont("Calibri-Bold", 10)
        canvas.drawString(44, ALTURA - 22, f"DEFESA / {tema['cor']}  |  {tema['titulo']}")
    canvas.setStrokeColor(colors.HexColor("#D8DFE8"))
    canvas.line(44, 37, LARGURA - 44, 37)
    canvas.setFillColor(colors.HexColor("#526171"))
    canvas.setFont("Calibri", 8.3)
    canvas.drawString(44, 24, "Editor de texto com desfazer/refazer  |  revisão dd1b25d")
    canvas.drawRightString(LARGURA - 44, 24, f"{documento.page}")
    canvas.restoreState()


def gerar(tema):
    sty = estilos(tema)
    cor = colors.HexColor(tema["codigo"])
    falas = falas_da_cor(tema["cor"])
    destino = SAIDA / tema["arquivo_saida"]
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=44,
                            rightMargin=44, topMargin=52, bottomMargin=49,
                            title=f"Defesa oral - {tema['cor'].lower()} - 400 segundos",
                            author="Equipe do editor de texto; material preparado com Codex")
    historia = [Spacer(1, 102),
                Paragraph("UM BLOCO, UMA FUNÇÃO NA HISTÓRIA", sty["badge"]),
                Paragraph("O que esta cor precisa apresentar", sty["h1"]),
                Paragraph(html.escape(tema["entrega"]), sty["body"]),
                Paragraph("Arquivos a abrir, nesta ordem", sty["h2"]),
                tabela_arquivos(tema, sty),
                Spacer(1, 10),
                Paragraph("Cinco marcas de 80 segundos", sty["h2"])]

    for rotulo, _, _ in falas:
        historia.append(Paragraph("• " + html.escape(limpo(rotulo)), sty["small"]))
    historia.extend([
        Spacer(1, 8), HRFlowable(width="100%", thickness=1, color=cor),
        Spacer(1, 8),
        Paragraph("Preparação: gerar os dois documentos fictícios e deixar o console aberto antes do relógio. "
                  "A sequência de comandos por cor está antes do mapa de código neste caderno. "
                  "O professor autorizou, segundo o coordenador, "
                  "20 minutos de exposição por três pessoas; as perguntas vêm depois. "
                  "O tempo de leitura e de troca de telas ainda precisa ser ensaiado.", sty["small"]),
        PageBreak(),
        Paragraph("Roteiro falado e operações", sty["h1"]),
        Paragraph("Leia apenas a fala. Execute a ação indicada no mesmo intervalo; "
                  "não leia as instruções entre parênteses.", sty["small"]),
    ])

    for rotulo, acao, fala in falas:
        caixa = Table([[Paragraph("NA TELA  " + marcado(acao), sty["small"])]],
                      colWidths=[507], hAlign="LEFT")
        caixa.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(tema["fundo"])),
            ("LINEBEFORE", (0, 0), (0, 0), 3, cor),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        historia.append(KeepTogether([
            Paragraph(html.escape(limpo(rotulo)), sty["h2"]),
            caixa, Spacer(1, 5),
            Paragraph("FALA  " + marcado(fala), sty["body"]), Spacer(1, 6),
        ]))

    historia += [PageBreak(), *sequencia_pratica(tema, sty), PageBreak(),
                 Spacer(1, 12), HRFlowable(width="100%", thickness=1, color=cor),
                 Spacer(1, 7), KeepTogether([
                     Paragraph("Mapa de código para mostrar", sty["h1"]),
                     Paragraph("Percorra os cartões na ordem abaixo. Os números à esquerda são linhas "
                               "do arquivo real; linhas sem número são continuação visual. "
                               "A explicação separa motivo, mecanismo e resultado.", sty["small"]),
                 ])]
    for n, item in enumerate(tema["cards"], 1):
        faixas = item["faixas"]
        local = "; ".join(f"{a}-{b}" if a != b else str(a) for a, b in faixas)
        if not local:
            local = "páginas 8-9"
        historia.append(KeepTogether([
            Paragraph(f"{n:02d}  {html.escape(item['arquivo'])}  |  {local}", sty["h2"]),
            Paragraph("<b>Motivação:</b> " + marcado(item["motivo"]), sty["small"]),
            Paragraph("<b>Propósito:</b> " + marcado(item["mecanismo"]), sty["small"]),
            Paragraph("<b>Resultado:</b> " + marcado(item["resultado"]), sty["small"]),
        ]))
        if faixas:
            historia += [Spacer(1, 4), tabela_codigo(item["arquivo"], faixas, sty, tema)]
        else:
            historia.append(Paragraph("Na defesa, abra o relatório original nessas páginas; "
                                      "o quadro aqui resume a conexão com o código e os CSVs.", sty["small"]))
        historia.append(Spacer(1, 9))

    doc.build(historia, onFirstPage=lambda c, d: pagina(c, d, tema),
              onLaterPages=lambda c, d: pagina(c, d, tema))
    return destino


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for tema in CONFIG:
        print(gerar(tema))


if __name__ == "__main__":
    main()
