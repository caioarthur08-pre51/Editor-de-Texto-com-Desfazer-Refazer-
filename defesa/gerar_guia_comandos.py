"""Gera o guia Markdown da sequência prática usada pelos seis PDFs."""

from pathlib import Path

from defesa.comandos import COMANDOS, PREPARO


DESTINO = Path(__file__).resolve().parents[1] / "docs" / "etapa12_comandos_por_cor.md"


def gerar():
    partes = [
        "# Etapa 12 — sequência prática por cor",
        "",
        "Este guia vale para o caderno de defesa e para o de embasamento aprofundado "
        "de cada cor. **Ordem única: amarelo → laranja → azul**, no mesmo processo do editor. "
        "Não há nomes nos cadernos; cada cor recebe o estado deixado pela anterior.",
        "",
        "## Preparação antes do relógio",
        "",
        "Na raiz do repositório, com `main.py`, execute **uma única vez**:",
        "",
        "```powershell",
        *PREPARO,
        "```",
        "",
        "Abra previamente `main.py`, os módulos indicados, os CSVs e o relatório nas "
        "páginas 8–9. Deixe um **segundo PowerShell na raiz do repositório** para "
        "ler o arquivo salvo sem fechar o editor. Os exemplos são fictícios; o documento 1 contém três linhas, "
        "23 palavras e duas ocorrências de `casa`. O documento 2 permite comparar "
        "vocabulários. Não reinicie o console entre as cores e não repita `preparar` "
        "durante o ensaio: isso recriaria o estado de demonstração.",
        "",
        "Cada seta `->` abaixo significa **responder ao próximo prompt do menu**. "
        "Só `python ...` e `Get-Content ...` são comandos do PowerShell. As janelas "
        "são de 80 segundos; a reserva de ações é um alvo, não um tempo observado. "
        "Leia apenas a fala do caderno correspondente, execute os comandos no "
        "mesmo intervalo e aponte o trecho de código indicado. O tempo que sobra "
        "cobre a explicação pausada e a passagem de tela.",
        "",
    ]
    detalhes = {
        "AMARELO": ("0:00–6:40", "Seleciona e edita o documento 1; entrega as três linhas originais após o undo."),
        "LARANJA": ("6:40–13:20", "Recebe o documento 1 aberto; demonstra lotes e persistência; devolve o texto original salvo."),
        "AZUL": ("13:20–20:00", "Recebe o mesmo documento 1; analisa sem alterá-lo e encerra a exposição."),
    }
    for cor, passos in COMANDOS.items():
        periodo, passagem = detalhes[cor]
        partes += [f"## {cor.title()} — {periodo}", "", passagem, "",
                   "| Janela | Ações no menu ou PowerShell | Efeito visível e utilidade | Arquivo aplicado | Até para ações |",
                   "|---|---|---|---|---:|"]
        for passo in passos:
            celulas = (passo["janela"], passo["entrada"], passo["efeito"],
                       passo["codigo"], f"{passo['segundos']} s")
            partes.append("| " + " | ".join(celulas) + " |")
        partes += ["", f"**Passagem:** {passagem}", ""]
    partes += [
        "## Conferência do resultado",
        "",
        "A sequência completa foi executada em uma pasta temporária, sem falhas "
        "de pré-condição: a macro informou dois comandos, `casa` apareceu duas "
        "vezes, a substituição contou duas trocas e a comparação retornou "
        "Jaccard `0,4762`. `documento_1.txt` terminou idêntico ao exemplo inicial. "
        "Isso verifica o fluxo funcional, **não** mede o tempo de fala e digitação. "
        "Cronometre o ensaio humano. Depois de 20:00, use `0` para salvar e sair.",
        "",
        "A lista de arquivos acima indica onde cada comando é tratado: "
        "`dominio/console.py` recebe a opção, os módulos de domínio aplicam a "
        "regra, e os TADs mantêm o estado. Os CSVs e o relatório são evidências "
        "do benchmark, não arquivos modificados pelos comandos do menu.",
        "",
    ]
    DESTINO.write_text("\n".join(partes), encoding="utf-8")
    return DESTINO


if __name__ == "__main__":
    print(gerar())
