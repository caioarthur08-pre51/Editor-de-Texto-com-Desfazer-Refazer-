# Etapa 12 — sequência prática por cor

Este guia vale para o caderno de defesa e para o de embasamento aprofundado de cada cor. **Ordem única: amarelo → laranja → azul**, no mesmo processo do editor. Não há nomes nos cadernos; cada cor recebe o estado deixado pela anterior.

## Preparação antes do relógio

Na raiz do repositório, com `main.py`, execute **uma única vez**:

```powershell
python -c "from exemplos.preparar import preparar; preparar('dados_defesa_ensaio')"
python -c "from dominio.console import executar; executar('dados_defesa_ensaio')"
```

Abra previamente `main.py`, os módulos indicados, os CSVs e o relatório nas páginas 8–9. Deixe um **segundo PowerShell na raiz do repositório** para ler o arquivo salvo sem fechar o editor. Os exemplos são fictícios; o documento 1 contém três linhas, 23 palavras e duas ocorrências de `casa`. O documento 2 permite comparar vocabulários. Não reinicie o console entre as cores e não repita `preparar` durante o ensaio: isso recriaria o estado de demonstração.

Cada seta `->` abaixo significa **responder ao próximo prompt do menu**. Só `python ...` e `Get-Content ...` são comandos do PowerShell. As janelas são de 80 segundos; a reserva de ações é um alvo, não um tempo observado. Leia apenas a fala do caderno correspondente, execute os comandos no mesmo intervalo e aponte o trecho de código indicado. O tempo que sobra cobre a explicação pausada e a passagem de tela.

## Amarelo — 0:00–6:40

Seleciona e edita o documento 1; entrega as três linhas originais após o undo.

| Janela | Ações no menu ou PowerShell | Efeito visível e utilidade | Arquivo aplicado | Até para ações |
|---|---|---|---|---:|
| 0:00-1:20 | `2` -> ID `1`; `5` | Seleciona Jardim de Palavras e mostra as três linhas; a seta marca o cursor. | `dominio/console.py` 69-82; `dominio/catalogo.py` 13-27; `main.py` 3-7 | 25 s |
| 1:20-2:40 | `2` -> `Enter` | Lista os dois documentos e seus IDs sem trocar o documento ativo. | `dominio/console.py` 69-74; `dominio/catalogo.py` 44-64 | 8 s |
| 2:40-4:00 | `6` -> `Linha de ensaio.`; `5` | Insere uma quarta linha após o cursor e mostra a nova seta. | `dominio/editor.py` 65-78; `tads/lista_dupla.py` 55-79 | 25 s |
| 4:00-5:20 | `9`; `5`; `10`; `5` | Sobe e desce uma linha; só a posição da seta muda, não o texto. | `dominio/editor.py` 120-126; `tads/lista_dupla.py` 113-127 | 20 s |
| 5:20-6:40 | `14`; `5` | Desfaz a inserção; o documento volta às três linhas originais. | `dominio/editor.py` 55-78, 256-269; `tads/pilha.py` 35-46 | 15 s |

**Passagem:** Seleciona e edita o documento 1; entrega as três linhas originais após o undo.

## Laranja — 6:40–13:20

Recebe o documento 1 aberto; demonstra lotes e persistência; devolve o texto original salvo.

