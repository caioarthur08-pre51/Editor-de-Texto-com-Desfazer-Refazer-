# Defesa oral do editor — roteiro de ensaio de 20 minutos para o grupo

**Arquivo histórico do formato previsto no PDF:** código da `main` em `b440ed6`, com 142 testes aprovados no Python 3.12.13, relatório de 11 páginas e dados de `exemplos/preparar.py`. Este roteiro 5 + 7 + 8 antecede a confirmação, informada pelo coordenador, de 20 minutos de exposição por três pessoas antes das perguntas. Use o [roteiro vigente](etapa12_apresentacao_400s.md), com [atribuição de cores](etapa12_atribuicao_cores.md). Os lugares Apresentador 1, 2 e 3 abaixo pertencem ao registro histórico. Este texto não registra ensaio humano já ocorrido.

O §9 do PDF reserva **20 minutos para o grupo inteiro**, não 20 por pessoa: **5 minutos** de demonstração, **7 minutos** de apresentação técnica e **8 minutos** de perguntas individuais. Com três participantes, 400 segundos por pessoa é apenas a média matemática de todo o encontro. Em um ensaio de distribuição igual, cada um usa **100 segundos de demonstração + 140 segundos de apresentação + 160 segundos de resposta = 400 segundos**. A fala preparada ocupa só os primeiros **240 segundos por pessoa**; o professor controla a arguição e pode alterar essa distribuição. Se os quatro forem exigidos, refazer a divisão.

As falas técnicas base têm aproximadamente 116, 132 e 141 palavras, respectivamente. Ler em ritmo lento, perto de 80–90 palavras por minuto, e usar o restante dos 140 segundos para apontar as linhas indicadas, mostrar a saída e fazer pausas curtas. A demonstração consome tempo de digitação; não acrescentar leitura para preencher o relógio. Ensaiar com cronômetro e encurtar ações se algum bloco exceder o limite.

## Preparação antes de iniciar o relógio

1. Abrir o repositório na revisão que será entregue e confirmar `git rev-parse --short HEAD`.
2. Rodar `py -V:Astral/CPython3.12.13 -m unittest discover -s testes -q` e deixar a linha de resultado visível.
3. Criar dois documentos fictícios numa pasta nova e abrir o console. Fazer isso **antes** dos 20 minutos:

```powershell
python -c "from exemplos.preparar import preparar; preparar('dados_defesa_ensaio')"
python -c "from dominio.console import executar; executar('dados_defesa_ensaio')"
```

4. Deixar o editor de código com as abas da tabela abaixo abertas na ordem indicada. Para os CSVs, ampliar as linhas 32–36 de `ordenacao.csv` e 6–7 de `bst_desbalanceamento.csv`. Deixar o PDF nas páginas 8–9. Ensaiar a troca de janelas; não gastar a defesa procurando arquivos.
5. Conferir antes de começar: documento 1 tem 23 palavras, documento 2 tem 14, `casa` aparece 2 vezes no primeiro, união tem 21 palavras e interseção 10. Se os exemplos mudarem, recalcular tudo e atualizar este roteiro.

## Linha do tempo única

| Relógio do grupo | Responsável provisório | Função narrativa | Ação principal |
|---|---|---|---|
| 0:00–1:40 | Apresentador 1 | **Início:** problema, documentos e linhas | Selecionar o documento 1 (`2`, `1`), mostrar linhas (`5`), subir/descer (`9`, `10`); enfileirar e executar uma macro curta (`16`, `17`) e desfazê-la (`14`) para restaurar o exemplo |
| 1:40–3:20 | Apresentador 2 | **Meio:** edição confiável e versões | Localizar `casa` (`18`), trocar por `lar` (`19`), mostrar total 2; desfazer (`14`), refazer (`15`) e desfazer novamente (`14`); consultar a versão 1 (`27`, `1`, `n`) |
| 3:20–5:00 | Apresentador 3 | **Fim funcional:** análise do texto | Comparar com documento 2 (`21`, `2`), mostrar Jaccard 10/21 = 0,4762; percorrer grafo a partir de `árvore` (`22`); autocompletar prefixo `ár` e corrigir `arvore` (`23`) |
| 5:00–7:20 | Apresentador 1 | Arquitetura e lista dupla | Mostrar os trechos selecionados na primeira tabela; explicar como a linha entra e o cursor navega |
| 7:20–9:40 | Apresentador 2 | Desfazer, macros e versões | Mostrar os trechos selecionados na segunda tabela; explicar lote único, rollback e snapshot |
| 9:40–12:00 | Apresentador 3 | IA/CD, estruturas e medição | Mostrar os trechos selecionados na terceira tabela e os dois CSVs; concluir com a recomendação do estudo ENADE |
| 12:00–20:00 | Professor e participantes | Arguição individual | Professor sorteia perguntas. Reservar idealmente até 2:40 para cada um dos três, com tempo de transição; todos devem conhecer o código inteiro |

