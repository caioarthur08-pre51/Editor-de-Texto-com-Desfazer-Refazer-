"""Interface em console; main.py apenas a inicia."""

import sys
from tads.erros import PrecondicaoErro
from algoritmos.ordenacao import ALGORITMOS
from algoritmos.busca import sequencial, binaria
from dominio.persistencia import Persistencia
from dominio.analise import (
    vocabulario, comparar, ranking, grafo_coocorrencia,
    autocompletar, autocompletar_hash, corrigir, construir_dicionario,
)
from dominio.texto import matriz_letras, normalizar_palavra


MENU = """
1  Criar documento            2  Listar/selecionar documentos
3  Alterar cadastro            4  Excluir documento
5  Mostrar linhas              6  Inserir linha
7  Alterar linha               8  Apagar linha
9  Subir cursor               10  Descer cursor
11 Copiar linha               12  Recortar linha
13 Colar linha                14  Desfazer
15 Refazer                    16  Macro: enfileirar comando
17 Macro: executar           18  Localizar palavra
19 Substituir com contagem    20  Estatísticas e matriz
21 Comparar documentos       22  Grafo BFS/DFS
23 Autocompletar/corretor     24  Ordenar cadastro
25 Buscar cadastro            26  Salvar versão
27 Ler/restaurar versão      28  Salvar documentos
0  Salvar e sair
"""


def _inteiro(pergunta):
    return int(input(pergunta).strip())


def _mostrar_linhas(documento):
    if len(documento.linhas) == 0:
        print("Documento vazio")
    for indice, linha in enumerate(documento.linhas):
        marca = "→" if indice == documento.linhas.indice_cursor else " "
        print(f"{marca} {indice + 1:3}: {linha}")


