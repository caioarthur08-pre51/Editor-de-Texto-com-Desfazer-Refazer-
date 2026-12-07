# Etapa 4 — Análise textual e grafo: registro de evidências

Responsável: Larissa Costa · Branch: `etapa4-analise-textual`

**Uso de IA:** o Claude (Anthropic) foi usado para sugerir a estrutura dos testes e redigir o rascunho do registro. Os testes foram executados e validados por Larissa Costa, e o cálculo manual do Jaccard e os percursos BFS/DFS foram conferidos com a saída real do código.

---

## 1. Commits próprios

| Arquivo | Passo | Mensagem do commit | Hash |
|---|---|---|---|
| `testes/test_texto.py` | 1 e 2 | `test: tokenização e matriz_letras` | `faac8c5` |
| `testes/test_grafo.py` | 3 | `test: grafo, BFS/DFS e origem inexistente` | `85338c4` |
| `testes/test_analise.py` | 4 | `test: bag-of-words, conjuntos e Jaccard` | `9b11c46` |
| `testes/test_exemplo_preparar.py` | 5 | `test: valores do exemplo fictício` | `75d9608` |
| `testes/test_busca.py` | critério 1 | `test: busca segue a tokenização` | `e73be4e` |
| `percursos_exemplo.py` | evidência BFS/DFS | `docs: script dos percursos BFS/DFS` | `4d3b030` |
| `etapa4_registro.md` | registro | `docs: registro da etapa 4` | este commit |

Revisão sem alteração: `testes/test_editor.py` foi lido e está conforme com as regras desta etapa.

---

## 2. Teste com dois documentos fictícios

**Documento 1 — "Jardim de Palavras"** (texto final, depois da macro `alterar`):

1. `A casa azul guarda uma árvore e uma história.` → 9 palavras
2. `A árvore cresce perto da casa.` → 6 palavras
3. `O texto reúne palavras e ideias no jardim.` → 8 palavras

Total: **23 palavras**; `casa` aparece **2** vezes.

**Documento 2 — "Cidade de Ideias"**:

1. `A cidade reúne ideias, ciência e texto.` → 7 palavras
2. `Uma casa perto da cidade guarda memória.` → 7 palavras

Total: **14 palavras**.

Execução: `python -m unittest discover -s testes -v`

Resultado da revisão isolada da Etapa 4: 99 testes executados, 98 aprovados e 1 ignorado (`OK (skipped=1)`). O teste ignorado é o de acento decomposto (NFC), mantido desativado de propósito.

---

## 3. Percurso BFS e DFS

### 3.1 Grafo manual (o mesmo de `testes/test_grafo.py`)

```
a — b — d
|
c — e
```

Arestas inseridas nesta ordem: a-b, a-c, b-d, c-e. A lista de adjacência insere na cabeça, então os vizinhos ficam:

| Vértice | Vizinhos (ordem de leitura) |
|---|---|
| a | c, b |
| b | d, a |
| c | e, a |
| d | b |
| e | c |

**BFS a partir de `a`** (fila): visita a, enfileira c e b; visita c (enfileira e); visita b (enfileira d); visita e; visita d.
Percurso: **a, c, b, e, d**

**DFS a partir de `a`** (pilha): visita a e empilha c, b; desempilha b, visita e empilha d, a; a já foi visitado; visita d; depois c; por fim e.
Percurso: **a, b, d, c, e**

Saída real do `percursos_exemplo.py`: BFS `['a', 'c', 'b', 'e', 'd']` e DFS `['a', 'b', 'd', 'c', 'e']`, iguais ao cálculo manual.

Origem inexistente (`bfs("zebra")` ou `dfs("zebra")`): lança `PrecondicaoErro` ao iterar, porque são geradores.

### 3.2 Coocorrência do documento 1

Contagem manual: 18 vértices e 68 arestas (linha 1: C(8,2) = 28; linha 2: C(6,2) = 15, das quais 3 já existiam, logo 12 novas; linha 3: C(8,2) = 28). Total: 28 + 12 + 28 = 68.

