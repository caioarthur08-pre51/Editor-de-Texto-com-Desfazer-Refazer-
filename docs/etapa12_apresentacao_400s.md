# Defesa oral — apresentação preparada de 400 segundos por pessoa

**Estado deste roteiro:** baseado no código publicado na `main` em `dd1b25d`. O coordenador confirmou que o professor autorizou três participantes e **20 minutos de apresentação preparada antes das perguntas**. Os blocos são identificados apenas pelas cores **amarelo, laranja e azul**, nessa ordem. Cada bloco reserva **6 minutos e 40 segundos de fala, demonstração e troca de telas**. Os três blocos somam 20 minutos. Perguntas vêm depois e não entram nos 400 segundos. A [sequência de comandos](etapa12_comandos_por_cor.md) usa o mesmo console, sem reinício entre as cores. Ninguém ensaiou este texto em voz alta ainda; os intervalos são metas para o primeiro ensaio.

**Registro da divergência:** o §9 de `Trabalho Final - Estrutura de Dados.pdf` descreve cerca de 20 minutos **incluindo** 5 de demonstração, 7 de explicação técnica e 8 de arguição e pede todos os integrantes presentes. A confirmação do professor foi informada pelo coordenador em 08/12/2026; a duração das perguntas continua sem definição. O [roteiro original 5 + 7 + 8](etapa12_roteiro_20min.md) permanece arquivado para consulta, mas este é o formato confirmado para preparar a exposição.

## Preparar a tela antes de começar

1. Abrir o código da revisão realmente entregue; conferir o SHA e atualizar as linhas desta página se houver mudanças.
2. Gerar os documentos fictícios em uma pasta nova e iniciar o console **antes do relógio**:

   ```powershell
   python -c "from exemplos.preparar import preparar; preparar('dados_defesa_ensaio')"
   python -c "from dominio.console import executar; executar('dados_defesa_ensaio')"
   ```

3. Deixar abertas as abas na ordem indicada em cada bloco, os CSVs em zoom legível, o PDF técnico nas páginas 8–9 e um **segundo PowerShell na raiz** para ler o arquivo salvo sem fechar o editor. Testar o compartilhamento de tela, fonte e troca entre janelas.
4. Guardar o estado original para a comparação: documento 1 tem **23 palavras**, `casa` ocorre **2 vezes**, documento 2 tem **14 palavras**, `|A ∩ B| = 10`, `|A ∪ B| = 21`, Jaccard **0,4762**. As edições de demonstração serão desfeitas antes de comparar.
5. Cronometrar cada ensaio. Ler pausadamente, apontar só as linhas indicadas e deixar as saídas na tela pelo tempo previsto. Se o bloco sobrar ou ultrapassar, ajustar a quantidade de fala e de operações após observar o tempo real; não presumir que o texto sozinho dura 400 segundos.

As falas deste roteiro têm, respectivamente, cerca de **292, 304 e 306 palavras**. A 80 palavras por minuto, a leitura ocuparia aproximadamente **3min39s, 3min48s e 3min50s**. Sobram cerca de 3min01s, 2min52s e 2min50s por cor para comandos, apontamentos e pausas. O [guia de comandos](etapa12_comandos_por_cor.md) reserva parte desse tempo por janela; os cadernos aprofundados têm contagens próprias. São estimativas de planejamento, não tempos medidos.

## Relógio único e passagem de palavra

| Relógio do grupo | Pessoa | Sentido para quem assiste | Resultado visível ao final |
|---|---|---|---|
| 0:00–6:40 | Amarelo | **Início:** problema, organização do documento, linha e cursor | Documento 1 aberto; linha editada e desfeita; conteúdo original restaurado |
| 6:40–13:20 | Laranja | **Meio:** macro, undo/redo, busca/substituição e versão salva | Macro e substituição revertidas; versão 1 consultada; conteúdo original preservado |
| 13:20–20:00 | Azul | **Fim:** texto analisado, estruturas, benchmarks e decisão técnica | Jaccard, grafo, sugestões, CSVs e conclusão exibidos |
| Depois de 20:00 | Professor e integrantes autorizados | Perguntas individuais, em tempo definido pelo professor | Cada resposta sustentada no código e nos testes |

