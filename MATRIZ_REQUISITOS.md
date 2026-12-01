# Etapa 1 — requisitos, arquitetura e evidências

Fonte: `../Trabalho Final - Estrutura de Dados.pdf`, seções 3–7 (núcleo nas páginas 3–4, tema do editor nas páginas 6–7 e entregas nas páginas 11–12). Este documento registra o que foi **observado** na implementação inicial; presença de uma função ou teste verde não substitui a revisão de cada integrante nem a defesa.

## Linha de base verificada

- Repositório: `https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-`; branch local `codex/implementacao-inicial`, acompanhando `origin/codex/implementacao-inicial`.
- Revisão auditada antes das alterações desta etapa: `e22d8dc92e102e15d3020559591035c26921f73d`.
- Ambiente observado: Python 3.14.3. Comando `python -m unittest discover -s testes -v`: **21 testes, OK** na revisão inicial; **22 testes, OK** após acrescentar `testes/test_catalogo.py` nesta etapa.
- Estrutura encontrada: `main.py`, `tads/`, `algoritmos/`, `dominio/`, `benchmark/`, `testes/`, `relatorio/`, `exemplos/` e `README.md`. `main.py` apenas chama `dominio.console.executar`.
- Artefatos presentes: `benchmark/resultados/ordenacao.csv` com 45 medições, `busca.csv` com 12, `prefixo.csv` com 6, `bst_desbalanceamento.csv` com 6 e relatório PDF com 9 páginas. O conteúdo e a reprodutibilidade do benchmark completo permanecem para as etapas 6 e 10; a contagem de linhas não valida as medições.
- A varredura textual de `tads/`, `algoritmos/` e `dominio/` não encontrou `list.append/pop/insert`, `deque`, `heapq`, `queue`, `set`, `dict`, `sorted` ou `list.sort` usados para implementar as estruturas centrais. Esta verificação estática não substitui a inspeção de código e a execução.

## Matriz dos 15 itens do núcleo

As referências a testes são nomes de métodos em `testes/`. “Presente” significa que a função foi localizada no código; a coluna final distingue a prova já executada das verificações ainda necessárias. O relatório atual também contém uma tabela de mapeamento dos 15 itens em `relatorio/gerar_relatorio.py`.

