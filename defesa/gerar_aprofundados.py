"""Cadernos teóricos da defesa, com cinco falas de 80 segundos por cor.

As ações, arquivos e recortes de código são os mesmos dos cadernos originais.
As notas do mapa servem ao estudo e às perguntas; não adicionam tempo de fala.
Execute: python -m defesa.gerar_aprofundados
"""

from __future__ import annotations

import html
import re
from copy import deepcopy

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    HRFlowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

from defesa.gerar_pdfs import (
    APRESENTADORES, CONFIG, RAIZ, SAIDA, estilos, falas_da_cor, limpo, marcado,
    tabela_arquivos, tabela_codigo,
)


BASE = "a0f8039"  # código, CSVs e relatório da main antes destes cadernos

# Cada fala substitui a fala base do mesmo intervalo, sem alterar a ação da tela.
FALAS = {
    "AMARELO": [
        "Em Python, o bloco `if __name__ == '__main__'` inicia o menu só quando executamos `main.py`; importar o módulo para testes não abre a interface. Selecionamos o primeiro documento e mostramos a seta do cursor. Essa separação deixa o console responsável pela entrada e os módulos de domínio pelas regras. O resultado visível é o texto carregado, pronto para ser alterado sem confundir interface com armazenamento.",
        "Cada `Documento` mantém metadados e instâncias próprias de lista, pilhas e fila. `field(default_factory=...)` cria uma estrutura nova por objeto, evitando históricos compartilhados. `Catalogo.criar` checa título, autor e capacidade antes de mudar o vetor; se uma pré-condição falha, lança exceção sem inserir registro. O ID só avança após sucesso. Assim, selecionar outro documento troca também o estado de edição.",
        "Na lista dupla, os campos de um nó guardam referências para os vizinhos. Python administra memória, mas não corrige ligações lógicas: o programa precisa atualizar `anterior` e `proximo` dos dois lados. A inserção separa vazio, começo, fim e meio para preservar o invariante. O cursor recebe o nó novo. Encontrar uma posição arbitrária pode custar O(n), mesmo que religar os vizinhos seja constante.",
        "Subir e descer seguem a referência já presente no cursor e alteram o índice em uma unidade. Isso é O(1) por passo, diferentemente de procurar uma linha pelo número. Antes de acessar `anterior` ou `proximo`, a função verifica se existe vizinho; `PrecondicaoErro` impede usar `None` como nó. A seta na interface confirma que referência e índice continuam sincronizados.",
        "`Editor._inserir` delega a mudança à lista e devolve uma `Acao` com posição e estados do cursor. `_registrar` empilha esse delta em undo e limpa redo, porque a linha do tempo mudou. Também reconta palavras e avança a revisão, invalidando índices textuais em cache; por isso a edição completa não custa apenas O(1). Desfazer usa o delta para remover a linha de ensaio.",
    ],
    "LARANJA": [
        "Uma fila encadeada guarda referências para início e fim. Enfileirar altera o fim; desenfileirar remove o início, ambos em O(1). Essa política FIFO faz a macro executar comandos na ordem cadastrada. Preparamos `inserir` e depois `alterar`: o segundo comando encontra a linha criada pelo primeiro. A saída contém a linha revisada, mostrando que a ordem é parte do resultado, não apenas detalhe da interface.",
        "`executar_macro` consome a fila, guarda cada `Acao` num `Lote` e registra o lote só depois de todos os comandos terminarem. Se surgir `PrecondicaoErro`, o tratamento limpa pendentes, inverte as ações já feitas e restaura o cursor. A reversão precisa seguir a ordem contrária para respeitar dependências, como alterar a linha recém-inserida. Um undo reverte o lote inteiro.",
        "A pilha encadeada guarda topo e tamanho. Empilhar cria um nó que aponta para o topo antigo; desempilhar avança essa referência. Ambas são O(1). Undo contém ações aplicadas, e redo contém ações revertidas. Ao desfazer, o editor move uma ação para redo; refazer move de volta. Nova edição limpa redo, pois aquele futuro deixou de corresponder ao texto atual.",
        "`localizar` percorre tokens, não uma subcadeia arbitrária. Na troca, o editor compara palavras normalizadas e conserva pontuação e espaços entre elas. `substituir_todas` soma as ocorrências de cada linha alterada e registra tudo num único `Lote`. A busca encontra duas ocorrências de `casa`; um undo recupera ambas. O custo cresce com o texto percorrido, mesmo que o histórico receba só uma ação.",
        "Undo existe enquanto a sessão guarda pilhas em memória. `salvar_versao` grava texto numerado e metadados JSON, incrementa o número e salva o catálogo. `ler_versao` exige os dois arquivos; restaurar aplica o snapshot como lote reversível. Na demonstração, lemos a versão um sem restaurá-la. O histórico persiste entre execuções, embora gravar vários arquivos não constitua uma transação atômica em disco.",
    ],
    "AZUL": [
        "Tokenizar é transformar caracteres em unidades reconhecidas igualmente por todas as análises. `trechos_palavras` percorre a string Python por índices, aceita letras, marcas combinantes e hífen interno, e devolve posições no texto original. `normalizar_palavra` aplica `casefold` e NFC: ignora caixa, mas preserva acentos. Assim `Casa` equivale a `casa`, enquanto `arvore` difere de `árvore`. A substituição usa as posições originais, preservando pontuação.",
        "Bag-of-words guarda em `TabelaHash` a frequência de cada token. O vocabulário usa `Conjunto` sobre a própria hash para eliminar repetição. União e interseção formam conjuntos novos; Jaccard divide seus tamanhos. Nos exemplos, dez palavras pertencem aos dois documentos e vinte e uma aparecem em pelo menos um: 0,4762. Frequência e similaridade respondem perguntas diferentes. Para dois vocabulários vazios, o código define similaridade um, evitando divisão por zero.",
        "Cada linha gera termos distintos; o grafo liga cada par que aparece nela. BFS usa fila e percorre em camadas; DFS usa pilha e aprofunda caminhos, ambos a partir de `árvore`. Para sugestões, a BST entrega prefixos em ordem; a hash varre as chaves. `documento.revisao` invalida os índices depois de editar. Mostramos percursos e sugestão sem modificar o texto.",
        "Os CSVs registram tempos medidos, não limites garantidos. Com cinquenta mil entradas aleatórias, Insertion demorou cerca de 486 segundos; Quick, 0,620 segundo. A diferença é coerente com O(n²) contra O(n log n) médio, mas depende da implementação e da máquina. Na BST simples, cinco mil inserções ordenadas geraram altura cinco mil; aleatórias, altura trinta. Como buscar custa O(h), a ordem de inserção pode anular a vantagem da árvore.",
        "Hash oferece O(1) esperado para busca exata e contagem, sujeito a colisões. Para prefixos em ordem, um índice ordenado é adequado; a BST simples pode degenerar, por isso recomendamos árvore balanceada em escala maior. O ranking usa Merge para frequência e ordem alfabética. AVL é recomendação, não implementação. O relatório liga medições à decisão. Terminamos a exposição; o professor define o tempo das perguntas.",
    ],
}