Saída real: **18 vértices | 68 arestas** (confere).

```
BFS(casa): ['casa', 'perto', 'da', 'cresce', 'a', 'e', 'história', 'guarda', 'uma', 'árvore', 'azul', 'texto', 'jardim', 'reúne', 'o', 'ideias', 'palavras', 'no']
DFS(casa): ['casa', 'azul', 'árvore', 'uma', 'guarda', 'história', 'a', 'e', 'no', 'palavras', 'reúne', 'ideias', 'o', 'texto', 'jardim', 'cresce', 'da', 'perto']
```

Leitura do BFS: depois de `casa` vêm as 10 palavras que aparecem na mesma linha que ela; a linha 3 só é alcançada pela palavra `e`, que aparece nas linhas 1 e 3 e faz a ponte.

---

## 4. Cálculo manual do Jaccard

**Vocabulário do documento 1 (18 palavras únicas):**
a, casa, azul, guarda, uma, árvore, e, história, cresce, perto, da, o, texto, reúne, palavras, ideias, no, jardim

**Vocabulário do documento 2 (13 palavras únicas):**
a, cidade, reúne, ideias, ciência, e, texto, uma, casa, perto, da, guarda, memória

| Conjunto | Palavras | Tamanho |
|---|---|---|
| Interseção A ∩ B | a, casa, guarda, uma, e, perto, da, texto, reúne, ideias | **10** |
| Só em A (A \ B) | azul, árvore, história, cresce, o, palavras, no, jardim | 8 |
| Só em B (B \ A) | cidade, ciência, memória | 3 |
| União A ∪ B | 10 + 8 + 3 | **21** |

Conferência: |A| = 10 + 8 = 18 ✔ · |B| = 10 + 3 = 13 ✔ · |A ∪ B| = 18 + 13 − 10 = 21 ✔

**Jaccard = |A ∩ B| / |A ∪ B| = 10 / 21 = 0,476190… ≈ 0,4762**

Convenções: dois vocabulários vazios → 1,0 · um vazio e outro não → 0,0 · a diferença registrada é A \ B.

---

## 5. Regras textuais para integração (entrega ao Caio)

1. **Palavra** é uma sequência de letras Unicode. Hífen ASCII entre letras mantém uma só palavra (`guarda-chuva`). Números, `_` e pontuação separam e não viram palavra (`abc123def` → `abc`, `def`; `casa2` → `casa`).
2. **Caixa:** compara com `casefold`, então `Casa` = `casa`.
3. **Acentos** são preservados: `arvore` ≠ `árvore`, em frequência, vocabulário, grafo, Jaccard e busca.
4. **Dobra de acento só em `matriz_letras`** (NFD, colunas a–z): uma linha da matriz por linha do documento, 26 colunas, linha vazia = 26 zeros.
5. **Fonte única:** toda estatística, busca e comparação usa `palavras()` de `dominio/texto.py`. Não criar tokenização própria no fluxo de edição.
6. **Leitura:** as funções de `dominio/analise.py` leem só `documento.linhas`, então podem ser chamadas depois de qualquer edição, desfazer ou refazer. Só `construir_dicionario` usa cache, invalidado por `documento.revisao`.
7. **Grafo de coocorrência:** um vértice por palavra do vocabulário; palavras distintas da mesma linha recebem aresta bidirecional única, sem laço. Palavra que aparece sozinha numa linha vira vértice isolado.
8. **BFS e DFS são geradores:** use `list(g.bfs(origem))`. Origem inexistente lança `PrecondicaoErro` só ao iterar.
9. **Jaccard** = |A ∩ B| / |A ∪ B|; vazios = 1,0.

---

## 6. Verificações e observações

- **Busca e tokenização:** a busca (`localizar`) segue a mesma tokenização, conforme `testes/test_busca.py`.
- **Normalização NFC:** `palavras()` não normaliza; texto com acento decomposto (`a` + acento combinante) quebra a palavra. Há um teste ignorado em `test_texto.py` para ativar se a equipe decidir normalizar.
