# Etapa 9 — auditoria técnica da entrega (Caio Rocha)

Data: 07/12/2026. Fonte de requisitos: `../Trabalho Final - Estrutura de Dados.pdf`, seções 3, 4, 7 e 8 (núcleo, tema do editor, produtos e avaliação). Base integrada auditada: `4843728` mais as alterações da Etapa 8. Os identificadores abaixo seguem `MATRIZ_REQUISITOS.md`. **Implementado/testado** se refere ao código; não equivale a entrega final aceita nem a autoria pessoal de Caio. Esta auditoria foi produzida pelo Codex sob sua direção.

## Rastreabilidade dos 15 itens

| Item | Implementação concreta | Evidência executada ou inspecionada | Situação |
|---|---|---|---|
| 1.1 TADs e contratos | `tads/` define classes, invariantes e `PrecondicaoErro`; `dominio/editor.py` separa regras | `testes/test_lineares.py`, `test_indexacao.py`, `test_grafo.py`; auditoria AST das operações públicas dos TADs, com pós-condição acrescida nas duas propriedades `capacidade` | Implementado/testado |
| 1.2 Vetor, matriz, registros e referências | `ListaEstatica`, `NoDuplo`, `matriz_letras` e `Documento` | `test_limite_de_capacidade`, `test_cursor_valido_apos_remover_primeira_meio_e_ultima`, `test_uma_linha_por_linha_e_26_colunas`; menu 20 | Implementado/testado |
| 1.3 Módulos e funções | `main.py` apenas chama `dominio.console.executar`; módulos `tads`, `algoritmos`, `dominio` | Inspeção de `main.py` e execução real pelo teste de console | Implementado/testado |
| 1.4 Cadastro em vetor | `dominio/catalogo.py:Catalogo.criar/listar/alterar/excluir` | `testes/test_catalogo.py`, `testes/test_lineares.py` e menus 1–4 | Implementado/testado |
| 1.5 Lista estática | `tads/lista_estatica.py` para cadastro e clipboard de 5 | `test_limite_de_capacidade`, `test_clipboard_descarta_o_mais_antigo`; menus 11–13 | Implementado/testado |
| 2.1 Lista simples: nós e extremos | `tads/lista_encadeada.py:No, inserir_inicio/inserir_fim` | `test_um_no_inicio_e_fim_coincidem`; tokenização usa a lista | Implementado/testado |
| 2.2 Lista simples: meio, remoção e percurso | `ListaEncadeada.inserir/remover/buscar/__iter__` | `test_insercao_no_meio_nao_perde_a_cadeia`, `test_remover_ultimo_atualiza_fim` | Implementado/testado |
| 2.3 Lista dupla e cursor | `tads/lista_dupla.py` com `anterior/proximo`, `subir/descer` | `test_cursor_percorre_os_dois_sentidos`, `test_undo_redo_restaura_cursor_da_acao`; menus 5–10 | Implementado/testado |
| 2.4 Pilhas e fila | `tads/pilha.py`, `tads/fila.py`, `Editor.desfazer/refazer/executar_macro` | `test_macro_fifo_e_historico_em_lote`, `test_macro_falha_preserva_estado_e_historico`; menus 14–17 | Implementado/testado |
| 2.5 BST e grafo | `tads/arvore_bst.py` com três percursos; `tads/grafo.py` com BFS/DFS | `test_tres_percursos`, `test_remover_raiz_com_dois_filhos_usa_sucessor`, `test_bfs_ordem_por_camadas`, `test_dfs_ordem`; menus 22–23. Os três percursos da BST são testados, embora o menu não os liste lado a lado | Implementado/testado |
| 3.1 Três ordenações simples | `algoritmos/ordenacao.py`: Bubble, Selection, Insertion | `test_cinco_ordenacoes_e_dois_campos`, menu 24 | Implementado/testado |
| 3.2 Quick, Merge e experimento | Mesmo módulo e `benchmark/benchmark.py` | CSV com 45 linhas de dados = 5 algoritmos × 3 tamanhos × 3 cenários; gráfico `ordenacao.png`; análise em `docs/etapa6_analise_benchmark.md`. O experimento completo foi produzido na Etapa 6; nesta auditoria, validamos arquivos e formato, sem repetir os tempos | Implementado, medição anterior documentada |
| 3.3 Buscas e hash | `algoritmos/busca.py`, `tads/tabela_hash.py` | `test_busca_ausente_presente`, `test_colisao_real_e_ambas_acessiveis`, `test_redimensiona_acima_de_075_sem_perder_chaves`; `busca.csv` com 12 linhas; menus 23 e 25 | Implementado/testado |
| 3.4 Conjunto e desbalanceamento | `tads/conjunto.py`, `ArvoreBST.altura` | `test_seis_operacoes`, `test_dados_ordenados_degeneram_altura`; `bst_desbalanceamento.csv` com 6 linhas | Implementado/testado |
| 3.5 IA/CD e caso ENADE | `dominio/analise.py:bag_of_words/vocabulario/comparar`, relatório seção 7 | `test_bag_of_words`, `test_operacoes_e_jaccard`, `test_saida_confere_com_relatorio`; menu 21; seção ENADE existente no PDF | Implementado/testado; atualizar relatório final |