# Mesma ordem de cartões dos cadernos originais. Cada nota aprofunda o que já
# está no roteiro; é material de consulta e não uma segunda fala.
NOTAS = {
    "AMARELO": [
        ("Python distingue execução direta de importação pelo valor de __name__. O teste de entrada impede que importar main.py em outro módulo dispare o menu.",
         "A interface chama executar(); regras e TADs continuam testáveis separadamente. Apontar esse limite de responsabilidade, sem gastar o bloco com detalhes do menu."),
        ("field(default_factory=...) chama o construtor para cada Documento. Um valor mutável compartilhado no campo faria linhas e históricos de documentos diferentes se misturarem.",
         "ListaDupla, Pilha e Fila são objetos referenciados pelo registro. proxima_versao e revisao controlam persistência e reconstrução de índices textuais."),
        ("Pré-condição é estado exigido antes da operação; pós-condição é o estado garantido se ela retorna. A função verifica entradas e capacidade antes de acrescentar ao vetor.",
         "A exceção interrompe a execução da função em Python. Como o ID avança após a inserção, uma falha validada não cria um ID consumido sem registro."),
        ("Invariante é uma relação que permanece verdadeira após toda operação. Na lista dupla, proximo.anterior e anterior.proximo devem apontar de volta, inclusive após inserir no meio.",
         "Referências Python são alteradas por atribuição aos campos; o coletor de lixo não substitui a religação lógica. Buscar um índice usa uma ponta da lista; o ajuste local dos vizinhos é O(1)."),
        ("Uma operação adjacente só precisa da referência do nó atual: custo O(1). O índice do cursor é estado redundante útil à interface, portanto deve acompanhar cada movimento.",
         "O teste de fronteira vem antes de ler o vizinho. A PrecondicaoErro evita acessar atributo de None e mantém cursor e índice no estado anterior."),
        ("Uma Acao é um delta reversível: tipo, índice, conteúdo antes/depois e posição do cursor. Undo aplica a operação inversa; redo reaplica a direta.",
         "_registrar apaga redo ao criar um novo ramo de edições. Contar palavras percorre o documento; a inserção do nó pode ser local, mas a edição completa inclui esse recálculo."),
    ],
    "LARANJA": [
        ("Fila implementa FIFO por nós encadeados. Guardar início e fim permite enfileirar e desenfileirar em O(1) sem deslocar elementos.",
         "A macro depende da sequência: alterar só funciona sobre a linha inserida antes. O par de comandos demonstra a relação causal na tela."),
        ("Atomicidade aqui é lógica dentro da sessão para falhas de pré-condição, não uma garantia geral de transação de banco de dados.",
         "O try/except captura PrecondicaoErro; desfaz ações anteriores e restaura cursor. O lote só entra em undo ao final. A reversão interna usa uma pilha para aplicar inversas em ordem contrária."),
        ("Pilha LIFO corresponde à ordem de reversão de alterações. Um nó novo aponta para o topo anterior; remover o topo não exige percorrer a estrutura.",
         "As duas pilhas guardam estados opostos do mesmo histórico. Nova edição limpa redo em _registrar, evitando reaplicar uma ação de um caminho que deixou de existir."),
        ("Undo e redo são duas transições de estado sobre o mesmo registro de ação. O conteúdo antes/depois e o cursor permitem aplicar uma transformação e sua inversa.",
         "desfazer desempilha de undo, reverte a ação e empilha em redo; refazer desempilha de redo, reaplica e retorna a undo. A contagem de palavras é recalculada."),
        ("A unidade de busca é um token normalizado. Procurar uma palavra inteira evita falso positivo dentro de outra palavra, como casa dentro de casado.",
         "A função percorre linhas, soma ocorrências e agrupa alterações num Lote. O undo é uma ação para o usuário, mesmo quando o processamento varreu muitas letras."),
        ("Snapshot é cópia numerada do estado textual; difere do histórico de ações guardado apenas em memória. A gravação usa UTF-8 para o .txt e JSON para metadados.",
         "A leitura valida a presença dos dois arquivos. A restauração pode ser desfeita na sessão, mas a sequência de gravações em disco não promete atomicidade contra interrupção externa."),
    ],
    "AZUL": [
        ("Uma string Python é sequenciada por pontos de código Unicode. Letras com acento decomposto podem incluir marca combinante; a tokenização a associa à letra anterior.",
         "casefold faz comparação sem distinguir caixa; NFC reúne formas canonicamente equivalentes. Acentos continuam relevantes. Posições retornadas apontam ao texto original para manter pontuação e espaços."),
        ("Bag-of-words é função termo -> contagem; uma tabela hash oferece operações esperadas constantes, sujeitas a colisões. Conjunto descarta multiplicidade, pois Jaccard mede presença de termos.",
         "União e interseção não alteram os conjuntos originais. 10/21 é a razão observada; dois vazios retornam 1 por convenção explícita, evitando divisão por zero."),
        ("O ranking usa Merge sobre registros (palavra, frequência). O grafo é não dirigido: a mesma linha gera pares de palavras distintas; com k termos, construir pares tem custo quadrático em k.",
         "BFS e DFS usam, respectivamente, fila e pilha dentro do TAD Grafo. São geradores em Python: o console consome seus valores ao imprimir os percursos."),
        ("Uma BST simples tem busca O(h), com h dependente da ordem de inserção. O percurso por faixa entrega prefixos em ordem; a hash não possui intervalo ordenado e varre chaves.",
         "O cache guarda BST e hash por revisao do documento. Editar, desfazer ou refazer aumenta revisao e força reconstrução para não sugerir palavras obsoletas."),
        ("Medição empírica compara execuções específicas; complexidade assintótica descreve crescimento. Quick tem O(n log n) médio e O(n²) pior caso; Insertion é O(n²).",
         "No CSV, 619,9659 ms do Quick e 486084,6726 ms do Insertion referem-se ao mesmo cenário de 50.000 registros aleatórios. Não extrapolar tempo fixo para outras máquinas."),
        ("A altura em nós da BST ordenada foi 5.000 para 5.000 chaves; isso equivale a uma cadeia. No ensaio aleatório foi 30, sem garantia universal.",
         "Como a busca segue um caminho de altura h, a medição sustenta o alerta de pior caso O(n) da BST não balanceada."),
        ("A resposta ENADE combina operação dominante e evidência: hash para contagem/busca exata, estrutura ordenada balanceada para prefixos em escala.",
         "AVL aparece como recomendação, não código entregue. O relatório técnico nas páginas 8-9 fornece números, limites e justificativa para essa decisão."),
    ],
}


