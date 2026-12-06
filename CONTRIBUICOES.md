# Registro de contribuições efetivas

Atualizar à medida que cada etapa tiver evidência verificável. A tabela é uma ferramenta de conferência; nomes no plano não substituem commits próprios nem domínio do código. Não registrar atividade que não ocorreu. Distinguir etapa planejada, PR em revisão e mudança integrada.

| Integrante | Etapa | Mudança concreta feita pela pessoa | Arquivos/funções | Commit próprio | Teste ou demonstração |
|---|---:|---|---|---|---|
| Caio Rocha | 1 | Definiu a equipe de quatro integrantes, o repositório e as duas funcionalidades complementares; confirmou a distribuição atual do Notion e coordenou a auditoria inicial de requisitos. A implementação e a documentação da etapa foram produzidas pelo Codex, sob sua orientação. | `PLANO_ETAPAS.md`, `MATRIZ_REQUISITOS.md`, `README.md` e arquivos associados à auditoria, com autoria de código/documentação do Codex. | Nenhum commit próprio de Caio confirmado para esta etapa; `e875805` é do Codex. | A matriz registra 22 testes passando após a auditoria inicial; a autoria pessoal das alterações ainda precisa ser demonstrada em commit próprio. |
| Caio Rocha | 9 e 12 | A registrar | A registrar | A registrar | A registrar |
| Guilherme Almeida | 2 e 3 | Documentou contratos e invariantes dos TADs lineares, BST, hash e Conjunto; ampliou testes de borda; integrou o vocabulário do documento ao corretor; produziu guia de evidências. Os commits indicam apoio de Claude Opus 5.5. | `tads/`, `dominio/catalogo.py`, `dominio/analise.py`, `dominio/console.py`, `testes/test_lineares.py`, `testes/test_indexacao.py`, `ETAPAS_2_3_GUILHERME.md` | `373573c`, `1d08aeb`, `9c68923`, `55a44ca`, `f55e3a5`, `75419a9` | 62 testes passaram após o merge `7914c66`; menu 23 verificado com documento fictício. A correção posterior `75ec953` foi feita pelo Codex, não por Guilherme. |
| Guilherme Almeida | 7 e 11 | A registrar | A registrar | A registrar | A registrar |
| Letícia Costa | 5, 10 | A registrar | A registrar | A registrar | A registrar |
| Larissa Costa | 4 | Criou testes para tokenização, matriz de letras, grafo/BFS/DFS, bag-of-words, Conjunto/Jaccard e exemplos fictícios; documentou regras textuais e percursos. O registro da branch declara apoio de Claude. | `testes/test_texto.py`, `testes/test_grafo.py`, `testes/test_analise.py`, `testes/test_busca.py`, `testes/test_exemplo_preparar.py`, `percursos_exemplo.py`, `etapa4_registro.md` | `faac8c5`, `85338c4`, `9b11c46`, `75d9608`, `e73be4e`, `4d3b030`, `079c3ae` na branch `etapa4-analise-textual` | PR #2 aberto, ainda não mesclado. Na revisão isolada, 98 testes passaram e 1 teste NFC foi ignorado; o script confirmou 18 vértices e 68 arestas. Restam ajustes no registro e nova verificação antes do aceite. |
| Larissa Costa | 6 e 8 | A registrar | A registrar | A registrar | A registrar |

Antes da entrega, substituir todas as células “A registrar”, conferir o histórico com `git log --format="%h %an %s"` e atualizar a seção de divisão de tarefas do relatório técnico PDF. A etapa 12 só ocorre depois do aceite do projeto e da preparação da defesa baseada na versão real.

A Etapa 5 foi informada como concluída no Notion, mas em 06/12/2026 ainda não havia branch, PR ou commit de Letícia visível no remoto. Registrar sua contribuição após a publicação e revisão dessa evidência, sem confundir conclusão declarada com integração validada.
