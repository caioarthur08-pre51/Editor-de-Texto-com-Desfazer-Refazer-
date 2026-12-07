# Etapa 6 — Análise de Algoritmos e Benchmark

## 1. Objetivo

A Etapa 6 tem como objetivo analisar e validar o comportamento dos algoritmos de ordenação e busca utilizados no editor de texto, comparando suas complexidades teóricas com os tempos observados experimentalmente.

Foram avaliados cinco algoritmos de ordenação, quatro métodos de busca exata, dois métodos de busca por prefixo e o comportamento de uma árvore binária de busca (BST) diante de diferentes ordens de inserção.

## 2. Ambiente de execução

| Componente | Configuração |
|---|---|
| Sistema operacional | Windows 11 |
| Linguagem | Python 3.13.14 |
| Processador | Intel Core i5-10210U |
| Núcleos físicos | 4 |
| Processadores lógicos | 8 |
| Medição de tempo | `time.perf_counter_ns()` |

Os tempos dos benchmarks são apresentados em milissegundos, exceto no experimento de desbalanceamento da BST, cuja unidade é nanossegundos por busca.

## 3. Algoritmos de ordenação

Foram avaliados:

- **Bubble Sort:** compara elementos adjacentes e realiza trocas quando necessário. Possui melhor caso O(n) na implementação otimizada e casos médio e pior O(n²).
- **Selection Sort:** seleciona o menor elemento restante e o posiciona na posição correta. Possui complexidade O(n²) em todos os casos.
- **Insertion Sort:** insere cada elemento na posição adequada entre os anteriores. Possui melhor caso O(n) e casos médio e pior O(n²).
- **Quick Sort:** utiliza particionamento em três regiões e pivô central, com complexidade média O(n log n) e pior caso O(n²).
- **Merge Sort:** divide o vetor em partes menores e combina os resultados ordenados. Possui complexidade O(n log n) em todos os casos e utiliza memória auxiliar O(n).

### 3.1 Resultados de ordenação

Foram utilizados vetores de 1.000, 10.000 e 50.000 elementos, nos cenários aleatório, ordenado e inverso.

| Tamanho | Cenário | Bubble | Selection | Insertion | Quick | Merge |
|---:|---|---:|---:|---:|---:|---:|
| 1.000 | Aleatória | 283,5802 | 244,1997 | 182,6623 | 9,4565 | 16,0345 |
| 1.000 | Ordenada | 0,5810 | 293,7944 | 1,2009 | 9,7674 | 14,7253 |
| 1.000 | Inversa | 427,8614 | 300,0282 | 813,7082 | 24,6540 | 24,0389 |
| 10.000 | Aleatória | 34.834,1198 | 18.290,4244 | 13.427,5487 | 84,5473 | 128,7952 |
| 10.000 | Ordenada | 4,9257 | 17.649,3272 | 6,8970 | 67,3188 | 127,1300 |
| 10.000 | Inversa | 32.388,3923 | 17.355,8026 | 27.511,6227 | 67,7799 | 111,7980 |
| 50.000 | Aleatória | 873.689,7575 | 693.105,0896 | 486.084,6726 | 619,9659 | 973,6967 |
| 50.000 | Ordenada | 22,8115 | 517.948,0387 | 32,4870 | 444,6112 | 728,7524 |
| 50.000 | Inversa | 846.587,7592 | 446.088,2646 | 733.357,9285 | 499,5942 | 771,9146 |

*Tempos em milissegundos.*

### 3.2 Análise

Os resultados demonstram a diferença de desempenho entre algoritmos quadráticos e algoritmos com complexidade média ou garantida O(n log n).

Quick Sort e Merge Sort apresentaram tempos muito menores nos vetores grandes. Na entrada aleatória de 50.000 elementos, por exemplo, o Quick Sort levou aproximadamente 620 ms, enquanto o Insertion Sort levou aproximadamente 486 segundos.

