# Etapa 12 — preparação verificável da defesa

Esta página registra a preparação feita sobre o código `28dff29`, integrado em `codex/implementacao-inicial` pelo merge `0f9d993` e publicado na `main` pelo PR #13 (`b440ed6`) em 08/12/2026. Ela **ainda não é o prompt nem o roteiro final**: a Etapa 12 exige que ambos sejam baseados na revisão efetivamente entregue, com a contribuição individual comprovada. Quando a revisão mudar, conferir novamente todas as evidências abaixo.

## Portão da versão final

| Verificação | Evidência observada | Situação |
|---|---|---|
| 15 itens do núcleo | `MATRIZ_REQUISITOS.md`, seção 1 do relatório e `testes/` mapeiam módulos, funções e testes; o console percorre opções 0–28 | Implementado; revalidar no commit entregue |
| Complementares | `Editor.localizar/substituir_todas` conta ocorrências e desfaz o lote; `Persistencia.salvar_versao/listar_versoes/restaurar_versao` persiste versões | Duas implementadas; o histórico de versões, por si, cobre a única complementar exigida para quatro integrantes no §2 do PDF |
| Testes | `py -V:Astral/CPython3.12.13 -m unittest discover -s testes -q` | 142 aprovados, nenhum ignorado nesta revisão |
| Benchmark | `benchmark/resultados/ordenacao.csv`, `busca.csv`, `prefixo.csv`, `bst_desbalanceamento.csv` e dois PNGs | Respectivamente 45, 12, 6 e 6 linhas de dados; números conferidos na Etapa 11 |
| Relatório | `relatorio/relatorio_tecnico.docx` e `.pdf` | 11 páginas; seção de NFC e 142 testes atualizada; rever após alterações pessoais |
| Autoria | `CONTRIBUICOES.md` e `git log --format="%h %an %s"` | Guilherme, Letícia e Larissa têm commits técnicos. Caio tem direção e merges, mas ainda não há commit técnico pessoal comprovado |
| Revisão de entrega | [PR #11](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/11), [PR #12](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/12) e [PR #13](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/13) | Código e preparação publicados na `main` em `b440ed6`; revalidar após eventual commit pessoal e atualização do relatório |
| Composição | PDF §2 versus equipe real | PDF atribui cinco pessoas ao Grupo 2; o coordenador informou que o professor já autorizou quatro fora do PDF. Para quatro, o §2 exige uma complementar; o histórico de versões satisfaz essa exigência, e localizar/substituir foi entregue adicionalmente |
| Ensaio e presença | PDF §9 e página da Etapa 12 no Notion | O coordenador prevê só três pessoas na defesa, ainda sem nomes definidos; o PDF pede todos os integrantes presentes e ao menos uma resposta individual de cada. Confirmar exceção com o professor e registrar um simulado real |

O PDF determina cerca de 20 minutos: 5 de demonstração, 7 de apresentação técnica e 8 de arguição individual. O horário da defesa ainda não consta nas fontes disponíveis. A entrega final está indicada para 09/12/2026 às 23:59.

## Demonstração a validar em até 5 minutos

Os dados de `exemplos/preparar.py` são fictícios e geram os documentos **Jardim de Palavras** e **Cidade de Ideias**. Use uma pasta nova para o ensaio, sem sobrescrever dados da equipe:

```powershell
python -c "from exemplos.preparar import preparar; preparar('dados_ensaio_defesa')"
python -c "from dominio.console import executar; executar('dados_ensaio_defesa')"
```

Antes de ensaiar, conferir que a preparação anuncia união **21**, interseção **10** e Jaccard **0,4762**. Esses valores pertencem aos textos de exemplo desta revisão; recalcular se os textos mudarem.

| Tempo alvo | Ação no menu | Evidência a mostrar e explicar |
|---|---|---|
| 0:00–0:40 | `2`, selecionar documento `1`; `5`; subir/descer com `9` e `10` | Cadastro em vetor de registros; linhas na lista dupla e cursor bidirecional |
| 0:40–1:20 | `21`, comparar com documento `2`; `20` | Vocabulário como Conjunto, união 21, interseção 10, Jaccard 10/21; frequência por hash e matriz de letras |
| 1:20–2:05 | `22`, origem `árvore`; `23`, prefixo `ár`, palavra `arvore` | Coocorrência na mesma linha, BFS/DFS, autocompletar BST/hash e sugestão do corretor |
| 2:05–2:55 | `18`, procurar `casa`; `19`, trocar `casa` por `lar`; `14` e `15` | Contagem de ocorrências, substituição de palavra inteira e um undo para todo o lote |
| 2:55–3:40 | `16`, enfileirar `inserir` com texto fictício; `17`; `14` | Fila FIFO de macro, execução em lote e pilha de desfazer |
| 3:40–4:40 | `26`; `27`, listar/ler uma versão; `5`; `0` | Histórico persistente de versões e salvamento do documento |
| 4:40–5:00 | Mostrar o comando de teste e o commit final | Reprodutibilidade e identificação da versão defendida |

Este é um caminho candidato para ensaio, não uma fala cronometrada comprovada. Registrar tempos reais, saídas observadas, eventuais erros e a versão usada. A comparação entre os documentos deve ocorrer **antes** da substituição, pois a troca altera o vocabulário e o Jaccard.

## Apresentação técnica a validar em 7 minutos

1. **0:00–1:30 — Modelo e contratos:** `main.py` apenas inicia o console. `dominio/` guarda regras; `tads/` guarda estruturas próprias. Mostrar uma pré-condição em `tads/erros.py` e um teste de borda.
2. **1:30–3:00 — Estruturas do editor:** lista dupla para linhas/cursor; lista simples para palavras; pilhas para undo/redo; fila para macros; lista estática de cinco recortes. Explicar por que uma nova edição limpa redo e por que falha na macro reverte ações anteriores.
3. **3:00–4:20 — Análise textual:** hash conta palavras, Conjunto fornece vocabulário e Jaccard, BST oferece prefixos em ordem, grafo de coocorrência permite BFS/DFS. A normalização NFC de `dominio/texto.py` reúne acentos compostos e decompostos sem remover a distinção entre `arvore` e `árvore`.
4. **4:20–5:50 — Medição:** citar somente valores do CSV. Na entrada aleatória de 50.000, Quick levou **619,9659 ms**, Merge **973,6967 ms** e Insertion **486.084,6726 ms**; medições são deste ambiente e não garantias universais. Com 5.000 inserções ordenadas, a BST atingiu altura **5.000**, contra **30** com inserções aleatórias. Explicar custo de construção excluído das consultas de busca.
5. **5:50–7:00 — Estudo ENADE:** para um milhão de palavras distintas, recomendar hash para frequência e busca exata; um índice ordenado **balanceado** para prefixos. A AVL não foi implementada. Discutir memória linear, colisões/redimensionamento e o risco de BST simples com entrada ordenada.

## Arguição individual: ensaiar sem atribuir perguntas fixas

O professor sorteia quem responde; cada pessoa precisa explicar **todo** o código. Usar `GUIA_REPERTORIO.md` para percorrer os módulos e as perguntas. Em um simulado de 8 minutos, sorteie uma pergunta por integrante e reserve cerca de 2 minutos por resposta, incluindo localização no código e teste curto.

| Pergunta possível do PDF ou do código | Onde demonstrar | Essencial na resposta |
|---|---|---|
| Pré-condição violada | `tads/erros.py`, `tads/lista_estatica.py`, `testes/test_lineares.py` | Mostrar o estado exigido, a exceção e que a estrutura permanece válida |
| Ordem dos ponteiros na lista simples/dupla | `tads/lista_encadeada.py`, `tads/lista_dupla.py` | Apontar ao restante antes de trocar a referência de entrada; atualizar anterior/próximo e extremos |
| Falha de macro e undo/redo | `dominio/editor.py`, `testes/test_fluxo_edicao.py` | FIFO na execução, rollback em ordem inversa, registro de um lote e limpeza de redo após nova edição |
| Quick versus Merge | `algoritmos/ordenacao.py`, `ordenacao.csv` | Pivô central e partição em três vias desta implementação; O(n log n) médio do Quick, O(n²) pior caso, O(n) extra do Merge |
| BST ordenada | `tads/arvore_bst.py`, `bst_desbalanceamento.csv` | Altura 5.000 para 5.000 inserções ordenadas; busca O(h), que se torna O(n) |
| Colisão da hash | `tads/tabela_hash.py`, menu 23 | Baldes com encadeamento, comparação de chaves e redimensionamento acima da carga 0,75 |
| Jaccard e bag-of-words | `dominio/analise.py`, `exemplos/preparar.py` | Hash palavra → frequência; Conjunto elimina repetição; 10/21 = 0,4762 |
| Mudança ao vivo | Módulo sorteado pelo professor e teste relacionado | Fazer alteração pequena, justificar invariantes, executar teste e explicar o resultado |

## Registro que falta após o simulado

| Integrante | Pergunta sorteada | Módulo mostrado | Resposta e teste observados | Tempo | Ajuste de estudo |
|---|---|---|---|---|---|
| Caio Rocha | A preencher após participação real | | | | |
| Guilherme Almeida | A preencher após participação real | | | | |
| Letícia Costa | A preencher após participação real | | | | |
| Larissa Costa | A preencher após participação real | | | | |

Quando houver commit final, aceite da revisão e ao menos um simulado real, substituir esta preparação por um prompt e um roteiro finais com o SHA de entrega, evidências observadas e ajustes de tempo. Não declarar presença, resposta ou domínio de quem ainda não participou.
