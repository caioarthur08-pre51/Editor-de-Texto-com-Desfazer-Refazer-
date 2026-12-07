# Etapa 7 — Funcionalidades complementares (Guilherme Almeida)

Feito com apoio de IA (Claude), o que deve constar na declaração de uso de IA do relatório.

As duas funcionalidades complementares escolhidas pela equipe para o Tema 2 são:

1. **Localizar e substituir com contagem**: `Editor.localizar` e `Editor.substituir_todas` em `dominio/editor.py`, menus 18 e 19.
2. **Histórico de versões salvas**: `Persistencia.salvar_versao`, `listar_versoes`, `ler_versao` e `restaurar_versao` em `dominio/persistencia.py`, menus 26 e 27.

Como verificar:
```
python -m unittest testes.test_complementares -v   # 19 testes da etapa
python -m unittest discover -s testes              # suíte inteira (81 testes)
python -m exemplos.demo_etapa7                     # demonstração pelo console real
```

---

## 1. Localizar e substituir

**Regra de palavra.** As duas funções usam a **mesma** tokenização de `dominio/texto.py` (`PADRAO_PALAVRA`):
- uma palavra é uma sequência de letras, com acentos e hífen **interno**;
- números, `_` e pontuação separam palavras;
- a comparação ignora maiúsculas e minúsculas (`casefold`).

Por isso, procurando `casa`:
- `Casa`, `CASA`, `casa.` e `casa:` **contam**;
- `casado`, `casarão` e `casa-azul` **não contam**, porque são outras palavras.

**O que mudou nesta etapa.** O `substituir_todas` usava uma expressão regular própria, diferente da tokenização. Na linha `casa- -casa casa2 2casa`, o localizar achava 4 ocorrências e o substituir trocava **0**. Agora o substituir percorre exatamente os trechos que o localizar conta, então **total substituído = total localizado** (teste `test_contagem_igual_ao_localizar_nas_bordas`).

**Pré-condições** (`PrecondicaoErro`):
- o termo precisa ser exatamente uma palavra: vazio, `duas palavras`, `123` e `casa!` são recusados;
- o substituto não pode ser vazio, só espaços nem ter quebra de linha. Uma quebra transformaria uma linha em duas ao salvar no `.txt`.

**Desfazer como lote.** Cada linha alterada vira uma `Acao("alterar", índice, antes, depois)`. Todas entram numa `ListaEncadeada` dentro de **um** `Lote`, empilhado uma vez só na pilha de desfazer:
- **um** desfazer reverte todas as linhas, e **um** refazer reaplica todas;
- se nada for encontrado, retorna 0 e **não** empilha nada.

## 2. Histórico de versões salvas

- `salvar_versao` grava, para o documento ativo, `versoes/<id>/vNNNN.txt` (o texto) e `vNNNN.json` (data/hora, nº de linhas e nº de palavras). Depois avança `proxima_versao` e salva o catálogo, para o número não se repetir em outra execução.
- `listar_versoes` alimenta o menu 27: `v1  data  linhas  palavras`.
- `ler_versao` confere se a versão existe (0, negativo ou não salva → "Versão N inexistente") e se o número de linhas do `.txt` bate com o registrado. Um arquivo adulterado é detectado.
- `restaurar_versao` troca o texto inteiro por um **Lote** de ações (apaga as linhas atuais e insere as da versão). Assim a restauração **entra no desfazer da sessão** e a contagem de palavras é recalculada. Restaurar uma versão idêntica ao texto atual é recusado, para não empilhar um desfazer que não faz nada.
- **Documento vazio × linha em branco.** O `.txt` de um documento vazio e o de uma única linha em branco são iguais (arquivo vazio). Quem diferencia é o `numero_linhas` gravado no JSON: 0 → `()`, 1 → `("",)`.
- Antes de criar os arquivos de uma versão, `salvar_versao` valida todas as linhas do catálogo. Se outro documento impedir o salvamento, não cria uma versão parcial nem avança `proxima_versao`.

## 3. O que fica na memória e o que fica no disco