def contar_palavras(fala):
    return len(re.findall(r"\b[\wÀ-ÿ]+\b", fala))


def pagina(canvas, doc, tema):
    largura, altura = A4
    cor = colors.HexColor(tema["codigo"])
    canvas.saveState()
    if doc.page == 1:
        canvas.setFillColor(cor)
        canvas.rect(0, altura - 151, largura, 151, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor(tema["escuro"]) if tema["cor"] == "AMARELO" else colors.white)
        canvas.setFont("Calibri-Bold", 13)
        canvas.drawString(44, altura - 47, f"DEFESA ORAL / {tema['cor']}")
        canvas.setFont("Calibri-Bold", 21)
        canvas.drawString(44, altura - 83, "Embasamento aprofundado")
        canvas.setFont("Calibri", 11)
        canvas.drawString(44, altura - 109, f"{APRESENTADORES[tema['cor']]}  |  {tema['periodo']}  |  400 segundos")
    else:
        canvas.setFillColor(cor)
        canvas.rect(0, altura - 34, largura, 34, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor(tema["escuro"]) if tema["cor"] == "AMARELO" else colors.white)
        canvas.setFont("Calibri-Bold", 10)
        canvas.drawString(44, altura - 22, f"DEFESA APROFUNDADA / {tema['cor']}  |  {APRESENTADORES[tema['cor']]}")
    canvas.setStrokeColor(colors.HexColor("#D8DFE8"))
    canvas.line(44, 37, largura - 44, 37)
    canvas.setFillColor(colors.HexColor("#526171"))
    canvas.setFont("Calibri", 8.2)
    canvas.drawString(44, 24, f"Editor com desfazer/refazer  |  base {BASE}  |  estudo, não ensaio registrado")
    canvas.drawRightString(largura - 44, 24, str(doc.page))
    canvas.restoreState()