| Item | Requisito aplicado ao editor | Módulo e função concretos | Teste ou demonstração e limite da prova |
| --- | --- | --- | --- |
| 1.1 | TADs, camadas e contratos | `tads/lista_dupla.py:ListaDupla.inserir/remover`; `dominio/editor.py:Editor.inserir_linha`; `tads/erros.py:PrecondicaoErro` | `TestListaDupla.test_cursor_bidirecional_e_extremos` e `TestEditor.test_undo_redo_e_cursor` passaram. Revisar docstrings de **todas** as interfaces públicas na etapa de cada TAD; alguns métodos auxiliares/consultas ainda não descrevem pré e pós-condições. |
| 1.2 | Vetor, matriz, registros e referências entre nós | `dominio/texto.py:matriz_letras`; `tads/lista_dupla.py:NoDuplo, ListaDupla.inserir/remover` | `TestEditor.test_analise_e_grafo` verifica a matriz de 26 colunas; `TestListaDupla.test_cursor_bidirecional_e_extremos` verifica os extremos. No menu 20, mostrar uma matriz linha × letra. |
| 1.3 | Módulos, funções coesas e ausência de estado global de negócio | `main.py`; `dominio/console.py:executar`; `dominio/editor.py:Editor` | Inspeção de `main.py` e da separação `tads/` × `dominio/`; executar `python main.py` em pasta de dados isolada na etapa 8. |
| 1.4 | Cadastro de documentos em vetor de registros com CRUD | `dominio/catalogo.py:Documento, Catalogo.criar/listar/alterar/excluir` | `TestCatalogo.test_criar_listar_alterar_excluir_e_limite` cobre CRUD e capacidade; menus 1–4 mostram o cadastro em console. |
| 1.5 | Lista estática com capacidade e tamanho lógico | `tads/lista_estatica.py:ListaEstatica.inserir/remover/atualizar/consultar`; `dominio/editor.py:Editor.copiar_linha` | `TestListaEstatica.test_capacidade_e_operacoes` e `TestEditor.test_clipboard_e_substituicao`; no menu 11/12, o sexto recorte/cópia expulsa o mais antigo. |
| 2.1 | Nós e inserção inicial/final da lista simples | `tads/lista_encadeada.py:No, ListaEncadeada.inserir_inicio/inserir_fim`; `dominio/texto.py:palavras` | `TestListaSimples.test_inicio_meio_fim_e_remocao` passou; menu 18 usa a lista de palavras por linha. |
| 2.2 | Inserção no meio, remoção, busca e percurso dinâmico | `tads/lista_encadeada.py:ListaEncadeada.inserir/remover/buscar/__iter__` | O mesmo teste cobre início, meio, fim e remoção; `Editor.localizar` percorre as palavras. O PDF reúne 2.1 e 2.2 na mesma linha, mas a matriz os separa para completar 15 itens. |
| 2.3 | Lista dupla e cursor bidirecional | `tads/lista_dupla.py:ListaDupla.subir/descer/iterar_reverso`; `dominio/editor.py:Editor.mover_cursor` | `TestListaDupla.test_cursor_bidirecional_e_extremos` e `TestEditor.test_undo_redo_e_cursor`; menus 9–10. |
| 2.4 | Pilhas próprias para undo/redo e fila própria para macros | `tads/pilha.py:Pilha.empilhar/desempilhar`; `tads/fila.py:Fila.enfileirar/desenfileirar`; `dominio/editor.py:Editor.desfazer/refazer/executar_macro` | `TestPilhaFila.test_lifo_fifo_vazias` e `TestEditor.test_macro_atomica_falha_e_undo`; menus 14–17. |
| 2.5 | BST completa e grafo com BFS/DFS | `tads/arvore_bst.py:ArvoreBST.inserir/buscar/remover/em_ordem/pre_ordem/pos_ordem`; `tads/grafo.py:Grafo.adicionar_aresta/bfs/dfs` | `TestBST.test_percursos_remocao_e_prefixo` e `TestGrafo.test_bfs_dfs_e_duplicata`; menus 22–23. A demonstração deve mostrar também os três percursos, que não aparecem todos no menu. |
| 3.1 | Três ordenações simples em dois campos de registros | `algoritmos/ordenacao.py:bubblesort/selectionsort/insertionsort`; `dominio/console.py:executar` (opção 24) | `TestAlgoritmos.test_cinco_ordenacoes_e_dois_campos`; menu 24 ordena `Documento` por título e número de palavras. |
| 3.2 | Quick, Merge e benchmark 5 × 3 × 3 | `algoritmos/ordenacao.py:quicksort/mergesort`; `benchmark/benchmark.py:medir_ordenacao/gerar_graficos` | `ordenacao.csv` tem 45 linhas de dados e `ordenacao.png` está presente; executar novamente o modo completo e interpretar tempos na etapa 6. O modo `--rapido` não atende ao PDF. |
| 3.3 | Busca sequencial/binária e hash própria com colisões; quatro buscas medidas | `algoritmos/busca.py:sequencial/binaria`; `tads/tabela_hash.py:TabelaHash.dispersao/definir`; `benchmark/benchmark.py:medir_busca` | `TestAlgoritmos.test_busca_ausente_presente`, `TestHashConjunto.test_colisao_remocao_e_redimensionamento`; `busca.csv` tem 12 linhas; menu 25 mostra busca no cadastro. |
| 3.4 | Conjunto completo e desbalanceamento BST | `tads/conjunto.py:Conjunto.inserir/remover/pertence/uniao/intersecao/diferenca`; `tads/arvore_bst.py:ArvoreBST.altura`; `benchmark/benchmark.py:medir_desbalanceamento` | `TestHashConjunto.test_algebra_de_conjuntos` e `TestBST.test_insercao_ordenada_degrada_altura`; `bst_desbalanceamento.csv` tem 6 linhas. Interpretar altura/tempo medidos na etapa 6/10. AVL é bônus não escolhido. |
| 3.5 | Bag-of-words, Jaccard e caso ENADE do editor | `dominio/analise.py:bag_of_words/vocabulario/comparar`; `relatorio/gerar_relatorio.py` (seção 7) | `TestEditor.test_analise_e_grafo` e `test_exemplo_ficticio_do_relatorio`; menu 21. Revisar a justificativa do caso de 1 milhão de termos na etapa 10/11. |

## Decisões de arquitetura fixadas para revisão