| Só na memória da sessão (some ao fechar) | No disco (sobrevive ao encerramento) |
|---|---|
| Pilhas de **desfazer** e **refazer** (`Pilha`) | `catalogo.json`: id, título, autor, data, contagens, `proximo_id`, `proxima_versao` |
| Fila de **macro** (`Fila`) | `documento_<id>.txt`: uma linha do editor por linha do arquivo |
| **Clipboard** (`ListaEstatica` de 5) | `versoes/<id>/vNNNN.txt` e `.json`: cada versão salva, imutável |
| Cursor e índices BST/hash em cache | |

Consequência, mostrada na execução 2 abaixo: depois de reabrir o programa, o texto e as versões estão lá, mas **desfazer não tem o que desfazer**. As pilhas eram da sessão anterior. Para voltar no tempo entre execuções, usa-se a **versão salva**. E a própria restauração pode ser desfeita dentro da sessão.

## 4. Critérios de aceite → evidência

| Critério | Onde está provado |
|---|---|
| Localizar e substituir informam contagem correta e respeitam palavra inteira | `TestLocalizar`, `TestSubstituir.test_palavra_inteira_e_contagem`, `test_contagem_igual_ao_localizar_nas_bordas`; demonstração (total 4, `casado`/`casa-azul` intactos) |
| Substituição de várias linhas é desfeita/refeita como uma única ação | `TestSubstituir.test_lote_unico_de_undo_e_redo`; demonstração (um `14` reverte as 4 trocas) |
| Versão salva sobrevive ao encerramento e pode ser lida/restaurada | `TestOutraExecucao.test_versao_sobrevive_ao_encerramento`, que salva num processo Python, encerra e confere título, autor, linhas, id, contagem e versão **em outro processo**; demonstração, execução 2 |
| Restauração altera contagem e pode ser desfeita sem corromper o documento | `TestVersoes.test_restaurar_altera_contagem_e_pode_ser_desfeita`, `test_documento_vazio_e_linhas_em_branco`; demonstração (20 → 17 → 20 palavras) |
| Falha de validação em outro documento não cria versão parcial | `TestVersoes.test_versao_nao_e_criada_se_outro_documento_impede_salvamento` |

## 5. Demonstração com texto fictício (antes e depois)

Gerada por `python -m exemplos.demo_etapa7`, que roda o console real (`dominio/console.py`) duas vezes, como dois usos separados do programa. O menu repetido foi omitido.

