# Etapa 11 — revisão cruzada da entrega (Guilherme Almeida)

Data: 08/12/2026. Feita com apoio de IA (Claude), o que consta na declaração de IA do relatório.

**Revisão verificada:** branch `etapa10-leticia` em `40c969e` (PR #8). Ela contém toda a `codex/implementacao-inicial` até `1ebdfbf` mais a Etapa 10. As correções desta etapa estão na branch `guilherme/etapa-11`: `3ca4e65` (benchmark), `ba29615` (gerador sincronizado), `dc09c63` (relatório atualizado) e o commit deste registro.

**Fontes de requisitos:** enunciado *Trabalho Final — Estrutura de Dados*, seções 3 (regras), 4 (núcleo), 5 (Tema 2), 7 (produtos), 8 (critérios) e 9 (defesa).

## Comandos executados

| Comando | Resultado |
|---|---|
| `python -m unittest discover -s testes` em `40c969e` | 135 testes, 134 aprovados, 1 ignorado (NFC) |
| o mesmo após as correções desta etapa | **138 testes, 137 aprovados, 1 ignorado** (3 testes novos do benchmark) |
| `git log -1 <hash>` para cada um dos 38 identificadores citados no PDF e no `CONTRIBUICOES.md` | todos existem; autor e assunto correspondem ao que o texto afirma |
| `git shortlog -sne --no-merges` | Codex 16, guialmeidacr 11, larissakosta 8, Letícia Costa 4, caioarthur08-pre51 1 (só o *Initial commit*) |
| Script que lê os 4 CSVs e procura cada valor, formatado como no PDF | 45 tempos de ordenação, 12 de busca, 6 de prefixo e 6 de desbalanceamento: **todos presentes no PDF**, e todos os valores citados no texto conferem |
| `exemplos.preparar` em pasta temporária + `comparar` | 23 e 14 palavras, união 21, interseção 10, Jaccard 10/21 = 0,4762 (igual ao PDF) |
| `python -m benchmark.benchmark --rapido` antes da correção (leitura do código) | gravava 100/500 itens **por cima** de `benchmark/resultados/` |
| o mesmo depois da correção, com `sha1sum` dos CSVs oficiais antes e depois | grava em `benchmark/resultados_rapido/`; CSVs oficiais inalterados |
| busca por `append/pop/insert/sorted/sort/set(/dict(/deque/heapq/queue` em `tads/`, `algoritmos/`, `dominio/`, `main.py` | nenhuma ocorrência |
| `pdfinfo`, `pdffonts`, `pdftotext` no PDF; `pandoc` e LibreOffice no `.docx` | PDF de 11 páginas, ReportLab, Carlito; `.docx` com o mesmo texto do PDF, 11 páginas ao exportar |
| gerador de `40c969e` executado numa cópia isolada | texto **diferente** do PDF entregue: sem cabeçalho, sem 5 subtítulos, outra fonte e outra redação da declaração de IA |
| gerador sincronizado (`ba29615`) com `--saida` em arquivo temporário | mesmo texto, mesmos negritos e mesmas quebras do PDF da Etapa 10; linhas a menos de 1,6 pt das originais |

## Páginas do PDF inspecionadas

Todas as 11, contra o código, os CSVs e o enunciado:

| Página | Conteúdo | Conferência |
|---|---|---|
| 1 | Capa e apresentação | Equipe, complementares e produtos; base técnica atualizada para `3ca4e65` |
| 2 | Mapeamento dos 15 itens | Cada módulo e função existe; os nomes de teste citados existem |
| 3 | Contratos de ListaDupla, Pilha e TabelaHash | Pré/pós-condições batem com o código; `test_insercao_invalida_preserva_estado`, `test_colisao_real_e_ambas_acessiveis`, `test_pilha_vazia_e_um_elemento` existem |
| 4 | Modelo do editor e complementares | Localizar/substituir e versões descritos como implementados na Etapa 7; Jaccard 10/21 reproduzido |
| 5 | Complexidade e método | Semente 2026, `perf_counter_ns`, 45 medições, 100 + 100 chaves, ambiente igual a `docs/etapa6_analise_benchmark.md`; Quick com pivô central, 3 vias e pilha da partição menor confere com `algoritmos/ordenacao.py` |
| 6 | Cinco ordenações | 45 valores = `ordenacao.csv`; Figura 1 = `ordenacao.png` |
| 7 | Quatro buscas | 12 valores = `busca.csv`; BST mais rápida nos 3 tamanhos, conferido |
| 8 | Prefixo e desbalanceamento | 30 consultas e 500 buscas, conferidos em `benchmark.py`; alturas 1000/22, 3000/26, 5000/30 = CSV |
| 9 | Estudo ENADE | Recomenda hash para contagem/busca exata e **índice ordenado balanceado** para prefixo; deixa claro que a AVL **não** foi implementada |
| 10 | Validação e limites | Contagem de testes atualizada (138); limitações NFC e Python 3.9 declaradas |
| 11 | Contribuições e IA | Commit da Etapa 10 (`40c969e`) e Etapa 11 incluídos; Etapa 6 continua pendente |

## Problemas encontrados e corrigidos nesta etapa

1. **O modo rápido do benchmark apagava as medições oficiais.** Em `benchmark/benchmark.py` (`executar` e `__main__`), o README indicava `--rapido` para "verificar rapidamente", mas a pasta padrão era a oficial. Afetava o critério "código, README, benchmark e PDF dizem a mesma coisa". **Corrigido em `3ca4e65`**: pasta separada e ignorada pelo Git, com teste `testes/test_benchmark_pasta.py`.
2. **O gerador não reproduzia o PDF entregue.** O PDF de `40c969e` veio de uma versão do `relatorio/gerar_relatorio.py` que não foi enviada (fonte Carlito, cabeçalho e rodapé, capa à esquerda, 5 subtítulos, redação da IA). Quem rodasse o script do repositório perderia a diagramação. **Corrigido em `ba29615`**, conforme pedido pela Letícia. O PDF entregue não foi sobrescrito até o script reproduzi-lo.
3. **O relatório não registrava a Etapa 10 nem a 11.** O texto dizia "Commit da Etapa 10 ainda não registrado" e "11 pendente". **Corrigido em `dc09c63`**, no gerador e no `.docx`, e o PDF foi gerado de novo (11 páginas). O texto do PDF e o do `.docx` foram comparados palavra por palavra: são iguais.
4. **`CONTRIBUICOES.md`** tinha as linhas das Etapas 10 e 11 como "A registrar". Preenchidas neste commit.

## Pendências que continuam abertas

| # | Arquivo / ponto | Requisito afetado | Evidência | Responsável |
|---|---|---|---|---|
| 1 | Contribuição técnica própria de Caio | §3 "histórico de commits de todos"; §8 observação sobre integrante sem contribuição comprovada | Único commit não-merge de Caio é o *Initial commit* (`80601dd`) | **Caio** |
| 2 | Branch de entrega | §7 "repositório com o código" | `main` contém só `80601dd`; o projeto está em `codex/implementacao-inicial`. PR #8 foi mesclado em `616346d`; o PR da Etapa 11 aguardava revisão nesta auditoria | **Caio**: integrar a Etapa 11 com *merge commit* e definir a branch entregue, preservando os hashes citados no PDF |
| 3 | Composição de 4 integrantes (o enunciado lista 5 para o Grupo 2) e aceitação de localizar/substituir como complementar | §2 composição; §5 Tema 2 | Já declarado no PDF como a confirmar. Grupos de 4 precisam de **uma** complementar, e o histórico de versões sozinho já cumpre | **Caio** confirma com o professor |
| — | Limitações conhecidas (não bloqueiam) | — | NFC com teste ignorado; Python 3.9 não verificado. Ambas declaradas no PDF, seção 9 | — |

**Correções desta revisão independente:** o enunciado fixa a entrega final em **09/12/2026 às 23:59** e a defesa em **09/12/2026** (página 1); apenas as datas das entregas parciais dependem dos avisos em sala/AVA. As páginas das Etapas 10 e 11 estavam acessíveis no Notion nesta revisão. O coordenador confirmou que Larissa utilizou **Codex apenas para revisão ou orientação na Etapa 6**; o gerador, o DOCX, o PDF e `CONTRIBUICOES.md` foram atualizados sem atribuir ao assistente a execução das medições.

## Aceite

- **Código, testes, benchmark e PDF dizem a mesma coisa:** ✅ após as correções 1–3.
- **Os quatro produtos existem, abrem e são reproduzíveis:** ✅ código com README, 138 testes, CSVs e gráficos completos, e PDF de 11 páginas gerado pelo script do repositório.
- **Declaração de IA e autoria individual honestas e comprováveis:** ⚠️ a declaração da Etapa 6 foi completada com a informação do coordenador; a contribuição técnica pessoal de Caio continua sem evidência (pendência 1).
- **Versão final identificada:** ⚠️ depende da pendência 2.

**Aceite técnico: concedido para o código e o relatório revisados.** **O aceite de entrega fica condicionado às pendências 1, 2 e 3.** Após registrar contribuição pessoal de Caio, atualizar a divisão efetiva no relatório e repetir somente as validações impactadas; rodar a suíte na branch de entrega. Somente depois desse aceite Caio, responsável pela Etapa 12, prepara o prompt e o roteiro da defesa com base na versão final.

## Atualização da publicação — 08/12/2026

Os [PRs #11](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/11) e [#12](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/12) integraram a normalização Unicode e a preparação documentada da defesa. O [PR #13](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/13) publicou o projeto na `main` em `b440ed6`. A suíte nessa revisão executou **142 testes, todos aprovados**, no Python 3.12.13. O PDF e o DOCX permanecem com 11 páginas; os CSVs oficiais continuam com 45/12/6/6 medições.

O coordenador informou que o professor já autorizou a equipe de quatro integrantes fora do PDF. Para um grupo de quatro, o §2 exige uma complementar; o histórico de versões cumpre essa exigência independentemente da classificação da substituição com contagem. A pendência de branch da tabela histórica acima foi resolvida. A busca em todos os ramos ainda encontrou somente `80601dd` como commit de Caio sem merge; ele criou apenas um README de duas linhas. A contribuição técnica pessoal continua sem evidência. Além disso, a previsão de três participantes na defesa conflita com o §9 do PDF, que exige todos presentes e uma resposta por integrante; falta confirmação da exceção e um simulado real. O prompt e o roteiro finais continuam condicionados a esses dados e à revisão entregue.
