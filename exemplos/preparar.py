"""Cria dois documentos inteiramente fictícios em pasta isolada para a defesa."""

from pathlib import Path
from dominio.editor import Editor
from dominio.persistencia import Persistencia
from dominio.analise import comparar, bag_of_words


def preparar(pasta=Path("exemplos_saida")):
    pasta = Path(pasta)
    editor = Editor()
    primeiro = editor.criar_documento("Jardim de Palavras", "Autora Exemplo")
    editor.inserir_linha("A casa azul guarda uma árvore e uma história.")
    editor.inserir_linha("A árvore cresce perto da casa.")
    editor.enfileirar_macro("inserir", "O texto reúne palavras no jardim.")
    editor.enfileirar_macro("alterar", "O texto reúne palavras e ideias no jardim.")
    editor.executar_macro()
    armazenamento = Persistencia(pasta)
    armazenamento.salvar_versao(editor)
    segundo = editor.criar_documento("Cidade de Ideias", "Autor Exemplo")
    editor.inserir_linha("A cidade reúne ideias, ciência e texto.")
    editor.inserir_linha("Uma casa perto da cidade guarda memória.")
    armazenamento.salvar(editor)
    uniao, intersecao, _, jaccard = comparar(primeiro, segundo)
    print(f"Documentos fictícios salvos em {pasta.resolve()}")
    print(f"Documento 1: {primeiro.numero_palavras} palavras; 'casa' = {bag_of_words(primeiro).obter('casa')}")
    print(f"Documento 2: {segundo.numero_palavras} palavras")
    print(f"União {len(uniao)}, interseção {len(intersecao)}, Jaccard {jaccard:.4f}")
    return editor


if __name__ == "__main__":
    preparar()