As cinco janelas de **1 minuto e 20 segundos** em cada bloco servem como marcas de ensaio. O texto entre aspas é o que a pessoa pode falar. A ação entre parênteses é executada no mesmo intervalo; ela não deve ser lida em voz alta. Cada apresentador faz uma passagem curta para o próximo, sem reiniciar a explicação.

O [guia de comandos por cor](etapa12_comandos_por_cor.md) detalha a entrada exata no menu, o resultado observável, os arquivos envolvidos e a reserva de tempo em cada janela. Prepare os dados antes de 0:00 e **não reinicie o console** nas passagens amarelo → laranja → azul.

## Amarelo — do documento à edição de uma linha (0:00–6:40)

**Abrir os arquivos nesta ordem.** Em cada arquivo, selecionar apenas os trechos abaixo e apontar o elemento citado.

| Ordem | Arquivo | Linhas exatas | Finalidade |
|---:|---|---|---|
| 1 | `main.py` | 3–7 | Mostrar que o ponto de entrada chama a interface |
| 2 | `dominio/catalogo.py` | 13–27; 44–55 | Mostrar metadados, TADs por documento, ID e validação de cadastro |
| 3 | `tads/lista_dupla.py` | 14–25; 55–79; 113–127 | Mostrar invariantes, religação de nós, cursor e navegação |
| 4 | `dominio/editor.py` | 55–78 | Mostrar como uma inserção produz uma ação reversível |

**0:00–1:20 — apresentar o problema e abrir o primeiro documento.** (No console, opção `2`, selecionar ID `1`, depois opção `5`.) “Este editor usa estruturas de dados para escrever, desfazer e analisar documentos. Abrimos Jardim de Palavras, um texto fictício salvo. A seta identifica o cursor. A interface de console mostra o funcionamento interno: `main.py` apenas inicia o menu; regras de edição e estruturas ficam em módulos separados. Agora veremos como o documento organiza suas linhas.”

**1:20–2:40 — mostrar o cadastro.** (No console, opção `2` e `Enter` para listar sem trocar o ativo; abrir `dominio/catalogo.py`.) “A lista mostra dois documentos com IDs e contagens próprios. Cada `Documento` mantém metadados, lista de linhas, duas pilhas, fila e próxima versão. O cadastro rejeita título ou autor vazio e capacidade esgotada antes de inserir; o ID avança só após sucesso. Assim, selecionar outro documento não mistura textos ou históricos. Esses campos explicam as estruturas mostradas a seguir.”

**2:40–4:00 — explicar a lista dupla.** (No console, `6` com `Linha de ensaio.`, depois `5`; abrir `tads/lista_dupla.py`, linhas 55–79.) “Inserimos uma linha e a seta passa a apontar para ela. Na lista dupla, cada nó guarda anterior e próximo. O código trata vazio, começo, fim e meio; no meio, religa os dois vizinhos ao novo nó. Depois atualiza tamanho e cursor. Essas ligações recíprocas são o motivo de a quarta linha aparecer sem perder as três anteriores.”

**4:00–5:20 — demonstrar o cursor.** (No console, `9`, `5`, `10`, `5`; voltar ao código, linhas 113–127.) “Subimos e descemos; a seta muda, mas o texto não. `ListaDupla.subir` segue `anterior`; `descer` segue `proximo`, atualizando o índice. Como o vizinho já está ligado ao nó, cada passo custa O(1). Buscar uma linha distante exigiria percorrer a lista. Nos extremos, sem vizinho, a operação é rejeitada. Essa navegação bidirecional torna útil a lista dupla no editor.”

**5:20–6:40 — ligar a estrutura ao undo e entregar o meio.** (Abrir `dominio/editor.py`, linhas 55–78; no console, `14` e `5`.) “A linha inserida antes agora desaparece com um único desfazer. Em `editor.py`, a inserção gera uma ação com posição, texto e cursor. `_registrar` põe a ação na pilha de undo, reconta palavras e limpa redo. A listagem volta às três linhas originais. Assim, mostramos entrada, cadastro, lista e edição reversível; o próximo bloco tratará várias ações como um lote.”