O primeiro apresentador deve usar uma macro de duas operações válidas, por exemplo inserir `Linha de ensaio.` e depois alterar para `Linha de ensaio revisada.`, executar e desfazer. A demonstração dos documentos e do Jaccard pressupõe que esse desfazer restaure o conteúdo original. O segundo também termina com o documento original. Não fazer substituição permanente antes da comparação.

## Apresentador 1 — início: do cadastro à linha editável

Abrir **nesta ordem**, sem percorrer o arquivo inteiro:

| Ordem | Arquivo | Linhas para mostrar | O que apontar na tela |
|---:|---|---|---|
| 1 | `main.py` | 3–7 | Um ponto de entrada curto que chama o console; a lógica fica em `dominio/` e `tads/` |
| 2 | `dominio/catalogo.py` | 13–27, 44–56 | Registro `Documento` e cadastro; ID, título, autor, data, contagem e criação |
| 3 | `tads/lista_dupla.py` | 14–25, 55–79, 113–127 | Invariantes `anterior`/`proximo`; inserção muda referências e cursor; subir/descer navegam em O(1) |
| 4 | `dominio/editor.py` | 55–79 | `_registrar` empilha ação e limpa redo; inserir linha chama o TAD e registra uma ação |

**Fala base, com pausas para apontar o código:** “Este projeto é um editor em console para documentos fictícios. A pessoa cria um documento, escreve linhas, move o cursor e pode recuperar alterações. O arquivo `main.py` só inicia a interface. O cadastro guarda os metadados de cada documento, enquanto a estrutura de linhas fica separada. Nesta lista dupla, cada nó conhece o anterior e o próximo. Quando uma linha é inserida, as referências dos vizinhos são religadas e o cursor aponta para a nova linha. Subir e descer usam essas referências diretamente, com custo constante. No editor, a ação é registrada para permitir desfazer; uma nova edição também limpa a pilha de refazer. Assim chegamos da entrada do usuário à alteração controlada do documento.”

**Transição:** “Depois de criar e navegar, precisamos garantir que uma sequência de edições possa ser revertida com segurança.”

## Apresentador 2 — meio: ações reversíveis e versões

Abrir **nesta ordem**:

| Ordem | Arquivo | Linhas para mostrar | O que apontar na tela |
|---:|---|---|---|
| 1 | `dominio/editor.py` | 192–220 | Busca a palavra inteira, conta trocas e registra todas as linhas alteradas em um único `Lote` |
| 2 | `dominio/editor.py` | 222–269 | Comandos entram na fila, saem em FIFO; falha reverte ações e limpa a fila; desfazer/refazer transferem ação entre pilhas |
| 3 | `dominio/persistencia.py` | 98–125, 139–158 | Snapshot numerado em `.txt` e metadados `.json`; leitura valida existência e restauração lê a versão salva |

**Fala base:** “A busca usa a mesma regra de palavra do editor inteiro. Ao substituir, percorremos as linhas e contamos apenas a palavra completa; `casado` não vira `larado`. As linhas alteradas entram em um lote, então um único desfazer reverte todas as trocas. A macro guarda comandos numa fila e os executa na ordem em que entraram. Se algum comando falha, o editor reverte o que já fez e restaura o cursor. As duas pilhas guardam, respectivamente, o que pode ser desfeito e o que pode ser refeito. Além do histórico da sessão, salvamos versões numeradas em disco. Cada versão guarda o texto e metadados, podendo ser listada e restaurada depois de reabrir o programa. Isso dá ao usuário uma forma curta de corrigir agora e outra forma persistente de recuperar um estado anterior.”

**Transição:** “Com o texto estável, podemos analisar seu vocabulário e explicar as escolhas de desempenho.”