| Janela | Ações no menu ou PowerShell | Efeito visível e utilidade | Arquivo aplicado | Até para ações |
|---|---|---|---|---:|
| 6:40-8:00 | `16` -> `inserir` -> `Linha de ensaio.`; `16` -> `alterar` -> `Linha de ensaio revisada.`; `17`; `5` | A fila executa dois comandos FIFO; a linha final já aparece revisada. | `dominio/console.py` 103-108; `tads/fila.py` 42-60; `dominio/editor.py` 222-254 | 35 s |
| 8:00-9:20 | `14`; `5`; `15`; `5`; `14`; `5` | Um undo remove todo o lote; redo reaplica; o segundo undo restaura o original. | `dominio/editor.py` 222-269; `tads/pilha.py` 35-46 | 20 s |
| 9:20-10:40 | `18` -> `casa`; `19` -> `casa` -> `lar`; `5`; `14`; `5` | Localiza duas ocorrências, troca as duas e as restaura em um undo. | `dominio/console.py` 109-123; `dominio/editor.py` 192-220; `dominio/texto.py` 20-50 | 30 s |
| 10:40-12:00 | `27` -> versão `1` -> `n` | Lê o snapshot numerado sem restaurá-lo; o texto ativo permanece igual. | `dominio/console.py` 176-187; `dominio/persistencia.py` 98-125, 139-158 | 14 s |
| 12:00-13:20 | Console: `28`; `5`; segundo PowerShell: `Get-Content .\dados_defesa_ensaio\documento_1.txt` | Salva em disco, confirma o texto no console e no arquivo .txt; entrega o original ao azul. | `dominio/console.py` 188-190; `dominio/persistencia.py` 54-79 | 20 s |

**Passagem:** Recebe o documento 1 aberto; demonstra lotes e persistência; devolve o texto original salvo.

## Azul — 13:20–20:00

Recebe o mesmo documento 1; analisa sem alterá-lo e encerra a exposição.

| Janela | Ações no menu ou PowerShell | Efeito visível e utilidade | Arquivo aplicado | Até para ações |
|---|---|---|---|---:|
| 13:20-14:40 | `20` | Mostra linhas, 23 palavras, ranking, ordem alfabética e matriz de letras. | `dominio/console.py` 124-133; `dominio/texto.py` 15-50; `dominio/analise.py` 29-65 | 15 s |
| 14:40-16:00 | `21` -> outro ID `2` | Exibe união 21, interseção 10 e Jaccard 0,4762. | `dominio/console.py` 134-141; `dominio/analise.py` 35-51; `tads/conjunto.py` | 15 s |
| 16:00-17:20 | `22` -> `árvore`; `23` -> prefixo `ár` -> correção `arvore` | Mostra BFS/DFS, sugestões BST/hash e correção sem alterar o documento. | `dominio/console.py` 142-157; `dominio/analise.py` 68-116; `tads/grafo.py`; `tads/arvore_bst.py`; `tads/tabela_hash.py` | 32 s |
| 17:20-18:40 | `24` -> campo `palavras`; apontar CSVs já abertos | Ordena o cadastro com os cinco algoritmos; compara a pequena execução aos dados de 50.000 registros. | `dominio/console.py` 158-166; `algoritmos/ordenacao.py`; `benchmark/resultados/ordenacao.csv` 32-36; `benchmark/resultados/bst_desbalanceamento.csv` 6-7 | 18 s |
| 18:40-20:00 | Apontar `relatorio/relatorio_tecnico.pdf` páginas 8-9; sem novo comando no menu | Relaciona as medições ao uso de hash e índice ordenado; conclui com o programa ainda aberto. | `relatorio/relatorio_tecnico.pdf` páginas 8-9; `dominio/analise.py` 85-116 | 10 s |

**Passagem:** Recebe o mesmo documento 1; analisa sem alterá-lo e encerra a exposição.

## Conferência do resultado

A sequência completa foi executada em uma pasta temporária, sem falhas de pré-condição: a macro informou dois comandos, `casa` apareceu duas vezes, a substituição contou duas trocas e a comparação retornou Jaccard `0,4762`. `documento_1.txt` terminou idêntico ao exemplo inicial. Isso verifica o fluxo funcional, **não** mede o tempo de fala e digitação. Cronometre o ensaio humano. Depois de 20:00, use `0` para salvar e sair.

A lista de arquivos acima indica onde cada comando é tratado: `dominio/console.py` recebe a opção, os módulos de domínio aplicam a regra, e os TADs mantêm o estado. Os CSVs e o relatório são evidências do benchmark, não arquivos modificados pelos comandos do menu.
