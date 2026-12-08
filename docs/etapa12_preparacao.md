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

O [roteiro de ensaio de 20 minutos](etapa12_roteiro_20min.md) distribui a apresentação em início, meio e fim, com três lugares provisórios e linhas concretas do código. São **20 minutos do grupo**, não por integrante. Os 400 segundos por pessoa são uma média que inclui a arguição: 100 segundos de demonstração, 140 de explicação técnica e até 160 de perguntas se o professor distribuir o tempo igualmente. O percurso funcional do roteiro passou no console; os tempos de fala ainda não foram medidos. A presença de apenas três depende de exceção expressa à regra de todos presentes do §9.

O coordenador esclareceu depois que deseja **400 segundos de apresentação preparada para cada um dos três**, sem incluir perguntas. O [roteiro alternativo de 400 segundos](etapa12_apresentacao_400s.md) traz falas, ações, arquivos e linhas em sequência, somando 20 minutos de exposição antes da arguição. Ele depende de autorização do professor porque o §9 coloca as perguntas dentro dos cerca de 20 minutos totais; a duração ainda não definida das perguntas não resolve essa divergência. Os nomes dos três participantes serão atribuídos depois de o coordenador avaliar cada parte.

## Percurso funcional verificado

O [roteiro linear](etapa12_roteiro_20min.md) é o único caminho recomendado para os 5 minutos de demonstração e os 7 minutos técnicos. Ele usa dois documentos fictícios de `exemplos/preparar.py`. Executei a mesma sequência no console em pasta temporária: macro de duas operações, desfazer, duas ocorrências localizadas e substituídas, versão lida, Jaccard **10/21 = 0,4762**, BFS e autocompletar. Nenhuma operação falhou. O tempo de digitação e fala ainda não foi medido com pessoas; os blocos são metas de ensaio, não resultados observados.

## Arguição individual: ensaiar sem atribuir perguntas fixas

O professor sorteia quem responde; cada pessoa precisa explicar **todo** o código. Usar `GUIA_REPERTORIO.md` para percorrer os módulos e as perguntas. Em um simulado de 8 minutos com três participantes autorizados, sortear ao menos uma pergunta por pessoa e mirar até 2 minutos e 40 segundos por resposta, incluindo localização no código e teste curto. Se os quatro participarem conforme o PDF, dividir o ensaio em aproximadamente 2 minutos por pessoa.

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
