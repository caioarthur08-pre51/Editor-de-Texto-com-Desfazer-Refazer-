# Etapa 12 — atribuição fundamentada das cores

## Critério

Cada caderno tem cinco intervalos de 80 segundos. Em cada intervalo, atribuí **2 pontos** quando há mudança técnica, teste ou análise pessoal documentada sobre o assunto; **1 ponto** quando há coordenação, integração, revisão documentada ou trabalho adjacente; **0 ponto** sem correspondência verificável. A soma de cada cor tem máximo de 10 pontos. O percentual é uma **rubrica de aderência temática ao roteiro**, não uma medição automática de similaridade textual, de autoria do código inteiro ou de domínio oral. Atribuir a cor não dispensa estudar os demais módulos.

Usei as responsabilidades das [Etapas 1](https://app.notion.com/p/427e841858358086bc0fc9f1b965bd84), [2](https://app.notion.com/p/427e84185835801e9726cb4282fd09a1), [3](https://app.notion.com/p/427e8418583580cb9165f438687cedf7), [5](https://app.notion.com/p/427e841858358011ad3be90abe0f95c0), [7](https://app.notion.com/p/427e8418583580e49445de320e57b58e), [8](https://app.notion.com/p/427e841858358046ba89c5951311cfd4), [9](https://app.notion.com/p/427e841858358056a65bc326fe416d62), [10](https://app.notion.com/p/427e8418583580659411da59b386d68f) e [11](https://app.notion.com/p/427e84185835801895e8eec1eb5cd479), o trabalho efetivo em [`CONTRIBUICOES.md`](../CONTRIBUICOES.md) e os assuntos/arquivos do [roteiro de 400 segundos](etapa12_apresentacao_400s.md). As pontuações são juízo editorial reproduzível, não fatos quantitativos extraídos do Git.

## Pontuação por intervalo

| Pessoa | Amarelo: entrada / cadastro / lista dupla / cursor / inserir | Laranja: fila / macro / pilhas / substituir / versões | Azul: palavras / frequência e Jaccard / grafo e índices / benchmark / relatório | Percentuais A / L / B |
|---|---|---|---|---|
| Caio Rocha | 1 / 1 / 1 / 1 / 1 | 0 / 1 / 0 / 1 / 0 | 0 / 0 / 0 / 1 / 1 | **50% / 20% / 20%** |
| Guilherme Almeida | 0 / 2 / 2 / 2 / 1 | 2 / 1 / 2 / 2 / 2 | 1 / 2 / 2 / 2 / 2 | **70% / 90% / 90%** |
| Letícia Costa | 0 / 0 / 0 / 2 / 2 | 2 / 2 / 2 / 0 / 0 | 0 / 0 / 0 / 2 / 2 | **40% / 60% / 40%** |

**Caio:** a Etapa 1 fixou arquitetura e escopo; as Etapas 8 e 9 coordenaram integração e auditoria. A afinidade amarela é de visão do fluxo e validação, não de implementação pessoal de `main.py`, `catalogo.py`, lista dupla ou editor. `CONTRIBUICOES.md` ainda não comprova commit técnico próprio de Caio. No laranja e azul, a ligação é pontual à integração das complementares, ao benchmark e ao relatório.

**Guilherme:** as Etapas 2 e 3 cobrem cadastro, estruturas lineares, BST, hash e vocabulário; a Etapa 7 implementou localizar/substituir e versões; a Etapa 11 revisou CSVs e relatório e corrigiu o modo rápido do benchmark. Por isso, ele pontua alto nas três cores. A primeira janela azul recebe só 1 ponto: a regra básica de tokenização foi trabalhada diretamente por Larissa e a correção NFC posterior foi do Codex, embora a Etapa 7 de Guilherme tenha consumido essa regra.

**Letícia:** a Etapa 5 alterou/validou o editor e testou cursor, ações, macro FIFO, rollback e undo/redo, que sustentam três janelas laranja. A Etapa 10 tratou a análise e a diagramação do relatório, daí as duas janelas finais azuis. Localizar/substituir e versões são da Etapa 7 de Guilherme, não da Etapa 5 de Letícia.

## Distribuição única

| Ordem e cor | Pessoa designada | Aderência individual | Justificativa principal |
|---|---|---:|---|
| 1 — amarelo, 0:00–6:40 | **Caio Rocha** | **50%** | Introduz arquitetura, documento e fluxo de edição que coordenou e auditou |
| 2 — laranja, 6:40–13:20 | **Letícia Costa** | **60%** | Demonstra a edição reversível, macro, rollback e pilhas que validou e testou |
| 3 — azul, 13:20–20:00 | **Guilherme Almeida** | **90%** | Explica estruturas de indexação, vocabulário, medições e revisão técnica |

A soma dessa distribuição é **200 pontos percentuais** (20 de 30 pontos possíveis). O critério para a decisão é maximizar a soma com **uma pessoa por cor**: Caio amarelo + Guilherme laranja + Letícia azul somaria 180; Guilherme amarelo + Letícia laranja + Caio azul, 150. A maior pontuação isolada de Guilherme no laranja não deve retirar Letícia da parte em que ela tem contribuição técnica direta, pois ele é também o mais adequado para o azul entre os três.

O núcleo de análise textual/grafo e a execução original do benchmark foram desenvolvidos por Larissa Costa nas Etapas 4 e 6. Guilherme apresentará esses resultados com base na própria Etapa 3 e na revisão da Etapa 11, sem declarar autoria da implementação ou da medição de Larissa. Os três devem fazer o ensaio cronometrado e preparar respostas sobre o sistema completo; os percentuais acima não provam o tempo ou o domínio observado.
