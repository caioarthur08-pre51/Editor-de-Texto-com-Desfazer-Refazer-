# Defesa oral — apresentação preparada de 400 segundos por pessoa

**Estado deste roteiro:** proposta solicitada pelo coordenador, baseada na `main` em `b440ed6`. Os três lugares são provisórios; Caio atribuirá os nomes depois de avaliar o conteúdo. Cada bloco abaixo reserva **6 minutos e 40 segundos de fala, demonstração e troca de telas**. Os três blocos somam **20 minutos de apresentação preparada do grupo**. Perguntas do professor vêm depois e não entram nos 400 segundos de ninguém. Ninguém ensaiou este texto em voz alta ainda; os intervalos são metas para o primeiro ensaio.

**Condição de uso na defesa:** o §9 de `Trabalho Final - Estrutura de Dados.pdf` descreve cerca de 20 minutos **incluindo** 5 de demonstração, 7 de explicação técnica e 8 de arguição. Também pede a presença e uma resposta individual de todos os integrantes. O formato desta página ocupa os 20 minutos antes das perguntas e prevê três dos quatro integrantes. A duração efetiva das perguntas não foi definida; isso não confirma que a apresentação poderá exceder os 20 minutos do PDF. Confirmar com o professor tanto o tempo de exposição quanto a ausência do quarto integrante. Se não houver exceção, usar [o roteiro de 20 minutos conforme o PDF](etapa12_roteiro_20min.md), não esta divisão.

## Preparar a tela antes de começar

1. Abrir o código da revisão realmente entregue; conferir o SHA e atualizar as linhas desta página se houver mudanças. Não chamar `b440ed6` de versão final caso haja merge posterior.
2. Gerar os documentos fictícios em uma pasta nova e iniciar o console **antes do relógio**:

   ```powershell
   python -c "from exemplos.preparar import preparar; preparar('dados_defesa_ensaio')"
   python -c "from dominio.console import executar; executar('dados_defesa_ensaio')"
   ```

3. Deixar abertas as abas na ordem indicada em cada bloco, os CSVs em zoom legível e o PDF técnico nas páginas 8–9. Testar o compartilhamento de tela, fonte e troca entre console e editor.
4. Guardar o estado original para a comparação: documento 1 tem **23 palavras**, `casa` ocorre **2 vezes**, documento 2 tem **14 palavras**, `|A ∩ B| = 10`, `|A ∪ B| = 21`, Jaccard **0,4762**. As edições de demonstração serão desfeitas antes de comparar.
5. Cronometrar cada ensaio. Ler pausadamente, apontar só as linhas indicadas e deixar as saídas na tela pelo tempo previsto. Se o bloco sobrar ou ultrapassar, ajustar a quantidade de fala e de operações após observar o tempo real; não presumir que o texto sozinho dura 400 segundos.

As falas têm, respectivamente, cerca de **375, 357 e 365 palavras**. A 80 palavras por minuto, a leitura ocuparia aproximadamente 4min41s, 4min28s e 4min34s, deixando perto de dois minutos por pessoa para comandos, apontamentos e pausas. Isso é uma estimativa de planejamento, não um tempo medido.

## Relógio único e passagem de palavra

| Relógio do grupo | Pessoa | Sentido para quem assiste | Resultado visível ao final |
|---|---|---|---|
| 0:00–6:40 | Apresentador 1 | **Início:** problema, organização do documento, linha e cursor | Documento 1 aberto; linha editada e desfeita; conteúdo original restaurado |
| 6:40–13:20 | Apresentador 2 | **Meio:** macro, undo/redo, busca/substituição e versão salva | Macro e substituição revertidas; versão 1 consultada; conteúdo original preservado |
| 13:20–20:00 | Apresentador 3 | **Fim:** texto analisado, estruturas, benchmarks e decisão técnica | Jaccard, grafo, sugestões, CSVs e conclusão exibidos |
| Depois de 20:00 | Professor e integrantes autorizados | Perguntas individuais, em tempo definido pelo professor | Cada resposta sustentada no código e nos testes |

As cinco janelas de **1 minuto e 20 segundos** em cada bloco servem como marcas de ensaio. O texto entre aspas é o que a pessoa pode falar. A ação entre parênteses é executada no mesmo intervalo; ela não deve ser lida em voz alta. Cada apresentador faz uma passagem curta para o próximo, sem reiniciar a explicação.

