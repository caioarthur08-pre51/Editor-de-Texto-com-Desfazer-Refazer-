# Etapas 2 e 3 — guia de estudo e evidências (Guilherme Almeida)

Feito com apoio de IA (Claude), o que deve constar na declaração de uso de IA do relatório.
Objetivo: conseguir explicar cada estrutura na defesa. Leia na ordem; cada seção cabe em 2 minutos.

Rodar tudo: `python -m unittest discover -s testes -v` (62 testes).
Arquivos de teste desta etapa: `testes/test_lineares.py` (Etapa 2) e `testes/test_indexacao.py` (Etapa 3).

---

## Etapa 2 — Estruturas lineares e cadastro

### Ideia geral em uma frase
- **Lista estática** = uma fileira de cadeiras numeradas com quantidade fixa.
- **Lista encadeada** = uma caça ao tesouro: cada pista (nó) diz onde está a próxima.
- **Lista dupla** = a mesma coisa, mas cada pista diz a próxima **e** a anterior.
- **Pilha** = pilha de pratos (o último que entra é o primeiro que sai, LIFO).
- **Fila** = fila de banco (o primeiro que entra é o primeiro que sai, FIFO).

### `ListaEstatica` (`tads/lista_estatica.py`) — item 1.5
- **Invariante:** posições `0..tamanho-1` ocupadas e contíguas; o resto é `None`; o vetor nunca cresce.
- **Por que inserir/remover no meio é O(n)?** Para abrir espaço no índice `i`, todos os elementos de `i` em diante andam uma casa para a direita (laço em `inserir`). Para remover, andam uma para a esquerda. No pior caso (índice 0) isso move os `n` elementos.
- **Consultar/atualizar é O(1):** acesso direto `_dados[i]`.
- **Pré-condições:** lista cheia → `PrecondicaoErro("Lista estática cheia")`; índice fora de `0..tamanho` → erro.
- **Onde é usada:** cadastro de documentos (vetor de registros, capacidade 100) e clipboard (capacidade 5).

### `Catalogo` e `Documento` (`dominio/catalogo.py`) — item 1.4
- `Documento` é o **registro** (dataclass): id, título, autor, data, `numero_palavras`.
- CRUD: `criar`, `listar`, `alterar`, `excluir` (+ `buscar`).
- **ID único:** `proximo_id` só cresce; um id excluído **nunca** é reaproveitado (teste `test_ids_unicos_e_carga_duplicada`).
- `numero_palavras` é recalculado em toda edição, desfazer e refazer (`Editor._registrar`, `desfazer`, `refazer`).
- **Clipboard** (`dominio/editor.py`, `copiar_linha`): `ListaEstatica(5)`. Se está cheio, `remover(0)` tira o **mais antigo** e `adicionar` põe o novo no fim.

### `ListaEncadeada` (`tads/lista_encadeada.py`) — itens 2.1 e 2.2
- **Invariante:** `inicio` e `fim` são `None` juntos (lista vazia); seguindo `proximo` a partir de `inicio` chega-se a `fim`.
- **Pergunta clássica:** *"No inserir do meio, o que acontece se inverter a ordem das atribuições?"*
  O código faz `anterior.proximo = No(valor, anterior.proximo)`, isto é: (1) o novo nó aponta para o resto da lista; (2) o anterior aponta para o novo nó.
  Se fizer (2) antes de (1), o anterior já aponta para o novo nó e **o resto da lista se perde** (ninguém mais aponta para ele).
- Remover o último precisa atualizar `fim` (teste `test_remover_ultimo_atualiza_fim`).
- **Onde é usada:** palavras de uma linha (localizar/substituir) e listas de ações de um lote de macro.