## Laranja — da macro à recuperação persistente (6:40–13:20)

**Abrir os arquivos nesta ordem.**

| Ordem | Arquivo | Linhas exatas | Finalidade |
|---:|---|---|
| 1 | `tads/fila.py` | 42–60 | Entrada no fim e saída no começo: FIFO |
| 2 | `dominio/editor.py` | 222–254; 256–269 | Execução, reversão por falha, lote e transferência entre pilhas |
| 3 | `tads/pilha.py` | 35–46 | Topo LIFO, usado por undo e redo |
| 4 | `dominio/editor.py` | 192–220 | Localização/substituição completa, contagem e lote único |
| 5 | `dominio/persistencia.py` | 98–125; 139–158 | Versões numeradas em disco, leitura e restauração |

**6:40–8:00 — montar e executar uma macro curta.** (Abrir `tads/fila.py`; no console, `16` -> `inserir` -> `Linha de ensaio.`, outro `16` -> `alterar` -> `Linha de ensaio revisada.`, depois `17` e `5`.) “Enfileiramos inserir e depois alterar. A fila põe cada comando no fim e retira do começo: FIFO. Por isso, alterar encontra a linha recém-criada. A saída exibe só a versão revisada. O menu prepara as operações, e `executar_macro` aplica as duas na ordem; trocar essa ordem mudaria o resultado.”

**8:00–9:20 — mostrar lote, pilhas e rollback.** (Abrir `dominio/editor.py`, linhas 230–269, depois `tads/pilha.py`; no console `14`, `5`, `15`, `5`, `14`, `5`.) “Cada comando executado vira uma ação. No sucesso, todas formam um `Lote`: um desfazer remove a macro inteira, e refazer a reaplica. Voltamos a desfazer para restaurar o exemplo. Se um comando falhar, o código limpa a fila, reverte o que já executou e restaura o cursor. As pilhas operam em LIFO: a última ação volta primeiro. Desfazer transfere a ação para redo; refazer faz o caminho inverso. Nova edição limpa redo.”

**9:20–10:40 — localizar e substituir com contagem.** (Abrir `dominio/editor.py`, linhas 192–220; no console, `18` -> `casa`, `19` -> `casa` -> `lar`, `5`, `14`, `5`.) “A busca encontra `casa` duas vezes. A troca por `lar` confirma duas substituições em linhas distintas. O editor usa palavras inteiras, conta cada ocorrência e registra as linhas alteradas num só lote. Um desfazer recupera ambas. Isso permite corrigir um termo repetido com contagem verificável e sem perder o texto anterior.”

**10:40–12:00 — mostrar a versão salva.** (Abrir `dominio/persistencia.py`, linhas 98–125 e 139–158; no console opção `27`, versão `1`, responder `n` para não restaurar.) “Undo guarda o histórico da sessão. A versão salva persiste depois que o programa fecha. A versão número um já existe no exemplo; lemos seu conteúdo sem restaurar. O código grava um arquivo `.txt` com as linhas e um `.json` com número, data e contagens. Na leitura, exige ambos. Restaurar uma versão aplicaria um lote que ainda pode ser desfeito na sessão. Agora mantemos o texto original para a comparação entre documentos.”

**12:00–13:20 — fechar o meio e passar ao fim.** (No console, `28` e `5`; no segundo PowerShell, `Get-Content .\\dados_defesa_ensaio\\documento_1.txt`.) “Salvamos o catálogo e vemos o texto também no arquivo `.txt`: o resultado não existe só na memória. A fila preservou a ordem da macro; as pilhas reverteram o lote e as duas substituições; a versão numerada continuou disponível em disco. O documento voltou ao exemplo original. Entregamos esse mesmo estado ao bloco final para comparar palavras e medições.”

## Azul — da palavra à decisão técnica (13:20–20:00)

**Abrir os arquivos nesta ordem.**