## Apresentador 1 — do documento à edição de uma linha (0:00–6:40)

**Abrir os arquivos nesta ordem.** Em cada arquivo, selecionar apenas os trechos abaixo e apontar o elemento citado.

| Ordem | Arquivo | Linhas exatas | Finalidade |
|---:|---|---|---|
| 1 | `main.py` | 3–7 | Mostrar que o ponto de entrada chama a interface |
| 2 | `dominio/catalogo.py` | 13–27; 44–55 | Mostrar metadados, TADs por documento, ID e validação de cadastro |
| 3 | `tads/lista_dupla.py` | 14–25; 55–79; 113–127 | Mostrar invariantes, religação de nós, cursor e navegação |
| 4 | `dominio/editor.py` | 55–78 | Mostrar como uma inserção produz uma ação reversível |

**0:00–1:20 — apresentar o problema e abrir o primeiro documento.** (No console, opção `2`, selecionar ID `1`, depois opção `5`.) “Este editor usa estruturas de dados em um problema concreto: escrever linhas, mover o cursor, desfazer e analisar documentos. Abrimos Jardim de Palavras, um exemplo fictício já salvo. A seta identifica a linha do cursor. A interface é de console porque o foco é o funcionamento interno. Em `main.py`, a entrada apenas chama o console; as regras de edição e os TADs ficam em módulos separados. Primeiro veremos como uma linha chega ao documento.”

**1:20–2:40 — mostrar o cadastro.** (Abrir `dominio/catalogo.py`.) “O cadastro cria cada `Documento` com ID, título, autor, data e contagem de palavras. Nele ficam também a lista de linhas, duas pilhas, uma fila e o número da próxima versão. Assim, cada documento tem seu próprio texto e histórico. A criação rejeita título vazio, autor vazio ou cadastro cheio antes de inserir. O ID avança ao concluir. Essas validações são pré-condições explícitas, e os campos daqui explicam as estruturas que aparecem nos próximos trechos.”

**2:40–4:00 — explicar a lista dupla.** (Abrir `tads/lista_dupla.py`, apontar primeiro invariantes e depois inserção.) “Cada linha é um nó ligado ao anterior e ao próximo. Os invariantes dizem que o primeiro não tem anterior, o último não tem próximo e cada ligação de ida corresponde à volta. A inserção distingue lista vazia, começo, fim e meio. No meio, o nó novo recebe seus vizinhos, e eles passam a apontar para ele. Em seguida, tamanho e cursor são atualizados. Se uma dessas referências for esquecida, a navegação deixa de ser confiável.”

**4:00–5:20 — demonstrar o cursor.** (Voltar ao console; opções `9` e `10` quando houver linha anterior e seguinte; opção `5` para mostrar a seta. Voltar ao código, linhas 113–127.) “Movemos o cursor para cima e para baixo; a seta mostra a nova posição. No código, subir troca o cursor por `anterior`, e descer por `proximo`. Ambas as operações custam tempo constante porque o vizinho já está ligado ao nó atual. Consultar um índice distante pode exigir percorrer parte da lista. É por isso que a navegação linha a linha combina com a lista dupla. Nos extremos, sem vizinho disponível, o código rejeita a operação.”

**5:20–6:40 — ligar a estrutura ao undo e entregar o meio.** (Abrir `dominio/editor.py`, linhas 55–78. No console, opção `6`, inserir `Linha de ensaio.`, mostrar com `5`, desfazer com `14` e mostrar com `5`.) “Agora inserimos uma linha de ensaio e a desfazemos. Em `editor.py`, a inserção chama a lista e gera uma ação com posição, texto e cursor. `_registrar` coloca essa ação na pilha de undo, atualiza a contagem e limpa redo. A linha desaparece com um desfazer; o exemplo original permanece. Vimos a sequência inicial: entrada, cadastro, lista e ação reversível. A próxima pessoa mostrará o que acontece quando várias ações formam um lote.”

## Apresentador 2 — da macro à recuperação persistente (6:40–13:20)

**Abrir os arquivos nesta ordem.**

| Ordem | Arquivo | Linhas exatas | Finalidade |
|---:|---|---|
| 1 | `tads/fila.py` | 42–60 | Entrada no fim e saída no começo: FIFO |
| 2 | `dominio/editor.py` | 222–254; 256–269 | Execução, reversão por falha, lote e transferência entre pilhas |
| 3 | `tads/pilha.py` | 35–46 | Topo LIFO, usado por undo e redo |
| 4 | `dominio/editor.py` | 192–220 | Localização/substituição completa, contagem e lote único |
| 5 | `dominio/persistencia.py` | 98–125; 139–158 | Versões numeradas em disco, leitura e restauração |