| ID | Decisão observada | Justificativa e efeito nos testes |
| --- | --- | --- |
| D01 | Console e edição por **linha inteira**; cursor é referência de nó da lista dupla. | É o nível de edição exigido pelo tema; `test_undo_redo_e_cursor` e `test_cursor_bidirecional_e_extremos` cobrem navegação e mutações. |
| D02 | Cadastro de até 100 `Documento` em `ListaEstatica`; clipboard é outra lista estática de 5 itens, descartando o mais antigo quando cheio. | Atende 1.4/1.5 e o tema; `test_criar_listar_alterar_excluir_e_limite` e `test_clipboard_e_substituicao` cobrem limites. IDs não são reutilizados após exclusão/recarga. |
| D03 | Duas pilhas por documento guardam alterações; nova edição limpa redo. A fila por documento executa macros FIFO como **um lote** de undo; falha de pré-condição reverte tudo e esvazia a fila. | Atende 2.4; `test_macro_atomica_falha_e_undo` verifica sucesso, reversão e falha. Movimentar cursor e copiar não entram no histórico; recortar entra por remover a linha. |
| D04 | `palavras` aplica `casefold`, conserva acentos e hífen interno, ignora números/pontuação; a mesma tokenização sustenta busca, contagem, Conjunto e Jaccard. | Evita contagens incompatíveis; `test_analise_e_grafo` e `test_substituicao_respeita_palavra_composta` exercitam a regra. `Casa` = `casa`, mas `árvore` ≠ `arvore`. |
| D05 | Matriz de letras é linha × 26 letras básicas; somente nessa estatística acentos se juntam à letra base. | Atende 1.2; `test_analise_e_grafo` verifica posição de `a`. |
| D06 | Grafo não dirigido liga todas as palavras **distintas da mesma linha**, com BFS e DFS a partir de termo existente. | Segue a regra explícita do tema; `test_analise_e_grafo` e `test_bfs_dfs_e_duplicata`. Linhas longas podem gerar muitas arestas. |
| D07 | BST e hash próprias compartilham vocabulário fictício inicial + documento; índices são reconstruídos após revisão do texto. BST oferece prefixo em ordem; hash varre chaves para prefixo e atende busca/contagem exata. | Atende 2.5/3.3; `test_dicionario_cache_invalida_em_edicao_e_undo`; benchmark de prefixo deve comparar consultas equivalentes. |
| D08 | Bag-of-words usa hash; vocabulário único usa `Conjunto`; Jaccard = interseção/união e vale 1 para dois documentos vazios. | Atende 3.4/3.5; `test_jaccard_de_dois_vazios` e `test_exemplo_ficticio_do_relatorio`. |
| D09 | Duas complementares voluntárias: localizar/substituir com contagem e histórico persistente de versões salvas. | O PDF manda grupos de quatro escolherem uma; a equipe escolheu entregar duas. `test_clipboard_e_substituicao` e `test_persistencia_e_versoes` demonstram a implementação inicial. Validar com o professor se a substituição com contagem é aceita como complementar distinta do núcleo. |
| D10 | Texto é salvo em `.txt`, metadados em JSON e versões em arquivos; dados de demonstração são fictícios. | O PDF exige repositório/README e histórico de versões foi escolhido. `test_persistencia_e_versoes` e `test_exemplo_ficticio_do_relatorio` cobrem o fluxo. |

## Coordenação e pendências que não devem virar afirmações de conclusão

1. **Equipe:** Caio Rocha (coordenador), Guilherme Almeida, Letícia Costa e Larissa Costa. A distribuição válida é a que está **atualmente no Notion**, confirmada pelo usuário, e foi transcrita para `PLANO_ETAPAS.md`. Ela não segue a antiga rotação automática. O PDF lista cinco integrantes para o Grupo 2; o professor precisa confirmar a composição de quatro. O núcleo de 15 itens permanece igual.
2. **Cronograma:** o PDF fixa entrega final em 09/12/2026 às 23h59 e defesa em 09/12/2026. Datas das três entregas parciais dependem de aula/AVA; os marcos do plano são internos, não prazos oficiais. Acesso ao AVA não foi disponibilizado nesta auditoria.
3. **Autoria:** até a revisão auditada, o histórico mostra um commit inicial da conta `caioarthur08-pre51` e dois commits de `Codex (assistente de IA)`; não demonstra contribuições próprias dos quatro integrantes. Não criar commits em nome de estudantes. Preencher `CONTRIBUICOES.md` somente com trabalho feito e commits pessoais reais.
4. **Validação restante:** o teste automático cobre funções representativas, mas contratos públicos dos TADs, fluxo completo do console, interpretação dos benchmarks, relatório e estudo ENADE exigem revisão nas etapas seguintes. O relatório atual é um artefato inicial, não a entrega aceita.

## Passagem para a etapa 2

Guilherme deve começar por `tads/lista_estatica.py`, `lista_encadeada.py`, `lista_dupla.py`, `pilha.py`, `fila.py` e `dominio/catalogo.py`, usando as linhas 1.1, 1.4, 1.5 e 2.1–2.4 acima. Verificar contratos de cada operação pública, extremos da lista e capacidade, e registrar mudanças efetivas com teste e commit próprio. Nenhum cargo ou atribuição do plano substitui essa evidência.
