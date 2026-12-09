# Etapa 12 — preparação verificável da defesa

Esta página registra a preparação feita sobre o código e relatório publicados na `main` em `dd1b25d` em 08/12/2026. Os cadernos coloridos da defesa usam essa revisão; quando o código ou o relatório mudar, conferir novamente linhas, números e falas. O prompt final e o registro de ensaio dependem da versão entregue e da participação efetiva.

## Portão da versão final

| Verificação | Evidência observada | Situação |
|---|---|---|
| 15 itens do núcleo | `MATRIZ_REQUISITOS.md`, seção 1 do relatório e `testes/` mapeiam módulos, funções e testes; o console percorre opções 0–28 | Implementado; revalidar no commit entregue |
| Complementares | `Editor.localizar/substituir_todas` conta ocorrências e desfaz o lote; `Persistencia.salvar_versao/listar_versoes/restaurar_versao` persiste versões | Duas implementadas; o histórico de versões, por si, cobre a única complementar exigida para quatro integrantes no §2 do PDF |
| Testes | `py -V:Astral/CPython3.12.13 -m unittest discover -s testes -q` | 142 aprovados, nenhum ignorado nesta revisão |
| Benchmark | `benchmark/resultados/ordenacao.csv`, `busca.csv`, `prefixo.csv`, `bst_desbalanceamento.csv` e dois PNGs | Respectivamente 45, 12, 6 e 6 linhas de dados; números conferidos na Etapa 11 |
| Relatório | `relatorio/relatorio_tecnico.docx` e `.pdf` | 11 páginas; seção de NFC e 142 testes atualizada; rever após alterações pessoais |
| Autoria | `CONTRIBUICOES.md` e `git log --format="%h %an %s"` | Guilherme, Letícia e Larissa têm commits técnicos. Caio tem direção e merges, mas ainda não há commit técnico pessoal comprovado |
| Revisão de entrega | [PRs #11 a #14](https://github.com/caioarthur08-pre51/Editor-de-Texto-com-Desfazer-Refazer-/pull/14) | Código, relatório e preparação publicados na `main` em `dd1b25d`; revalidar após eventual commit pessoal e atualização do relatório |
| Composição | PDF §2 versus equipe real | PDF atribui cinco pessoas ao Grupo 2; o coordenador informou que o professor já autorizou quatro fora do PDF. Para quatro, o §2 exige uma complementar; o histórico de versões satisfaz essa exigência, e localizar/substituir foi entregue adicionalmente |
| Ensaio e presença | PDF §9 e confirmação informada pelo coordenador | O coordenador informou autorização do professor para três pessoas e 20 minutos de apresentação antes das perguntas. Os cadernos usam só as cores; registrar um simulado real |

O PDF determina cerca de 20 minutos: 5 de demonstração, 7 de apresentação técnica e 8 de arguição individual. O horário da defesa ainda não consta nas fontes disponíveis. A entrega final está indicada para 09/12/2026 às 23:59.

O [roteiro 5 + 7 + 8](etapa12_roteiro_20min.md) preserva a distribuição descrita no PDF para consulta. Seus 400 segundos por pessoa eram uma média que incluía a arguição; não correspondem ao formato confirmado depois pelo coordenador.

O coordenador confirmou autorização do professor para **400 segundos de apresentação preparada para cada uma das três pessoas**, sem incluir perguntas. O [roteiro por cores](etapa12_apresentacao_400s.md), o [guia de comandos](etapa12_comandos_por_cor.md) e os PDFs em `output/pdf/` trazem falas, entradas do menu, ações, arquivos e linhas em sequência, somando 20 minutos de exposição antes da arguição. Os cadernos identificam somente amarelo, laranja e azul, nessa ordem; a atribuição de pessoas permanece em [registro separado](etapa12_atribuicao_cores.md). A duração das perguntas continua sob definição do professor.

Há também três cadernos `Defesa oral com embasamento aprofundado - [Cor].pdf` em `output/pdf/`. Eles mantêm exatamente os cinco intervalos de 80 segundos por cor e as operações do roteiro, mas explicam nas falas os fundamentos de Python, invariantes, custos e limitações pertinentes. Cada intervalo traz uma estimativa de leitura a 80 palavras por minuto e o restante previsto para tela e pausas. O mapa de código acrescenta material de estudo e arguição; não é uma segunda fala dentro dos 400 segundos. O tempo efetivo continua dependente do ensaio humano.

## Percurso funcional verificado

O [roteiro por cores](etapa12_apresentacao_400s.md) é o caminho recomendado para os 20 minutos preparados. Ele usa dois documentos fictícios de `exemplos/preparar.py`. Executei a sequência funcional no console em pasta temporária: macro de duas operações, desfazer, duas ocorrências localizadas e substituídas, versão lida, Jaccard **10/21 = 0,4762**, BFS e autocompletar. Nenhuma operação falhou. O tempo de digitação e fala ainda não foi medido com pessoas; os blocos são metas de ensaio, não resultados observados.

## Arguição individual: ensaiar sem atribuir perguntas fixas

O professor escolhe as perguntas e sua duração. Cada participante deve explicar **todo** o código, inclusive os trechos dos outros blocos. Usar `GUIA_REPERTORIO.md` para percorrer os módulos e as perguntas; no simulado, distribuir perguntas entre as três pessoas, localizar o código e executar um teste curto quando for útil.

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
| Amarelo | A preencher após participação real | | | | |
| Laranja | A preencher após participação real | | | | |
| Azul | A preencher após participação real | | | | |

Quando houver commit final, aceite da revisão e ao menos um simulado real, atualizar os PDFs e produzir o prompt final com o SHA de entrega, evidências observadas e ajustes de tempo. Não declarar presença, resposta ou domínio de quem ainda não participou.
