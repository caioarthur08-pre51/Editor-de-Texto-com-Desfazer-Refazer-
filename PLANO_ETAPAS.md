# Etapas e responsáveis planejados

A distribuição abaixo reproduz as páginas **atuais do Notion**, confirmadas pelo coordenador em 30/11/2026. Ela substitui a rotação automática usada no rascunho inicial. A etapa é definida primeiro; o título resume a responsabilidade resultante. O plano **não é registro de autoria**. Contribuições efetivas serão comprovadas por commits pessoais e pela defesa. A matriz de funções, testes e decisões da Etapa 1 está em [`MATRIZ_REQUISITOS.md`](MATRIZ_REQUISITOS.md).

**Coordenador designado:** Caio Rocha.

A equipe confirmou quatro integrantes. O enunciado pede uma complementar para grupos de quatro; por escolha da equipe, serão implementadas duas: localizar/substituir com contagem e histórico de versões salvas.

O enunciado informa entrega em **09/12/2026 às 23h59** e defesa no mesmo dia. Como as datas das três etapas parciais não foram informadas, a equipe pode usar os seguintes marcos internos: etapas 1–4 até 02/12; etapas 5–8 até 05/12; benchmark completo e etapas 9–11 até 08/12; etapa 12 após o aceite técnico e antes da defesa. Ajustar aos avisos do professor no AVA.

| Etapa | Responsável | Trabalho e evidência de conclusão | Título derivado do trabalho |
|---|---|---|---|
| 1 | Caio Rocha | Consolidar o PDF, decidir comportamento do editor, manter rastreabilidade dos 15 itens, organizar Git e módulos. Evidência: requisitos registrados e estrutura revisada. | Coordenação de requisitos e arquitetura |
| 2 | Guilherme Almeida | Revisar e evoluir cadastro em vetor, lista estática, listas simples/dupla, pilha e fila; validar pré e pós-condições. Evidência: operações e testes de borda. | Estruturas lineares e cadastro |
| 3 | Guilherme Almeida | Revisar e evoluir BST, tabela hash, Conjunto, autocompletar e corretor. Evidência: buscas, percursos, colisões e operações de conjunto demonstráveis. | Indexação e vocabulário |
| 4 | Larissa Costa | Revisar e evoluir matriz, grafo de coocorrência, BFS/DFS, bag-of-words e Jaccard. Evidência: dois documentos fictícios comparados e navegação no grafo. | Análise textual e grafo |
| 5 | Letícia Costa | Integrar edição por linha, cursor, pilhas de undo/redo e macros em fila. Evidência: cenário de demonstração e reversão de lote falho. | Fluxo de edição e histórico de ações |
| 6 | Larissa Costa | Revisar as cinco ordenações, duas buscas e seus usos no cadastro; executar e conferir os benchmarks. Evidência: CSVs, gráficos e conferência de resultados. | Algoritmos e desempenho |
| 7 | Guilherme Almeida | Revisar as duas complementares: substituir com contagem e histórico de versões salvas. Evidência: comandos, persistência e testes de restauração. | Funcionalidades complementares |
| 8 | Caio Rocha | Integrar fluxos de console, ampliar testes e conferir README em ambiente limpo. Evidência: execução reproduzível e testes verdes. | Integração e qualidade |
| 9 | Caio Rocha | Auditar os 15 itens, regras de uso da linguagem, exemplos fictícios, commits reais e lacunas antes do relatório. Evidência: checklist de conformidade. | Auditoria técnica da entrega |
| 10 | Letícia Costa | Redigir relatório de 8 a 12 páginas com funções reais, três TADs especificados, complexidades e resultados medidos. Evidência: PDF revisado. | Redação e análise técnica |
| 11 | Guilherme Almeida | Conferir estudo ENADE, balanceamento da BST, declaração de IA, divisão efetiva de tarefas e os quatro produtos finais. Evidência: revisão cruzada do PDF e repositório. | Revisão final e conformidade |
| 12 | Caio Rocha | Só após o aceite técnico, preparar roteiro de 20 min e simulado individual baseado em código, relatório e medições reais. Evidência: todos demonstram e explicam o projeto. | Preparação da defesa oral |

## Títulos consolidados após a distribuição

- **Caio Rocha — Coordenação técnica, integração e defesa:** etapas 1, 8, 9 e 12 reúnem requisitos, integração, auditoria da entrega e preparação da defesa depois do aceite.
- **Guilherme Almeida — Estruturas e conformidade funcional:** etapas 2, 3, 7 e 11 reúnem TADs lineares, índices, complementares e revisão final.
- **Letícia Costa — Fluxo de edição e documentação:** etapas 5 e 10 reúnem histórico de ações e relatório técnico.
- **Larissa Costa — Análise de dados e desempenho:** etapas 4 e 6 reúnem grafo, IA/CD e benchmark.

## Portão para preparar a defesa

A defesa não deve ser escrita a partir de funcionalidades planejadas. Antes de criar o prompt final, confirmar: código integrado; dois complementares demonstráveis; testes passando; benchmark completo com 1.000/10.000/50.000 e três cenários; comparação das quatro buscas; relatório final de 8 a 12 páginas; README reproduzido; contribuição real de cada pessoa verificada no Git. O prompt futuro deverá citar arquivos, funções e números observados, distribuir 5 minutos de demo, 7 de técnica e 8 de arguição, e incluir perguntas de modificação ao vivo.