| Ordem | Arquivo | Linhas exatas ou páginas | Finalidade |
|---:|---|---|---|
| 1 | `dominio/texto.py` | 15–17; 20–50 | Regra única de palavra, Unicode, hífen, normalização |
| 2 | `dominio/analise.py` | 29–51; 54–82 | Hash para frequência, Conjunto/Jaccard, ordenação e grafo |
| 3 | `dominio/analise.py` | 85–116 | Índices BST e hash do autocompletar, cache por revisão |
| 4 | `benchmark/resultados/ordenacao.csv` | 32–36 | Cinco medições com 50.000 registros aleatórios |
| 5 | `benchmark/resultados/bst_desbalanceamento.csv` | 6–7 | Altura e busca da BST em inserção ordenada e aleatória |
| 6 | `relatorio/relatorio_tecnico.pdf` | páginas 8–9 | Interpretação do benchmark e recomendação ENADE |

**13:20–14:40 — definir o que é uma palavra.** (No console, `20`; abrir `dominio/texto.py`, linhas 15–50.) “A estatística mostra 23 palavras, ranking e matriz de letras. Tudo começa na função de palavras: aceita letras Unicode e hífen interno, aplica `casefold` e NFC, mas preserva acentos. Assim, `Casa` e `casa` coincidem; `arvore` e `árvore` não. Os mesmos tokens alimentam busca, frequência, corretor e Jaccard, evitando resultados contraditórios.”

**14:40–16:00 — contar e comparar.** (Abrir `dominio/analise.py`, linhas 29–51; no console opção `21`, outro ID `2`.) “A hash produz o bag-of-words: palavra normalizada associada à frequência. O Conjunto remove repetições e forma o vocabulário. Na comparação, calculamos união, interseção e diferença do primeiro documento para o segundo. A saída mostra dez palavras comuns e vinte e uma na união. Logo, Jaccard é dez dividido por vinte e um: 0,4762. A frequência considera repetições; Jaccard considera palavras distintas. Para dois vocabulários vazios, adotamos similaridade um.”

**16:00–17:20 — grafo e dicionário.** (Apontar `dominio/analise.py`, linhas 68–82 e 85–116; no console, `22` -> `árvore`, depois `23` -> prefixo `ár` -> correção `arvore`.) “Palavras da mesma linha formam arestas; BFS e DFS partem de `árvore`. O dicionário reúne léxico fictício e palavras do documento. A BST retorna prefixos em ordem; a hash varre chaves. O corretor trata `arvore` sem acento como termo distinto. Mostramos relações e sugestões, sem alterar o texto.”

**17:20–18:40 — explicar os resultados medidos.** (No console, `24` -> campo `palavras`; apontar os dois CSVs já abertos.) “O menu executa cinco ordenações sobre os dois documentos. Nos CSVs, a mesma comparação aparece em escala maior: com cinquenta mil registros aleatórios, Quick levou cerca de 620 milissegundos e Insertion, 486 segundos. Na BST simples, cinco mil chaves ordenadas geraram altura cinco mil; aleatórias, trinta. São medições deste ambiente, não tempos garantidos em outra máquina.”

**18:40–20:00 — recomendar e concluir.** (Manter o PDF nas páginas 8–9; se houver tempo, mostrar `dominio/analise.py`, linhas 54–65.) “Para frequência e busca exata, recomendamos hash. Para prefixos em ordem, um índice ordenado é útil, mas a BST simples pode degenerar; em maior escala, recomendamos uma árvore balanceada. AVL é recomendação do estudo de caso, não código implementado. O editor também ordena palavras por frequência e ordem alfabética. O fluxo completo foi: linhas, ações reversíveis, versões, vocabulário, comparação e medição. Os testes e o relatório sustentam o que mostramos. Terminam aqui os vinte minutos preparados; seguem as perguntas do professor.”

## Perguntas após a exposição

O professor escolhe duração e destinatário das perguntas; **não reservar 160 segundos fixos dentro de cada bloco acima**. Cada participante deve saber abrir os módulos dos demais, explicar invariantes e executar um teste curto. O [guia de repertório](../GUIA_REPERTORIO.md) serve para o estudo individual. Para uma alteração ao vivo, identificar pré-condição e pós-condição, localizar o teste relacionado, editar o menor trecho possível, executar os testes e explicar o resultado. Registrar depois o SHA efetivamente defendido, tempos cronometrados, perguntas e alterações feitas. Sem ensaio, esta página é **roteiro preparado**, não ata de defesa concluída.