## Tema do editor e complementares

O teste `testes/test_console_integracao.py` percorreu **todas as opções 0–28** em duas sessões, incluindo cadastro, edição por linha, cursor, pilhas, macro FIFO, clipboard, comparação, grafo, autocompletar BST/hash, corretor, ordenação, buscas, versões e persistência. Localizar/substituir com contagem é coberto por `testes/test_complementares.py`, inclusive palavra inteira, total coerente com localizar e undo único. O histórico de versões é persistido e reaberto no segundo processo. A escolha voluntária das duas complementares consta do plano; a aceitação da substituição com contagem como complementar distinta da busca básica ainda deve ser confirmada pelo professor.

## Quatro produtos exigidos

| Produto | Evidência atual | Estado para entrega |
|---|---|---|
| Código Git + README | Merges #2–#5 em `codex/implementacao-inicial` (`a8e6417`, `a4983d6`, `35deee1`, `4843728`); `README.md` com execução e reprodução | Presente; publicar esta auditoria e verificar branch escolhida para entrega |
| Testes de pelo menos quatro TADs | Nove TADs cobertos; suíte integrada no Python 3.12 sem pacotes: **135 testes, 134 aprovados, 1 ignorado** | Presente; registrar claramente o limite NFC |
| Benchmark, tabelas e gráficos | `ordenacao.csv` 45, `busca.csv` 12, `prefixo.csv` 6, `bst_desbalanceamento.csv` 6; `ordenacao.png` e `busca.png` | Presente; números do experimento completo da Etapa 6, sem repetição integral nesta auditoria |
| Relatório PDF de 8–12 páginas | `relatorio/relatorio_tecnico.pdf` tem 9 páginas, criado em 05/12/2026 | **Atualização obrigatória na Etapa 10**: texto e gerador ainda atribuem a Etapa 8 a Larissa e a divisão/declaração de IA não refletem Etapas 4–9 e merges. Regenerar, conferir 8–12 páginas e revisar visualmente |

## Regras da linguagem, dados e autoria

- `main.py` contém só o ponto de entrada; a lógica está separada por módulos. A busca textual em `tads/`, `algoritmos/` e `dominio/` não encontrou as operações nativas proibidas (`append/pop/insert`, `sorted/sort`, `deque`, `heapq`, `queue`, `set`, `dict`) para implementação central. Listas nativas são usadas como vetor fixo, matriz ou baldes; JSON utiliza registros. A inspeção de código e os testes de limite apoiam a verificação.
- A tokenização única de `dominio/texto.py:palavras()` usa letras Unicode, `casefold`, acento preservado e hífen interno. Matrizes reduzem acentos somente na contagem de letras. `testes/test_texto.py`, `test_analise.py` e `test_complementares.py` conferem a regra. Um teste NFC de acento decomposto está ignorado; não anunciar suporte a essa forma no relatório ou na defesa sem corrigir e retestar busca/substituição.
- Os documentos de `exemplos/preparar.py` são fictícios. A recarga do disco confirmou 23/14 palavras, `casa` = 2 no primeiro, união = 21, interseção = 10, Jaccard = 0,4762.
- `CONTRIBUICOES.md` distingue commits dos integrantes, commits do Codex e commits de merge. `git log --format="%h %an %s"` mostra contribuição individual de Guilherme, Letícia e Larissa. Os merges pela conta de Caio e sua direção do trabalho não provam código pessoal escrito por ele. O PDF pede que todos programem e contribuam; Caio precisa registrar uma alteração substantiva própria com sua identidade Git e ser capaz de defendê-la. Não atribuir trabalho do Codex a Caio.

## Pendências por prioridade e passagem

1. **Etapa 10 — Letícia:** atualizar `relatorio/gerar_relatorio.py` e gerar o PDF com a distribuição atual (Caio 1, 8, 9, 12; Larissa 4, 6), as mudanças reais das Etapas 4–9, declaração de IA completa, funções e medições efetivas. Conferir 8–12 páginas, tabelas, gráficos, referências e leitura visual. A versão atual de 05/12 é anterior aos merges.
2. **Caio:** fazer revisão e modificação técnica própria, teste e commit pessoal. Registrar função, arquivo, resultado e SHA reais em `CONTRIBUICOES.md` e no relatório; não transformar commits do assistente em autoria do aluno.
3. **Etapa 11 — Guilherme:** cruzar relatório regenerado com os 15 itens, três especificações de TAD, análise de complexidade e medições, balanceamento BST, estudo ENADE, quatro produtos e declaração completa de IA, incluindo confirmação do uso de IA na Etapa 6. Confirmar com o professor composição de quatro integrantes (o tema no PDF cita cinco) e aceitação da complementar de substituição.
4. **Antes da Etapa 12:** usar a versão final efetiva do código e do relatório para montar a defesa individual; demonstrar o caso NFC apenas se tiver sido corrigido. A Etapa 12 não foi iniciada por esta auditoria.

Comando final desta etapa: `py -V:Astral/CPython3.12.13 -S -m unittest discover -s testes -q`. Resultado: 135 testes executados, 1 ignorado, demais aprovados. A auditoria está concluída como verificação; os itens de entrega acima permanecem abertos para os responsáveis indicados.
