# Editor de texto com desfazer/refazer

Trabalho final de Estrutura de Dados. Aplicativo em console, Python 3.9 ou superior, com TADs próprios. Os exemplos do sistema são fictícios.

## Executar

No diretório raiz do repositório:

```powershell
python main.py
```

O editor cria `dados/` para persistir o catálogo, os arquivos `.txt` e as versões. A pasta fica fora do Git para não misturar dados de cada computador com o código. Para usar outra pasta em uma demonstração, execute `python -c "from dominio.console import executar; executar('meus_dados')"`.

Para preparar dois documentos fictícios numa pasta isolada: `python -m exemplos.preparar`. Eles serão gravados em `exemplos_saida/`; essa pasta pode ser aberta com `python -c "from dominio.console import executar; executar('exemplos_saida')"`.

1. Crie um documento no menu 1. O cadastro guarda ID, título, autor fictício, data e número de palavras.
2. Insira linhas com o menu 6; o cursor começa na linha inserida. Use 9 e 10 para percorrer nos dois sentidos.
3. Edite, apague, recorte ou cole; use 14 e 15 para desfazer e refazer alterações.
4. Enfileire uma macro no menu 16 e execute no 17. A fila preserva a ordem; o lote inteiro é uma unidade de undo. Se um comando falha, as alterações do lote são revertidas.
5. Use os menus 18 a 25 para busca, substituição, estatísticas, conjuntos, grafo, dicionário, ordenação e busca no cadastro.
6. Salve uma versão no menu 26 e consulte ou restaure no 27. O menu 0 salva os documentos e encerra.

O editor opera **por linha**, sem edição individual de caracteres. As pilhas guardam alterações no documento; deslocar o cursor e copiar não entram no histórico. Recortar é uma remoção e pode ser desfeito. Quando o clipboard recebe o sexto recorte, descarta o mais antigo. O histórico de versões é persistido; restaurar uma versão também pode ser desfeito na sessão atual.

## Regras do texto

- A tokenização aceita letras Unicode e hífen interno; ignora números e pontuação. Converte palavras com `casefold`, preservando acentos. Assim, `Casa` e `casa` coincidem; `arvore` e `árvore` são distintas.
- A ordem alfabética ignora acentos na comparação principal e usa a grafia original como desempate.
- A matriz registra contagem das 26 letras básicas por linha, dobrando acentos apenas nessa estatística.
- No grafo, palavras distintas que aparecem numa mesma linha recebem arestas bidirecionais. BFS e DFS percorrem o componente alcançável a partir da palavra fornecida.
- O corretor compara com um pequeno léxico fictício embutido e sugere palavras até distância de edição 2. O autocompletar reúne esse léxico e o vocabulário do documento.
- Os índices BST e hash do autocompletar ficam em cache por revisão do documento e são reconstruídos após uma edição, undo ou redo.
- Jaccard = `|A ∩ B| / |A ∪ B|`; por convenção, dois documentos vazios têm similaridade 1.

## Testes

```powershell
python -m unittest discover -s testes -v
```

Os testes cobrem os nove TADs, limites de capacidade, elementos ausentes, as cinco ordenações, as duas buscas, edição, undo/redo, falha transacional de macros, persistência e análise textual. A tokenização normaliza palavras Unicode em NFC sem remover acentos; localização, substituição, frequência, Jaccard, autocompletar e corretor seguem essa regra. `testes/test_console_integracao.py` percorre as 28 opções do menu e a saída em duas sessões, com documentos fictícios em um diretório temporário. O teste pode ser executado sozinho com `python -m unittest testes.test_console_integracao -v`.

## Benchmark

Instale a biblioteca de gráficos apenas para gerar os PNGs:

```powershell
python -m pip install -r requirements-benchmark.txt
python -m benchmark.benchmark
```

O modo completo mede os cinco algoritmos em **1.000, 10.000 e 50.000** registros sintéticos, com dados aleatórios, ordenados e inversos. Os algoritmos quadráticos para 50.000 registros podem demorar. O script também mede 200 consultas idênticas para busca sequencial, binária, BST e hash; busca por prefixo com BST e hash; e altura/tempo da BST após inserção ordenada ou aleatória. A semente de embaralhamento é `2026`. Resultados e gráficos são gravados em `benchmark/resultados/`. Para verificar rapidamente o script, use `python -m benchmark.benchmark --rapido`; esse modo grava em `benchmark/resultados_rapido/` (fora do Git) e **não substitui** as medições exigidas nem altera os CSVs/PNGs usados no relatório.

As medições são de tempo de parede (`perf_counter_ns`) neste computador e podem variar conforme hardware e carga. Cada consulta de busca recebe o mesmo conjunto de 100 chaves presentes e 100 ausentes. A busca binária recebe vetor previamente ordenado; a preparação das estruturas não entra no tempo de consulta. As tabelas registram milissegundos por lote e nanosegundos por busca na demonstração do desbalanceamento.

## Relatório técnico

O PDF oficial está em [`Relatório do projeto/Relatorio_Tecnico Editor-de-Texto-com-Desfazer-Refazer.pdf`](<Relatório do projeto/Relatorio_Tecnico Editor-de-Texto-com-Desfazer-Refazer.pdf>). O arquivo anterior em `relatorio/` foi substituído pelo PDF fornecido para a entrega.