```
===== Execução 1 =====
Roteiro:
  - Cria um documento fictício: '1' | 'Relato da Vila' | 'Ana Exemplo'
  - Seleciona o documento: '2' | '1'
  - Digita quatro linhas (uma em branco): '6' | 'A casa da vila era azul.' | '6' | '' | '6' | 'Casa, CASA e casa: três vezes.' | '6' | 'O casado mora na casa-azul.'
  - Mostra o texto: '5'
  - Salva a versão 1: '26'
  - Localiza 'casa' (palavra inteira, sem diferenciar maiúsculas): '18' | 'casa'
  - Substitui 'casa' por 'sala': '19' | 'casa' | 'sala'
  - Localiza de novo: nenhuma ocorrência: '18' | 'casa'
  - Um único desfazer reverte as quatro trocas: '14' | '5'
  - Refaz o lote: '15' | '5'
  - Acrescenta uma linha final: '6' | 'Fim do relato.'
  - Salva a versão 2 e sai (o programa encerra): '26' | '0'
Saída do console:
  Editor de texto — Estrutura de Dados
  Título: Autor fictício: Documento 1 criado.
  1: Relato da Vila | Ana Exemplo | 0 palavras
  ID para selecionar (Enter cancela): Selecionado: Relato da Vila
  Nova linha:
  Nova linha:
  Nova linha:
  Nova linha:
  1: A casa da vila era azul.
  2:
  3: Casa, CASA e casa: três vezes.
  →   4: O casado mora na casa-azul.
  Versão salva: versoes/1/v0001.txt
  Palavra: Linha 1: 1 ocorrência(s)
  Linha 3: 3 ocorrência(s)
  Total: 4
  Palavra: Substituto: Linha 1: 'A casa da vila era azul.' -> 'A sala da vila era azul.'
  Linha 3: 'Casa, CASA e casa: três vezes.' -> 'sala, sala e sala: três vezes.'
  Substituições: 4 (um desfazer reverte todas)
  Palavra: Total: 0
  1: A casa da vila era azul.
  2:
  3: Casa, CASA e casa: três vezes.
  →   4: O casado mora na casa-azul.
  1: A sala da vila era azul.
  2:
  3: sala, sala e sala: três vezes.
  →   4: O casado mora na casa-azul.
  Nova linha:
  Versão salva: versoes/1/v0002.txt
  Documentos salvos.
===== Execução 2 =====
Roteiro:
  - Nova execução: lista o cadastro carregado do disco: '2' | '1'
  - Mostra o texto (veio do .txt): '5'
  - Desfazer não tem o que desfazer: as pilhas eram da sessão anterior: '14'
  - Lista as versões e restaura a versão 1: '27' | '1' | 's' | '5'
  - Contagem depois da restauração (17 palavras; antes eram 20): '2' | ''
  - Desfaz a restauração (volta ao texto da versão 2, 20 palavras): '14' | '5' | '2' | ''
  - Versão inexistente: '27' | '9'
  - Sai salvando: '0'
Saída do console:
  Editor de texto — Estrutura de Dados
  1: Relato da Vila | Ana Exemplo | 20 palavras
  ID para selecionar (Enter cancela): Selecionado: Relato da Vila
  1: A sala da vila era azul.
  2:
  3: sala, sala e sala: três vezes.
  4: O casado mora na casa-azul.
  →   5: Fim do relato.
  Operação não realizada: Pilha vazia
  v1  2026-12-07T19:00:39  4 linha(s)  17 palavra(s)
  v2  2026-12-07T19:00:39  5 linha(s)  20 palavra(s)
  Número da versão: 1: A casa da vila era azul.
  2:
  3: Casa, CASA e casa: três vezes.
  4: O casado mora na casa-azul.
  Restaurar? (s/N):
  1: A casa da vila era azul.
  2:
  3: Casa, CASA e casa: três vezes.
  →   4: O casado mora na casa-azul.
  1: Relato da Vila | Ana Exemplo | 17 palavras
  ID para selecionar (Enter cancela):
  1: A sala da vila era azul.
  2:
  3: sala, sala e sala: três vezes.
  4: O casado mora na casa-azul.
  →   5: Fim do relato.
  1: Relato da Vila | Ana Exemplo | 20 palavras
  ID para selecionar (Enter cancela):
  v1  2026-12-07T19:00:39  4 linha(s)  17 palavra(s)
  v2  2026-12-07T19:00:39  5 linha(s)  20 palavra(s)
  Número da versão: Operação não realizada: Versão 9 inexistente
  Documentos salvos.
Arquivos gravados em dados_demo_etapa7/:
  catalogo.json
  documento_1.txt
  versoes/1/v0001.json
  versoes/1/v0001.txt
  versoes/1/v0002.json
  versoes/1/v0002.txt
```

## 6. Perguntas prováveis na arguição

1. **Por que o substituir não troca `casado` nem `casa-azul`?** Porque compara palavra inteira pela mesma tokenização do localizar. `casado` e `casa-azul` são tokens diferentes de `casa`.
2. **Por que um desfazer reverte tudo?** As trocas viram um único `Lote` na pilha de desfazer. Desfazer desempilha o lote e reverte as ações dele de trás para frente, usando uma `Pilha` auxiliar em `_reverter_acoes`.
3. **Depois de fechar e abrir o programa, dá para desfazer?** Não: pilhas são memória da sessão. O que persiste são o catálogo, o `.txt` e as versões. A versão salva é o "desfazer entre execuções".
4. **A restauração pode ser desfeita?** Sim. Ela entra na pilha de desfazer como um `Lote` e recalcula `numero_palavras`.
5. **Como diferencia documento vazio de uma linha em branco?** Pelo `numero_linhas` do JSON, porque os dois `.txt` são idênticos (vazios).
6. **Por que recusar substituto com `\n`?** Uma linha passaria a conter uma quebra. No disco ela viraria duas linhas e o documento recarregado seria diferente do salvo.