## Apresentador 3 — fim: vocabulário, evidência e recomendação

Abrir **nesta ordem**:

| Ordem | Arquivo | Linhas ou páginas para mostrar | O que apontar na tela |
|---:|---|---|---|
| 1 | `dominio/texto.py` | 15–17, 20–50 | Uma regra de palavras: letras Unicode, hífen interno, `casefold` e NFC; acentos são preservados |
| 2 | `dominio/analise.py` | 29–51, 85–116 | Hash conta termos; Conjunto forma vocabulário e Jaccard; BST e hash indexam palavras para autocompletar |
| 3 | `benchmark/resultados/ordenacao.csv` | 32–36 | 50.000 registros aleatórios: Insertion 486.084,6726 ms; Quick 619,9659 ms; Merge 973,6967 ms |
| 4 | `benchmark/resultados/bst_desbalanceamento.csv` | 6–7 | Com 5.000 chaves, altura 5.000 ordenada e 30 aleatória; não confundir medição com garantia geral |
| 5 | `relatorio/relatorio_tecnico.pdf` | páginas 8–9 | Gráfico/altura da BST e resposta ENADE: hash para contagem exata; índice ordenado balanceado para prefixos em escala |

**Fala base:** “Todas as análises começam com a mesma tokenização. Ela preserva acentos, mas normaliza formas Unicode equivalentes. A tabela hash soma frequências, formando o modelo bag-of-words. O Conjunto remove repetições para comparar documentos: nos nossos textos fictícios, a interseção tem 10 palavras e a união 21, então Jaccard é 10 dividido por 21. Para sugerir prefixos em ordem, a BST tem vantagem estrutural; a hash precisa examinar suas chaves. Nos dados medidos, com 50 mil registros aleatórios, o Quick levou cerca de 620 milissegundos, enquanto o Insertion levou cerca de 486 segundos. A BST simples também mostrou um risco: inserindo cinco mil chaves ordenadas, sua altura chegou a cinco mil. Para um dicionário muito maior, nossa recomendação é hash para frequência e busca exata, com índice ordenado balanceado para prefixos. A AVL foi recomendada como possibilidade, mas não foi implementada.”

**Fechamento antes das perguntas:** “Essas escolhas combinam funcionamento demonstrado, custos teóricos e medições do projeto real. Agora podemos mostrar qualquer trecho solicitado.”

## Reserva para a arguição: abrir só se perguntarem

| Tema sorteado | Arquivo e linhas | Resposta curta a sustentar no código |
|---|---|---|
| Pilha e fila próprias | `tads/pilha.py` 35–46; `tads/fila.py` 42–60 | Pilha é LIFO para undo; fila é FIFO para macro |
| Colisão de hash | `tads/tabela_hash.py` 50–80 | Dispersão polinomial 31; colisões ficam na cadeia; carga acima de 0,75 dispara redimensionamento |
| BST e prefixo | `tads/arvore_bst.py` 163–193 | Altura mede o caminho; prefixo percorre uma faixa em ordem; BST simples pode degenerar |
| Quick e Merge | `algoritmos/ordenacao.py` 48–77, 81–104 | Quick usa pivô central e partição em três vias; Merge usa auxiliar O(n) e é estável |
| Pré-condição e estado | `tads/lista_dupla.py` 55–61, 80–96; `testes/test_lineares.py` | Índice inválido gera `PrecondicaoErro`; testar extremos sem corromper referências |
| Falha de macro | `dominio/editor.py` 230–253; `testes/test_fluxo_edicao.py` | Fila executa; ações já feitas são revertidas; cursor volta ao ponto anterior |
| Troca pequena ao vivo | Arquivo que o professor indicar e teste relacionado | Confirmar pré/pós-condições, alterar apenas a regra pedida, rodar teste e descrever o efeito |

## Verificação do ensaio real

Registrar depois do ensaio: nomes dos participantes, confirmação do professor para três pessoas, data, SHA defendido, tempo efetivo de cada bloco, perguntas sorteadas e resultado dos testes. Se a arguição não for igualmente distribuída, ajustar a expectativa de 400 segundos por pessoa sem ultrapassar **20 minutos para o grupo**. O quarto integrante continua sujeito à regra do §9 até que haja uma exceção expressa.