def executar(pasta="dados"):
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    armazenamento = Persistencia(pasta)
    editor = armazenamento.carregar()
    print("Editor de texto — Estrutura de Dados")
    while True:
        if editor.ativo is not None:
            linha = editor.ativo.linhas.indice_cursor + 1
            print(f"\nDocumento ativo: {editor.ativo.id} — {editor.ativo.titulo} | cursor: linha {linha if linha else 'nenhuma'}")
        print(MENU)
        try:
            opcao = _inteiro("Opção: ")
            if opcao == 0:
                armazenamento.salvar(editor)
                print("Documentos salvos.")
                return
            if opcao == 1:
                doc = editor.criar_documento(input("Título: "), input("Autor fictício: ") or "Autor fictício")
                print(f"Documento {doc.id} criado.")
            elif opcao == 2:
                for doc in editor.catalogo.listar():
                    print(f"{doc.id}: {doc.titulo} | {doc.autor} | {doc.numero_palavras} palavras")
                valor = input("ID para selecionar (Enter cancela): ").strip()
                if valor:
                    print(f"Selecionado: {editor.selecionar_documento(int(valor)).titulo}")
            elif opcao == 3:
                identificador = _inteiro("ID: ")
                titulo = input("Novo título (Enter mantém): ")
                autor = input("Novo autor (Enter mantém): ")
                editor.catalogo.alterar(identificador, titulo or None, autor or None)
            elif opcao == 4:
                editor.excluir_documento(_inteiro("ID: "))
            elif opcao == 5:
                _mostrar_linhas(editor._documento())
            elif opcao == 6:
                editor.inserir_linha(input("Nova linha: "))
            elif opcao == 7:
                editor.alterar_linha(input("Texto substituto: "))
            elif opcao == 8:
                print(f"Removida: {editor.apagar_linha()}")
            elif opcao == 9:
                print(editor.mover_cursor("subir"))
            elif opcao == 10:
                print(editor.mover_cursor("descer"))
            elif opcao == 11:
                print(f"Copiada: {editor.copiar_linha()}")
            elif opcao == 12:
                print(f"Recortada: {editor.recortar_linha()}")
            elif opcao == 13:
                editor.colar_linha()
            elif opcao == 14:
                editor.desfazer()
            elif opcao == 15:
                editor.refazer()
            elif opcao == 16:
                comando = input("Comando (inserir/alterar/apagar): ").strip()
                argumento = None if comando == "apagar" else input("Texto: ")
                editor.enfileirar_macro(comando, argumento)
            elif opcao == 17:
                print(f"Executados {editor.executar_macro()} comandos em lote.")
            elif opcao == 18:
                termo = input("Palavra: ")
                total = 0
                for indice, quantidade in editor.localizar(termo):
                    print(f"Linha {indice + 1}: {quantidade} ocorrência(s)")
                    total += quantidade
                print(f"Total: {total}")
            elif opcao == 19:
                termo, substituto = input("Palavra: "), input("Substituto: ")
                antes = tuple(editor._documento().linhas)
                total = editor.substituir_todas(termo, substituto)
                for indice, (original, atual) in enumerate(zip(antes, editor._documento().linhas), 1):
                    if original != atual:
                        print(f"Linha {indice}: {original!r} -> {atual!r}")
                print(f"Substituições: {total}" + (" (um desfazer reverte todas)" if total else ""))
            elif opcao == 20:
                doc = editor._documento()
                print(f"Linhas: {len(doc.linhas)} | palavras: {doc.numero_palavras} | distintas: {len(vocabulario(doc))}")
                print("Mais frequentes:")
                for item in ranking(doc):
                    print(f"  {item.palavra}: {item.frequencia}")
                print("Alfabética:", ", ".join(item.palavra for item in ranking(doc, "alfabetica")))
                print("Matriz de letras por linha (a-z):")
                for linha in matriz_letras(doc):
                    print(linha)
            elif opcao == 21:
                outro = editor.catalogo.buscar(_inteiro("Outro ID: "))
                uniao, intersecao, diferenca, indice = comparar(editor._documento(), outro)
                print(f"União: {len(uniao)} | interseção: {len(intersecao)} | diferença A-B: {len(diferenca)}")
                print("União:", ", ".join(uniao))
                print("Interseção:", ", ".join(intersecao))
                print("Diferença A-B:", ", ".join(diferenca))
                print(f"Jaccard: {indice:.4f}")
            elif opcao == 22:
                grafo = grafo_coocorrencia(editor._documento())
                origem = normalizar_palavra(input("Palavra de origem: ").strip())
                print("BFS:", " → ".join(grafo.bfs(origem)))
                print("DFS:", " → ".join(grafo.dfs(origem)))
            elif opcao == 23:
                doc = editor._documento()
                prefixo = input("Prefixo: ")
                print("BST:", ", ".join(autocompletar(doc, prefixo)))
                print("Hash (varredura):", ", ".join(autocompletar_hash(doc, prefixo)))
                _, indice_hash = construir_dicionario(doc)
                print(f"Hash: {len(indice_hash)} termos, {indice_hash.colisoes} colisões na inserção")
                print("Exemplo de colisão atual:", indice_hash.primeira_colisao())
                termo = input("Palavra para correção: ")
                existe, sugestoes = corrigir(termo, documento=doc)
                print("Conhecida" if existe else f"Desconhecida. Sugestões: {', '.join(sugestoes)}")
            elif opcao == 24:
                criterio = input("Campo (titulo/palavras): ").strip()
                if criterio not in ("titulo", "palavras"):
                    raise PrecondicaoErro("Escolha titulo ou palavras")
                campo = (lambda d: d.titulo.casefold()) if criterio == "titulo" else (lambda d: d.numero_palavras)
                for algoritmo in ALGORITMOS:
                    vetor = editor.catalogo.registros.copiar()
                    algoritmo(vetor, campo)
                    print(algoritmo.__name__, tuple((d.id, d.titulo, d.numero_palavras) for d in vetor))
            elif opcao == 25:
                titulo = input("Título exato: ").casefold()
                vetor = editor.catalogo.registros.copiar()
                print("Sequencial:", sequencial(vetor, titulo, lambda d: d.titulo.casefold()))
                ALGORITMOS[-1](vetor, lambda d: d.titulo.casefold())
                print("Binária:", binaria(vetor, titulo, lambda d: d.titulo.casefold()))
            elif opcao == 26:
                destino = armazenamento.salvar_versao(editor)
                print(f"Versão salva: {destino.relative_to(armazenamento.pasta).as_posix()}")
            elif opcao == 27:
                versoes = armazenamento.listar_versoes(editor._documento())
                if not versoes:
                    raise PrecondicaoErro("Nenhuma versão salva para este documento")
                for numero, data_hora, total_linhas, total_palavras in versoes:
                    print(f"v{numero}  {data_hora}  {total_linhas} linha(s)  {total_palavras} palavra(s)")
                numero = _inteiro("Número da versão: ")
                linhas = armazenamento.ler_versao(editor._documento().id, numero)
                for indice, linha in enumerate(linhas, 1):
                    print(f"{indice}: {linha}")
                if input("Restaurar? (s/N): ").lower() == "s":
                    armazenamento.restaurar_versao(editor, numero)
            elif opcao == 28:
                armazenamento.salvar(editor)
                print("Salvo.")
            else:
                print("Opção desconhecida.")
        except (PrecondicaoErro, ValueError, FileNotFoundError) as erro:
            print(f"Operação não realizada: {erro}")
        except (EOFError, KeyboardInterrupt):
            armazenamento.salvar(editor)
            print("\nDocumentos salvos.")
            return