### `ListaDupla` (`tads/lista_dupla.py`) — item 2.3
- **Invariante:** para todo nó `n`, `n.proximo.anterior is n`. O `cursor` sempre aponta para um nó que existe.
- **Cursor:** `subir()` usa `anterior`, `descer()` usa `proximo`, ambos O(1). Isso só é possível porque a lista é **dupla**.
- **Depois de remover:** o cursor vai para a linha seguinte; se era a última, vai para a anterior; se a lista ficou vazia, vira `None` (testado com primeira, meio e última linha).
- O nó removido tem os ponteiros desligados (`None`) para ninguém navegar a partir dele.
- `_no(i)` começa pela ponta mais próxima (início ou fim), o que corta a busca pela metade.

### `Pilha` e `Fila` (`tads/pilha.py`, `tads/fila.py`) — item 2.4
- Ambas encadeadas, todas as operações O(1).
- Pilha vazia → `desempilhar`/`espiar` lançam `PrecondicaoErro("Pilha vazia")`. Fila vazia → `desenfileirar`/`espiar` lançam `PrecondicaoErro("Fila vazia")`.
- **Uso real:** duas pilhas por documento, **desfazer** e **refazer**. Editar empilha a ação em desfazer e **limpa** refazer. A fila guarda os comandos de **macro**, executados na ordem em que entraram.
- Demonstração: empilhar a, b, c → sai c, b, a. Enfileirar a, b, c → sai a, b, c (`testes/test_tads.py`).

---

## Etapa 3 — Indexação e vocabulário

### `ArvoreBST` (`tads/arvore_bst.py`) — item 2.5
- **Regra (invariante):** tudo à esquerda de um nó é menor, tudo à direita é maior. Sem chaves repetidas.
- **Percursos** (árvore do teste: raiz `m`; `f` e `t`; `c h p w`; `a` e `r`):
  - em-ordem (esq, raiz, dir) → `a c f h m p r t w` → **ordem alfabética**, por isso serve ao autocompletar;
  - pré-ordem (raiz, esq, dir) → `m f c a h t p r w`;
  - pós-ordem (esq, dir, raiz) → `a c h f r p w t m`.
- **Remoção:**
  - **0 filhos (folha):** o pai passa a apontar para `None`;
  - **1 filho:** o filho "sobe" para o lugar do removido;
  - **2 filhos:** pega o **sucessor em ordem** (o menor da subárvore direita: um passo à direita, depois tudo à esquerda), copia a chave dele para o nó e remove o sucessor, que tem no máximo 1 filho.
    No teste, remover a raiz `m` faz `p` virar a raiz e `r` subir para o lugar de `p`.
- **Desbalanceamento:** inserindo 127 chaves **já ordenadas**, a altura vira **127** (a árvore vira uma linha reta). Na ordem "meio primeiro", a altura é **7** (= log₂128). Busca é O(altura): O(log n) no melhor caso, O(n) no pior. Medido em `benchmark/resultados/bst_desbalanceamento.csv`: com 5.000 chaves ordenadas a altura foi 5.000 e a busca ≈ 168.000 ns; aleatórias deram altura 30 e ≈ 340 ns (**~500× mais lenta**).
- Os percursos são **iterativos** (com a `Pilha` própria) para não estourar o limite de recursão do Python na árvore degenerada.

### `TabelaHash` (`tads/tabela_hash.py`) — item 3.3
- **Função de dispersão (polinômio 31):** `h = h*31 + código_do_caractere`, aplicando `% capacidade` a cada passo. O resultado é o **índice do balde**. A posição de cada letra pesa, por isso "amor" e "roma" caem em baldes diferentes.
- **Colisão:** duas chaves no mesmo balde. Tratamento por **encadeamento separado**: cada balde é uma pequena lista encadeada de `Entrada`.
  - **Exemplo real** (teste `test_colisao_real_e_ambas_acessiveis`): `"Aa"` e `"BB"` dão o mesmo valor (65·31+97 = 66·31+66 = 2112), então caem no mesmo balde em **qualquer** capacidade. As duas continuam acessíveis com `obter`. No console, a opção 23 mostra `primeira_colisao()` do documento real.