def gerar(tema_original):
    tema = deepcopy(tema_original)
    cor_nome = tema["cor"]
    tema["titulo"] = "Embasamento aprofundado"
    tema["arquivo_saida"] = f"Defesa oral com embasamento aprofundado - {cor_nome.title()}.pdf"
    sty = estilos(tema)
    cor = colors.HexColor(tema["codigo"])
    falas_originais = falas_da_cor(cor_nome)
    falas = FALAS[cor_nome]
    notas = NOTAS[cor_nome]
    assert len(falas_originais) == len(falas) == 5
    assert len(notas) == len(tema["cards"])
    contagens = [contar_palavras(f) for f in falas]
    if any(n > 82 for n in contagens):
        raise ValueError(f"Fala longa demais para o alvo de 80 s: {cor_nome} {contagens}")

    destino = SAIDA / tema["arquivo_saida"]
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=44,
                            rightMargin=44, topMargin=52, bottomMargin=49,
                            title=f"Defesa oral com embasamento aprofundado - {cor_nome.title()}",
                            author="Equipe do editor de texto; preparado com apoio do Codex")
    historia = [Spacer(1, 116),
                Paragraph(f"DEFESA ORAL COM EMBASAMENTO APROFUNDADO - {cor_nome}", sty["badge"]),
                Paragraph(f"{APRESENTADORES[cor_nome]}: explicação técnica essencial", sty["h1"]),
                Paragraph("Este caderno usa os mesmos cinco intervalos, ações, arquivos e recortes da defesa por cor. "
                          "A fala foi reescrita para explicar por que o código em Python produz cada resultado. "
                          "O mapa posterior é material de estudo: seus detalhes não acrescentam minutos à exposição.", sty["body"]),
                Paragraph("Arquivos a abrir na mesma ordem", sty["h2"]),
                tabela_arquivos(tema, sty),
                Paragraph("Orçamento de cada janela de 80 segundos", sty["h2"])]

    linhas_tempo = [[Paragraph("INTERVALO", sty["micro"]), Paragraph("PALAVRAS", sty["micro"]),
                    Paragraph("LEITURA LENTA", sty["micro"]), Paragraph("TELA E PAUSAS", sty["micro"])]]
    for (rotulo, _, _), n in zip(falas_originais, contagens):
        intervalo = rotulo.split(" ", 1)[0]
        segundos_leitura = round(n * 60 / 80)
        linhas_tempo.append([Paragraph(limpo(intervalo), sty["micro"]),
                             Paragraph(str(n), sty["micro"]),
                             Paragraph(f"~{segundos_leitura} s", sty["micro"]),
                             Paragraph(f"~{80 - segundos_leitura} s", sty["micro"])])
    tabela_tempo = Table(linhas_tempo, colWidths=[137, 90, 137, 143], hAlign="LEFT")
    tabela_tempo.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(tema["fundo"])),
        ("LINEBELOW", (0, 0), (-1, 0), 1, cor),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    historia += [tabela_tempo, Spacer(1, 8),
                 Paragraph("Estimativa com leitura a 80 palavras por minuto. Cada intervalo continua com alvo de "
                           "80 segundos; a duração real depende do ensaio. Prepare os documentos fictícios e abra "
                           "as janelas antes do relógio.", sty["small"]),
                 PageBreak(), Paragraph("Roteiro falado e operações", sty["h1"]),
                 Paragraph("Leia somente o texto marcado FALA. Execute a ação de tela no mesmo intervalo. "
                           "As notas do mapa não são uma segunda fala.", sty["small"])]

    for (rotulo, acao, _), fala in zip(falas_originais, falas):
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
            Paragraph(html.escape(limpo(rotulo)), sty["h2"]), caixa, Spacer(1, 5),
            Paragraph("FALA TÉCNICA  " + marcado(fala), sty["body"]), Spacer(1, 6),
        ]))

    historia += [Spacer(1, 12), HRFlowable(width="100%", thickness=1, color=cor),
                 Spacer(1, 8), KeepTogether([
                     Paragraph("Mapa de código para mostrar", sty["h1"]),
                     Paragraph("Mesmos recortes numerados da defesa original. Fundamento e leitura do código "
                               "servem para preparação e perguntas; durante os 400 segundos, aponte somente "
                               "as linhas que sustentam a fala de cada intervalo.", sty["small"]),
                 ])]
    for numero, (item, (fundamento, implementacao)) in enumerate(zip(tema["cards"], notas), 1):
        faixas = item["faixas"]
        local = "; ".join(f"{a}-{b}" if a != b else str(a) for a, b in faixas) or "páginas 8-9"
        historia.append(KeepTogether([
            Paragraph(f"{numero:02d}  {html.escape(item['arquivo'])}  |  {local}", sty["h2"]),
            Paragraph("<b>Fundamento teórico:</b> " + marcado(fundamento), sty["small"]),
            Paragraph("<b>Na implementação:</b> " + marcado(implementacao), sty["small"]),
            Paragraph("<b>Efeito que deve ser observado:</b> " + marcado(item["resultado"]), sty["small"]),
        ]))
        if faixas:
            historia += [Spacer(1, 4), tabela_codigo(item["arquivo"], faixas, sty, tema)]
        else:
            historia.append(Paragraph("Abrir o relatório original nas páginas indicadas; "
                                      "não apresentar AVL como funcionalidade implementada.", sty["small"]))
        historia.append(Spacer(1, 9))

    doc.build(historia, onFirstPage=lambda c, d: pagina(c, d, tema),
              onLaterPages=lambda c, d: pagina(c, d, tema))
    return destino, contagens


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for tema in CONFIG:
        destino, contagens = gerar(tema)
        print(f"{destino} | palavras por bloco: {contagens}")


if __name__ == "__main__":
    main()
