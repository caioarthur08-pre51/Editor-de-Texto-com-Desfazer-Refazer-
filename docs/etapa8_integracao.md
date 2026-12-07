# Etapa 8 — integração e qualidade (Caio Rocha)

Data da verificação: 07/12/2026. Base integrada: `4843728` na branch `codex/implementacao-inicial`, após os merges dos PRs #2 (Etapa 4), #3 (Etapa 5), #4 (Etapa 6) e #5 (Etapa 7). Esta etapa foi executada pelo Codex sob direção de Caio; os commits do assistente não são contribuição pessoal de programação de Caio.

## Como reproduzir

No diretório raiz do repositório, com Python 3.9 ou superior:

```powershell
python main.py
python -m unittest discover -s testes -v
python -m exemplos.preparar
python -c "from dominio.console import executar; executar('exemplos_saida')"
```

O README descreve a instalação opcional para gráficos e relatório. O editor, a demonstração e a suíte de testes não exigem pacotes externos. Para conferir apenas a interface de ponta a ponta: `python -m unittest testes.test_console_integracao -v`.

## O que foi executado

1. Quatro PRs revisados foram mesclados sequencialmente na branch de integração; a suíte da base teve 134 testes, com 133 aprovados e um teste NFC ignorado.
2. `testes/test_console_integracao.py` inicia `main.py` como processo real, em diretório temporário sem dados prévios, usando Python com `-S` (sem pacotes instalados no ambiente do usuário). Percorre as opções **0 a 28**: cadastro e exclusão, edição e cursor, clipboard, macro, undo/redo, localizar/substituir, estatísticas e matriz, comparação de vocabulários, BFS/DFS, autocompletar e corretor, ordenação e busca, versões e salvamento. Um segundo processo reabre o catálogo, texto e versão. O teste verifica respostas visíveis e arquivos persistidos. O texto é fictício.
3. `py -V:Astral/CPython3.12.13 -S -m unittest discover -s testes -q` passou com **135 testes: 134 aprovados, 1 ignorado**. O ambiente também dispõe de Python 3.14.3; a execução com 3.12 sem `site` demonstra compatibilidade com versão anterior e independência de bibliotecas externas no núcleo. A versão mínima 3.9 declarada no README não foi testada neste computador.
4. `python -m exemplos.preparar` gerou dois documentos em `exemplos_saida/`, pasta ignorada pelo Git. Após recarga do disco: documento 1 com 23 palavras, documento 2 com 14, `casa` aparece 2 vezes no primeiro, união 21, interseção 10 e Jaccard **0,4762**. Esses números coincidem com o teste independente `testes/test_exemplo_preparar.py` e os valores citados no relatório existente.
5. Nos TADs lineares, BST, hash, Conjunto e grafo há testes de vazio, capacidade, elemento ausente, colisões, cursor nas bordas e pré-condições. As propriedades públicas `capacidade` da lista estática e hash receberam pós-condições explícitas. A varredura em `tads/`, `algoritmos/` e `dominio/` não encontrou `append`, `pop`, `insert`, `sorted`, `list.sort`, `deque`, `heapq`, `queue`, `set` ou `dict` como operações das estruturas centrais. `main.py` apenas chama a interface.

## Limites observados

- `test_acento_decomposto_equivale_ao_composto` está explicitamente ignorado: a tokenização não normaliza letras decompostas para NFC. Os casos exigidos e documentados (maiúsculas, acento composto, hífen e separadores) passaram. A equipe deve manter essa limitação explícita ou corrigir tokenização, busca e substituição em conjunto.
- O benchmark completo da Etapa 6 possui CSVs e gráficos, mas não foi repetido nesta etapa: os métodos quadráticos com 50.000 itens levam muitos minutos. A conferência e os limites dos dados constam de `docs/etapa9_auditoria.md`.
- A execução automatizada confirma o comportamento do console. Cada integrante ainda precisa demonstrar domínio individual do código e registrar suas próprias mudanças conforme o PDF.

## Encaminhamento

A Etapa 9 usa as provas acima para conferir cada um dos 15 requisitos e os quatro produtos. As pendências de relatório e autoria estão registradas no checklist, para as Etapas 10 e 11. A defesa oral permanece para a Etapa 12, baseada na versão final efetiva.