- **Redimensionamento:** quando a carga (`tamanho/capacidade`) passa de **0,75**, a capacidade vira `2c+1` (7 → 15 → 31 → 63 no teste) e **todas** as chaves são reespalhadas, porque o índice depende da capacidade. O teste confere que as 40 chaves continuam lá.
- **Custo:** O(1) esperado; O(n) no pior caso (tudo num balde só).

### `Conjunto` (`tads/conjunto.py`) — item 3.4
- Usa a `TabelaHash` própria por baixo (elemento = chave). **Não usa `set`.**
- Seis operações: `inserir` (devolve `False` se já existia), `remover` (erro se não existe), `pertence`, `uniao`, `intersecao`, `diferenca`. As três últimas criam um conjunto **novo** e não alteram os originais.
- A interseção percorre o **menor** conjunto e pergunta ao maior, O(min(n, m)).
- **Uso no editor:** vocabulário de um documento; união/interseção/diferença e Jaccard (|A∩B| / |A∪B|) entre dois documentos (`dominio/analise.py`, `comparar`).

### Dicionário, autocompletar e corretor (`dominio/analise.py`)
- `construir_dicionario(doc)`: monta **BST + hash** com o vocabulário fictício base + as palavras do documento.
  **Cache por revisão:** toda edição, desfazer e refazer soma 1 em `doc.revisao`. Se a revisão não mudou, reaproveita os índices prontos (teste `test_cache_invalida_em_edicao_undo_e_redo`).
- `autocompletar` (BST): visita só a **faixa** de chaves que começam com o prefixo, já em ordem.
- `autocompletar_hash`: precisa **varrer todas as chaves**, porque a hash não guarda ordem.
- `corrigir(palavra, documento=doc)`: se a palavra está na BST, é conhecida. Se não, sugere até 3 palavras com **distância de edição ≤ 2** (quantas letras inserir/apagar/trocar), mais próximas primeiro.

### BST × hash: o que os CSVs mostram (`benchmark/resultados/prefixo.csv`)
| termos | BST (prefixo) | hash (varredura) |
|---|---|---|
| 1.000 | 4,5 ms | 2,8 ms |
| 10.000 | 9,1 ms | 24,8 ms |
| 50.000 | 9,3 ms | 124,4 ms |

- **Consulta exata** ("essa palavra existe?", contagem de frequência): **hash ganha**, O(1) esperado.
- **Prefixo / ordem alfabética:** a BST foi mais rápida nas medições de 10 mil e 50 mil termos, mas a hash foi mais rápida com 1 mil. A BST visita a faixa do prefixo em ordem; a hash varre todas as chaves. Entre 10 mil e 50 mil termos, o tempo da hash cresceu cerca de 5×, enquanto o da BST ficou próximo de 9 ms nesta execução.
- **Cuidado:** se o dicionário for inserido **em ordem alfabética**, a BST degenera (altura = V) e perde a vantagem. Daí o bônus AVL.

---

## Perguntas prováveis na arguição (respostas curtas)
1. **Por que esta função falha se a pré-condição não for respeitada?** Ex.: `Pilha.desempilhar` com pilha vazia. `self.topo` seria `None` e `None.valor` quebraria, por isso o código verifica antes e lança `PrecondicaoErro`.
2. **Ordem das atribuições na lista encadeada:** ver a seção `ListaEncadeada` acima.
3. **Altura da BST com dados em ordem crescente:** vira n (lista para a direita). Mostrar `test_dados_ordenados_degeneram_altura` e o CSV.
4. **Como a hash trata colisão?** Encadeamento. Mostrar `"Aa"`/`"BB"` ou a opção 23 do console.
5. **Por que o redimensionamento recalcula o índice?** Porque o índice é `h % capacidade`; mudou a capacidade, muda o balde.
6. **Por que a lista dupla para o cursor?** Subir precisa do nó anterior em O(1); a lista simples teria que recomeçar do início (O(n)).
