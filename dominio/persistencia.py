"""Persistência de documentos fictícios e versões salvas em arquivos de texto."""

import json
from pathlib import Path
from dominio.catalogo import Documento
from dominio.editor import Editor
from dominio.texto import contar_palavras


class Persistencia:
    def __init__(self, pasta="dados"):
        self.pasta = Path(pasta)

    def salvar(self, editor):
        self.pasta.mkdir(parents=True, exist_ok=True)
        registros = tuple({
            "id": documento.id,
            "titulo": documento.titulo,
            "autor": documento.autor,
            "data": documento.data,
            "numero_palavras": documento.numero_palavras,
            "numero_linhas": len(documento.linhas),
            "proxima_versao": documento.proxima_versao,
        } for documento in editor.catalogo.listar())
        (self.pasta / "catalogo.json").write_text(
            json.dumps({"proximo_id": editor.catalogo.proximo_id, "documentos": registros},
                       ensure_ascii=False, indent=2), encoding="utf-8"
        )
        for documento in editor.catalogo.listar():
            (self.pasta / f"documento_{documento.id}.txt").write_text(
                "\n".join(documento.linhas), encoding="utf-8"
            )

    def carregar(self):
        editor = Editor()
        arquivo = self.pasta / "catalogo.json"
        if not arquivo.exists():
            return editor
        conteudo_catalogo = json.loads(arquivo.read_text(encoding="utf-8"))
        registros = conteudo_catalogo["documentos"] if isinstance(conteudo_catalogo, dict) else conteudo_catalogo
        for registro in registros:
            documento = Documento(
                registro["id"], registro["titulo"], registro["autor"],
                registro["data"], registro["numero_palavras"],
            )
            documento.proxima_versao = registro.get("proxima_versao", 1)
            conteudo = (self.pasta / f"documento_{documento.id}.txt").read_text(encoding="utf-8")
            if registro["numero_linhas"]:
                for linha in conteudo.split("\n"):
                    documento.linhas.inserir(len(documento.linhas), linha)
            documento.numero_palavras = contar_palavras(documento)
            editor.catalogo.carregar(documento)
        if isinstance(conteudo_catalogo, dict):
            editor.catalogo.proximo_id = max(editor.catalogo.proximo_id, conteudo_catalogo["proximo_id"])
        return editor

    def salvar_versao(self, editor):
        """Complementar: snapshot imutável de texto, preservado ao longo das sessões."""
        documento = editor._documento()
        pasta_versoes = self.pasta / "versoes" / str(documento.id)
        pasta_versoes.mkdir(parents=True, exist_ok=True)
        numero = documento.proxima_versao
        destino = pasta_versoes / f"v{numero:04d}.txt"
        destino.write_text("\n".join(documento.linhas), encoding="utf-8")
        (pasta_versoes / f"v{numero:04d}.json").write_text(
            json.dumps({"numero_linhas": len(documento.linhas)}, ensure_ascii=False),
            encoding="utf-8",
        )
        documento.proxima_versao += 1
        self.salvar(editor)
        return destino

    def ler_versao(self, identificador, numero):
        destino = self.pasta / "versoes" / str(identificador) / f"v{numero:04d}.txt"
        metadados = destino.with_suffix(".json")
        quantidade = json.loads(metadados.read_text(encoding="utf-8"))["numero_linhas"]
        texto = destino.read_text(encoding="utf-8")
        return tuple(texto.split("\n")) if quantidade else ()

    def restaurar_versao(self, editor, numero):
        """Aplica versão salva como um único lote que também pode ser desfeito."""
        from dominio.editor import Acao, Lote
        from tads.lista_encadeada import ListaEncadeada

        documento = editor._documento()
        antigas = tuple(documento.linhas)
        novas = self.ler_versao(documento.id, numero)
        cursor_antes = documento.linhas.indice_cursor
        acoes = ListaEncadeada()
        for indice in range(len(antigas) - 1, -1, -1):
            documento.linhas.remover(indice)
            acoes.inserir_fim(Acao("apagar", indice, antigas[indice], None, indice, documento.linhas.indice_cursor))
        for indice, linha in enumerate(novas):
            documento.linhas.inserir(indice, linha)
            acoes.inserir_fim(Acao("inserir", indice, None, linha, indice - 1, indice))
        editor._registrar(Lote(acoes, cursor_antes, documento.linhas.indice_cursor))
        return len(novas)
