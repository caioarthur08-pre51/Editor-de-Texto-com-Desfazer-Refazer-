# Repertório individual para estudar o projeto real

Este guia indica o que cada integrante precisa conseguir **explicar e demonstrar no código atual**. Ele não é o roteiro nem o prompt da defesa oral. Esses dois só devem ser produzidos após a revisão das contribuições individuais, os benchmarks completos e o relatório final.

## Executar sem ajuda

Cada pessoa deve conseguir criar dois documentos fictícios, inserir/alterar/apagar linhas, mover o cursor, executar uma macro, provocar uma falha transacional, desfazer/refazer, localizar/substituir, salvar/restaurar uma versão e mostrar estatísticas, conjuntos, Jaccard, grafo e dicionário. Também deve saber rodar testes, benchmark e gerador de relatório pelos comandos do README.

## Estruturas e decisões que devem ser dominadas

| Tema | Onde estudar | Explicação que deve ser demonstrável |
|---|---|
| TADs e camadas | `tads/`, `dominio/editor.py`, `main.py` | Interface, estado, pré e pós-condições; por que a lógica de edição não fica dentro dos nós. |
| Vetor e cadastro | `tads/lista_estatica.py`, `dominio/catalogo.py` | Capacidade fixa, tamanho lógico, deslocamento em inserir/remover, IDs persistentes e custo O(n). |
| Matriz | `dominio/texto.py:matriz_letras` | Significado de linha × coluna; como acentos são dobrados só nessa estatística. |
| Lista simples | `tads/lista_encadeada.py`, `dominio/texto.py:palavras` | Referência `proximo`; inserir no meio sem perder o restante; busca e substituição usando palavras da linha. |
| Lista dupla e cursor | `tads/lista_dupla.py` | Invariantes `anterior/proximo`, movimentos O(1), comportamento ao remover a primeira, última ou única linha. |
| Pilhas e fila | `tads/pilha.py`, `tads/fila.py`, `dominio/editor.py` | LIFO no undo/redo, FIFO na macro, inversão de ações no rollback, limpeza de redo após nova edição. |
| BST | `tads/arvore_bst.py` | Inserção, busca, remoção com dois filhos e sucessor; três percursos; altura; faixa de prefixo. |
| Hash | `tads/tabela_hash.py` | Polinômio 31, índice, colisão em cadeia e redimensionamento ao superar carga 0,75. Mostrar `primeira_colisao()` no console. |
| Grafo | `tads/grafo.py`, `dominio/analise.py:grafo_coocorrencia` | Lista de adjacência, aresta entre palavras na mesma linha, diferenças entre BFS e DFS e custo O(V+E). |
| Conjunto e Jaccard | `tads/conjunto.py`, `dominio/analise.py:comparar` | Inserir/remover/pertence/união/interseção/diferença; fórmula de Jaccard e convenção para dois textos vazios. |
| Ordenação e busca | `algoritmos/`, `benchmark/benchmark.py` | Cinco algoritmos, custos e estabilidade quando cabível; pré-condição da busca binária; como foram feitas as comparações justas. |
| IA/CD | `dominio/analise.py:bag_of_words` | Hash palavra → contagem, vocabulário sem repetição, exemplo fictício 10/21 = 0,4762. |
| Complementares | `dominio/editor.py:substituir_todas`, `dominio/persistencia.py` | Contagem por palavra inteira, undo único; versão salva em `.txt` e restauração reversível. |

## Perguntas práticas para todos

1. Escolha um TAD e mostre no código uma pré-condição que gera `PrecondicaoErro`. Mostre o teste correspondente.
2. Em `ListaEncadeada.inserir`, por que o novo nó precisa apontar para o antigo próximo antes de a cadeia passar a apontar para o novo nó?
3. Em `ListaDupla.remover`, quais referências mudam ao retirar primeiro, último e único nó? Onde o cursor termina?
4. O que acontece com as pilhas quando uma nova edição é feita depois de um undo? Por que mover o cursor não entra no histórico?
5. Execute uma macro com falha no terceiro comando. Mostre por que as alterações anteriores são revertidas.
6. Mostre uma colisão real da hash e explique como duas chaves continuam acessíveis no mesmo balde.
7. Remova a raiz de uma BST com dois filhos e explique o sucessor em ordem. Mostre em/pré/pós-ordem.
8. Por que uma BST inserida em ordem alfabética se desbalanceia? Mostre **os valores reais** de altura e tempo no CSV final.
9. Por que a hash é adequada para contagem e busca exata, mas não oferece prefixos ordenados diretamente?
10. Por que Quick pode não piorar na entrada ordenada **nesta implementação**? Identifique pivô central e partição em três vias.
11. Quais dados entram nos tempos de busca do benchmark e quais custos de preparação ficam fora? O que muda ao incluir construção dos índices?
12. Explique `bag_of_words`, união, interseção e Jaccard nos dois documentos fictícios; recalcule 10/21 sem consultar a saída.
13. Faça uma alteração pequena ao vivo (por exemplo, capacidade do clipboard ou regra de uma macro), execute o teste pertinente e explique o efeito na complexidade ou invariantes.

## Preparação final, sem criar a defesa ainda

Após a revisão efetiva de todos, conferir `CONTRIBUICOES.md`, `PLANO_ETAPAS.md`, os 21 testes atuais, os CSVs completos e o PDF. Cada integrante deve dominar **todo o código**, ainda que haja responsabilidades por etapa. O roteiro e o prompt da defesa serão escritos apenas com a revisão final e as medições observadas.