Bubble Sort e Insertion Sort apresentaram desempenho significativamente melhor quando os dados já estavam ordenados. Isso ocorre porque suas implementações conseguem aproveitar essa condição. O Selection Sort, por sua vez, continua realizando suas comparações mesmo quando a entrada já está ordenada.

Embora o Quick Sort tenha apresentado bons resultados nos cenários medidos, seu pior caso teórico continua sendo O(n²).

## 4. Busca exata

Foram comparados quatro métodos:

- Busca sequencial: O(n).
- Busca binária: O(log n), exigindo dados previamente ordenados pela mesma chave.
- Busca em BST: O(h), em que h representa a altura da árvore.
- Busca em tabela hash: O(1) médio, sujeita a colisões e às características da função de dispersão.

O benchmark realizou 200 consultas por tamanho, sendo 100 correspondentes a documentos existentes e 100 a documentos ausentes.

### 4.1 Resultados

| Tamanho | Sequencial (ms) | Binária (ms) | BST (ms) | Hash (ms) |
|---:|---:|---:|---:|---:|
| 1.000 | 27,6195 | 0,7740 | 0,3215 | 0,5277 |
| 10.000 | 334,8333 | 1,0717 | 0,4783 | 0,8919 |
| 50.000 | 2.720,9116 | 1,4010 | 0,6509 | 0,8256 |

### 4.2 Análise

A busca sequencial apresentou crescimento expressivo conforme o catálogo aumentou, pois pode precisar percorrer grande parte dos registros.

A busca binária, a BST e a hash apresentaram tempos menores. A BST foi a mais rápida nos três tamanhos avaliados, mas esse resultado representa apenas as condições deste experimento e não estabelece uma superioridade universal sobre os outros métodos.

A preparação das estruturas e a ordenação necessária para a busca binária foram realizadas antes da medição das consultas. Portanto, os tempos apresentados representam a execução das buscas, não o custo total de preparação e consulta.

## 5. Busca por prefixo

Foram comparados dois métodos de autocompletar:

- BST: utiliza a organização das chaves na árvore para percorrer os resultados correspondentes ao prefixo.
- Hash: percorre as chaves da tabela e verifica quais começam com o prefixo informado.

Foram utilizados três prefixos, cada um repetido dez vezes, totalizando 30 consultas por método.

### 5.1 Resultados

| Tamanho | Método | Correspondências | Tempo (ms) |
|---:|---|---:|---:|
| 1.000 | BST | 10.000 | 12,8391 |
| 1.000 | Hash | 10.000 | 5,9197 |
| 10.000 | BST | 20.000 | 19,7615 |
| 10.000 | Hash | 20.000 | 68,5154 |
| 50.000 | BST | 20.000 | 22,8811 |
| 50.000 | Hash | 20.000 | 397,6262 |

### 5.2 Análise

A tabela hash oferece eficiência para consultas de chaves exatas, mas não mantém as chaves organizadas para consultas por prefixo. Na implementação avaliada, é necessário percorrer as chaves e verificar individualmente cada prefixo.

A BST aproveita a organização de suas chaves para realizar a busca por prefixo. Nos conjuntos maiores, apresentou tempos menores que a varredura da hash.

O experimento demonstra que uma estrutura eficiente para busca exata não é necessariamente a melhor escolha para busca por prefixo.

## 6. Desbalanceamento da BST

Foi analisado o comportamento da árvore binária de busca com inserções ordenadas e aleatórias.

### 6.1 Resultados

| Tamanho | Cenário | Altura | Tempo por busca (ns) |
|---:|---|---:|---:|
| 1.000 | Ordenada | 1.000 | 94.426,2 |
| 1.000 | Aleatória | 22 | 541,2 |
| 3.000 | Ordenada | 3.000 | 296.404,0 |
| 3.000 | Aleatória | 26 | 721,2 |
| 5.000 | Ordenada | 5.000 | 505.983,8 |
| 5.000 | Aleatória | 30 | 918,2 |

### 6.2 Análise

Quando os elementos são inseridos em ordem crescente, a BST pode se tornar degenerada, assumindo comportamento semelhante ao de uma lista encadeada. Nesse caso, sua altura chega a n e as buscas podem apresentar complexidade O(n).