**6:40–8:00 — montar e executar uma macro curta.** (Abrir `tads/fila.py`; no console enfileirar com `16` o comando `inserir` e o texto `Linha de ensaio.`, depois `16`, comando `alterar`, texto `Linha de ensaio revisada.`; executar com `17`; mostrar com `5`.) “Uma macro usa uma fila própria. Enfileirar põe o comando no fim; desenfileirar retira o primeiro. Assim, a ordem de execução é a ordem de cadastro, chamada FIFO. Preparamos dois comandos: inserir uma linha de ensaio e alterar essa mesma linha. A saída mostra apenas a linha revisada. Esse caso pequeno torna visível por que a ordem importa. A fila prepara as ações; `executar_macro` é quem as aplica ao documento.”

**8:00–9:20 — mostrar lote, pilhas e rollback.** (Abrir `dominio/editor.py`, linhas 230–269, depois `tads/pilha.py`; no console `14`, `5`, `15`, `5`, `14`, `5`.) “Cada comando executado vira uma ação. No sucesso, todas formam um `Lote`: um desfazer remove a macro inteira, e refazer a reaplica. Voltamos a desfazer para restaurar o exemplo. Se um comando falhar, o código limpa a fila, reverte o que já executou e restaura o cursor. As pilhas operam em LIFO: a última ação volta primeiro. Desfazer transfere a ação para redo; refazer faz o caminho inverso. Nova edição limpa redo.”

**9:20–10:40 — localizar e substituir com contagem.** (Abrir `dominio/editor.py`, linhas 192–220; no console opção `18`, palavra `casa`; depois `19`, palavra `casa`, substituto `lar`; mostrar com `5`, desfazer com `14` e mostrar com `5`.) “Localizamos `casa`: aparece duas vezes no primeiro documento. Depois substituímos essa palavra por `lar`; o console confirma duas trocas. O código percorre as linhas, registra as alteradas e soma as ocorrências. Todas as mudanças entram em um lote, portanto um único desfazer recupera as duas linhas. A busca considera palavra inteira segundo a regra textual comum. A contagem é uma ampliação funcional concreta, visível no resultado e reversível no editor.”

**10:40–12:00 — mostrar a versão salva.** (Abrir `dominio/persistencia.py`, linhas 98–125 e 139–158; no console opção `27`, versão `1`, responder `n` para não restaurar.) “Undo guarda o histórico da sessão. A versão salva persiste depois que o programa fecha. A versão número um já existe no exemplo; lemos seu conteúdo sem restaurar. O código grava um arquivo `.txt` com as linhas e um `.json` com número, data e contagens. Na leitura, exige ambos. Restaurar uma versão aplicaria um lote que ainda pode ser desfeito na sessão. Agora mantemos o texto original para a comparação entre documentos.”

**12:00–13:20 — fechar o meio e passar ao fim.** (Manter lado a lado as saídas de `5` e `27`; apontar no código as linhas 247–253 e 256–269.) “Concluímos três responsabilidades diferentes: a fila mantém a ordem dos comandos; as pilhas recuperam alterações; os arquivos de versão guardam estados entre execuções. Um erro na macro não deixa metade do lote aplicada. Duas substituições podem ser revertidas juntas. O conteúdo do primeiro documento está novamente igual ao exemplo inicial, e a versão salva foi apenas consultada. Com esse estado controlado, a próxima parte examina palavras, relações entre elas e medições de desempenho.”

## Apresentador 3 — da palavra à decisão técnica (13:20–20:00)

**Abrir os arquivos nesta ordem.**

| Ordem | Arquivo | Linhas exatas ou páginas | Finalidade |
|---:|---|---|---|
| 1 | `dominio/texto.py` | 15–17; 20–50 | Regra única de palavra, Unicode, hífen, normalização |
| 2 | `dominio/analise.py` | 29–51; 54–82 | Hash para frequência, Conjunto/Jaccard, ordenação e grafo |
| 3 | `dominio/analise.py` | 85–116 | Índices BST e hash do autocompletar, cache por revisão |
| 4 | `benchmark/resultados/ordenacao.csv` | 32–36 | Cinco medições com 50.000 registros aleatórios |
| 5 | `benchmark/resultados/bst_desbalanceamento.csv` | 6–7 | Altura e busca da BST em inserção ordenada e aleatória |
| 6 | `relatorio/relatorio_tecnico.pdf` | páginas 8–9 | Interpretação do benchmark e recomendação ENADE |