Para gerar uma cópia de conferência a partir do benchmark **completo**, sem sobrescrever o PDF oficial:

```powershell
python -m pip install -r requirements-relatorio.txt
python -m relatorio.gerar_relatorio --saida "$env:TEMP\relatorio_tecnico_gerado.pdf"
```

O gerador exige as 45 medições de ordenação, as comparações de busca/prefixo, a medição da BST e os dois gráficos. Ele falha se algum resultado estiver faltando, evitando relatório com números presumidos.

O gerador usa a fonte **Carlito** (métrica do Calibri; no Linux, pacote `fonts-crosextra-carlito`). Sem Carlito ele usa Calibri, Arial ou Vera, e as quebras de linha podem mudar; confira se a cópia gerada continua com 8 a 12 páginas. `relatorio/relatorio_tecnico.docx` e `relatorio/gerar_relatorio.py` permanecem como fontes editáveis das etapas anteriores. O PDF oficial fornecido tem diferenças de capa e identificação da Etapa 12; uma futura regeneração para entrega exige sincronizar essas fontes e conferir o resultado antes de substituir o PDF oficial.

## Organização

- `tads/`: implementações próprias de lista estática, listas simples/dupla, pilha, fila, BST, hash, Conjunto e grafo.
- `algoritmos/`: três ordenações simples, Quick, Merge e buscas sequencial/binária.
- `dominio/`: cadastro, regras de edição, persistência, tokenização, análise de texto e console.
- `benchmark/`: experimentos e gráficos.
- `testes/`: testes automatizados.
- `PLANO_ETAPAS.md`: divisão **planejada** do trabalho e critérios de conclusão.
- `MATRIZ_REQUISITOS.md`: correspondência dos 15 itens do PDF com funções, provas e decisões auditadas na Etapa 1.
- `CONTRIBUICOES.md`: registro de mudanças e commits reais, distinguindo integrantes, assistentes e merges.
- `docs/etapa8_integracao.md` e `docs/etapa9_auditoria.md`: execução reproduzível e checklist atualizado dos 15 requisitos.
- `docs/etapa11_revisao_cruzada.md`: revisão cruzada da entrega (comandos, páginas do PDF conferidas e pendências com responsável).
- `docs/etapa12_preparacao.md`: evidências e ensaio candidato da defesa; o prompt e o roteiro finais dependem da versão efetivamente entregue e do simulado real.
- `docs/etapa12_roteiro_20min.md`: distribuição 5 + 7 + 8 descrita no PDF, preservada para consulta.
- `docs/etapa12_apresentacao_400s.md`: exposição confirmada pelo coordenador com o professor, em três blocos de **400 segundos preparados**, identificados por amarelo, laranja e azul, seguidos de perguntas sem duração definida.
- `docs/etapa12_comandos_por_cor.md`: sequência reproduzível de comandos do menu e PowerShell, resultados, arquivos aplicados e tempo reservado em cada janela; usar uma sessão contínua na ordem amarelo, laranja e azul. Regenerar com `python -m defesa.gerar_guia_comandos`.
- `output/pdf/defesa_amarela.pdf`, `defesa_laranja.pdf` e `defesa_azul.pdf`: cadernos temáticos com falas, ordem de arquivos, recortes numerados do código e motivo, propósito e resultado de cada trecho. Regenerar com `python -m defesa.gerar_pdfs` após alterar o código ou o roteiro.
- `output/pdf/Defesa oral com embasamento aprofundado - Amarelo.pdf`, `- Laranja.pdf` e `- Azul.pdf`: cadernos de estudo com o mesmo relógio e os mesmos arquivos, falas técnicas curtas e fundamentos teóricos ligados ao código real. O mapa ampliado é apoio de estudo, não tempo adicional de exposição. Regenerar com `python -m defesa.gerar_aprofundados`.
- `docs/etapa12_atribuicao_cores.md`: rubrica e evidências da atribuição dos três blocos: Caio Rocha (amarelo), Letícia Costa (laranja) e Guilherme Almeida (azul).
- `GUIA_REPERTORIO.md`: tópicos e perguntas para cada integrante estudar o código real; não é o roteiro da defesa.
- `relatorio/`: relatório técnico baseado nas medições efetivas.

As estruturas centrais não usam `list.append/pop/insert`, `collections.deque`, `queue`, `heapq`, `set`, `dict` como estrutura, `sorted` ou `list.sort`. A lista Python aparece somente como vetor de capacidade fixa, matriz ou vetor de baldes da hash. `dict` representa apenas registros persistidos em JSON.

## Autoria e IA

O código inicial desta branch foi produzido com apoio do Codex para arquitetura, implementação, testes e documentação. Esse uso deve constar no relatório. O plano distribui a revisão e evolução por integrante, mas **não atribui contribuição individual antes de ela ocorrer**. Cada membro deve compreender o código inteiro, implementar e registrar suas alterações com a própria identidade Git; não se deve criar commits em nome de outra pessoa.