Na inserção aleatória, a árvore apresentou alturas muito menores, resultando em tempos de busca significativamente inferiores.

Os resultados demonstram que uma BST comum não garante O(log n) em todas as situações. Estruturas autoequilibradas, como AVL e Red-Black Tree, são alternativas para controlar esse problema.

## 7. Aplicação no menu do sistema

A opção 24 do menu permite ordenar os documentos por título ou número de palavras.

O usuário escolhe o critério de ordenação:

- `titulo`: utiliza `d.titulo.casefold()` como chave.
- `palavras`: utiliza `d.numero_palavras` como chave.

Em seguida, o sistema percorre os cinco algoritmos de ordenação. Para cada algoritmo, cria uma cópia dos registros do catálogo, executa a ordenação e apresenta os resultados.

A utilização de cópias preserva a ordem original dos documentos no catálogo.

## 8. Testes automatizados

Foi adicionado o teste `test_cinco_ordenacoes_com_documentos` em `testes/test_algoritmos.py`.

O teste cria documentos com títulos e quantidades de palavras diferentes e verifica se os cinco algoritmos conseguem ordená-los corretamente pelos dois critérios.

Comando utilizado:

`python -m unittest discover -s testes -v`

**Resultado:** 63 testes executados e aprovados.

## 9. Metodologia e limitações

Para reproduzir o benchmark completo a partir da raiz do repositório, execute `python -m benchmark.benchmark --pasta benchmark/resultados`. O modo `--rapido` serve para verificar o fluxo e não substitui as medições com 1.000, 10.000 e 50.000 registros.

Os vetores aleatórios são embaralhados com `random.Random(2026)`. Cada algoritmo recebe uma cópia da mesma entrada em cada combinação; o programa confere o resultado das ordenações e os 100 acertos entre 200 consultas por método de busca exata.

Os tempos foram medidos com `time.perf_counter_ns()`, um contador de alta resolução.

Na ordenação, a cópia do vetor foi realizada antes do início da medição. Na busca exata, as estruturas e a ordenação necessária para a busca binária também foram preparadas antes das consultas cronometradas.

Na busca por prefixo, cada método executou 30 consultas. No experimento de desbalanceamento, foram realizadas 500 buscas para calcular o tempo médio por busca.

As medições representam uma execução por combinação de algoritmo, tamanho e cenário. Não foram calculados desvio-padrão ou intervalos de confiança. Os resultados também podem variar conforme o hardware, a carga do sistema e as condições de execução.

Assim, os dados devem ser interpretados como resultados experimentais do ambiente registrado, e não como tempos universais.

## 10. Arquivos de evidência

Os resultados estão armazenados em `benchmark/resultados/`:

- `ordenacao.csv`
- `busca.csv`
- `prefixo.csv`
- `bst_desbalanceamento.csv`
- `ordenacao.png`
- `busca.png`

Os arquivos CSV contêm os registros numéricos utilizados na análise, enquanto os gráficos permitem visualizar as diferenças de desempenho entre os métodos avaliados.

## 11. Conclusão

A Etapa 6 permitiu comparar o comportamento prático dos algoritmos de ordenação e busca, relacionando os tempos medidos às suas complexidades teóricas.

Os experimentos demonstraram que a escolha de uma estrutura ou algoritmo deve considerar o tipo de operação realizada, o tamanho da entrada e as características dos dados.

Os algoritmos O(n log n) apresentaram vantagem expressiva na ordenação de grandes vetores. Para busca exata, BST e hash apresentaram tempos reduzidos no experimento. Para busca por prefixo, a organização da BST foi vantajosa nos conjuntos maiores. O teste de desbalanceamento demonstrou a importância da ordem de inserção para o desempenho de uma árvore binária de busca comum.

Com os testes automatizados aprovados e os resultados experimentais registrados, a etapa apresenta evidências funcionais e quantitativas da implementação dos algoritmos no projeto.