**13:20–14:40 — definir o que é uma palavra.** (Abrir `dominio/texto.py`.) “Toda análise usa a mesma função de palavras. Ela aceita letras Unicode e hífen interno; números e pontuação separam termos. `Casa` e `casa` coincidem por `casefold`, mas `arvore` e `árvore` são distintas. NFC une formas Unicode equivalentes sem retirar acentos. Os índices preservam posições no texto original para substituir sem mexer em espaços. Uma regra comum torna comparáveis busca, frequência, corretor e Jaccard. Agora analisaremos os documentos restaurados.”

**14:40–16:00 — contar e comparar.** (Abrir `dominio/analise.py`, linhas 29–51; no console opção `21`, outro ID `2`.) “A hash produz o bag-of-words: palavra normalizada associada à frequência. O Conjunto remove repetições e forma o vocabulário. Na comparação, calculamos união, interseção e diferença do primeiro documento para o segundo. A saída mostra dez palavras comuns e vinte e uma na união. Logo, Jaccard é dez dividido por vinte e um: 0,4762. A frequência considera repetições; Jaccard considera palavras distintas. Para dois vocabulários vazios, adotamos similaridade um.”

**16:00–17:20 — grafo e dicionário.** (Apontar `dominio/analise.py`, linhas 68–82 e 85–116; no console opção `22`, origem `árvore`; depois `23`, prefixo `ár`, palavra para correção `arvore`.) “No grafo, palavras distintas da mesma linha recebem arestas; BFS e DFS percorrem a partir de `árvore`. Para autocompletar, construímos BST e hash com léxico fictício e vocabulário do documento. A BST retorna prefixos ordenados; a hash varre chaves. Editar o documento invalida o cache dos índices. O corretor trata `arvore` sem acento como outra palavra e pode sugerir uma forma conhecida. Observem as saídas, sem alterar automaticamente o texto.”

**17:20–18:40 — explicar os resultados medidos.** (Abrir os dois CSVs nas linhas indicadas e depois o PDF técnico nas páginas 8–9.) “O benchmark mediu cinco ordenações com tamanhos e ordens de entrada diferentes. Com cinquenta mil registros aleatórios, Quick levou cerca de 620 milissegundos e Insertion, cerca de 486 segundos neste ambiente. Na BST simples, cinco mil chaves ordenadas produziram altura cinco mil; inserção aleatória deu altura trinta neste ensaio. A busca depende dessa altura. Os CSVs são as medições brutas; o relatório relaciona os números às complexidades. Não extrapolamos um tempo fixo para outros computadores.”

**18:40–20:00 — recomendar e concluir.** (Manter o PDF nas páginas 8–9; se houver tempo, mostrar `dominio/analise.py`, linhas 54–65.) “Para frequência e busca exata, recomendamos hash. Para prefixos em ordem, um índice ordenado é útil, mas a BST simples pode degenerar; em maior escala, recomendamos uma árvore balanceada. AVL é recomendação do estudo de caso, não código implementado. O editor também ordena palavras por frequência e ordem alfabética. O fluxo completo foi: linhas, ações reversíveis, versões, vocabulário, comparação e medição. Os testes e o relatório sustentam o que mostramos. Terminam aqui os vinte minutos preparados; seguem as perguntas do professor.”

## Perguntas após a exposição

O professor escolhe duração e destinatário das perguntas; **não reservar 160 segundos fixos dentro de cada bloco acima**. Cada integrante autorizado a participar deve saber abrir os módulos dos demais, explicar invariantes e executar um teste curto. O [guia de repertório](../GUIA_REPERTORIO.md) serve para o estudo individual. Para uma alteração ao vivo, identificar pré-condição e pós-condição, localizar o teste relacionado, editar o menor trecho possível, executar os testes e explicar o resultado. Registrar depois os nomes, SHA efetivamente defendido, tempos cronometrados, perguntas e alterações feitas. Sem ensaio e sem decisão do professor sobre o formato, esta página é **roteiro preparado**, não ata de defesa concluída.
