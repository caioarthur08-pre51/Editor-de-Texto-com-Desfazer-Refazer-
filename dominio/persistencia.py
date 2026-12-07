"""Persistência de documentos fictícios e versões salvas em arquivos de texto.

O que vai para o disco (sobrevive ao encerramento do programa):
- ``catalogo.json``: registros do cadastro (id, título, autor, data,
  contagens, próxima versão) e o próximo id livre;
- ``documento_<id>.txt``: uma linha do documento por linha do arquivo;
- ``versoes/<id>/vNNNN.txt`` + ``vNNNN.json``: cópia imutável do texto e
  metadados (data/hora, número de linhas e de palavras) de cada versão.

O que fica só na memória da sessão (some ao encerrar): pilhas de desfazer e
refazer, fila de macro, clipboard, cursor e índices BST/hash em cache.
"""

import json
from datetime import datetime
from pathlib import Path
from dominio.catalogo import Documento
from dominio.editor import Acao, Editor, Lote
from dominio.texto import contar_palavras
from tads.erros import PrecondicaoErro
from tads.lista_encadeada import ListaEncadeada


def _texto_do_documento(documento):
    """Pré: nenhuma linha contém quebra de linha. Pós: linhas unidas por \\n.

    Uma quebra dentro de uma linha viraria duas linhas ao recarregar, então
    a gravação é recusada em vez de corromper o arquivo em silêncio.
    """
    for numero, linha in enumerate(documento.linhas, 1):
        if "\n" in linha or "\r" in linha:
            raise PrecondicaoErro(f"Linha {numero} de '{documento.titulo}' contém quebra de linha")
    return "\n".join(documento.linhas)


def _linhas_do_texto(texto, quantidade):
    """Pós: tupla de linhas; ``quantidade`` 0 distingue documento vazio de uma linha em branco."""
    if quantidade == 0:
        return ()
    linhas = tuple(texto.split("\n"))
    if len(linhas) != quantidade:
        raise PrecondicaoErro("Arquivo corrompido: número de linhas diferente do registrado")
    return linhas


class Persistencia:
    def __init__(self, pasta="dados"):
        self.pasta = Path(pasta)

    def salvar(self, editor):
        """Pós: catálogo em JSON e conteúdo de cada documento em .txt."""
        textos = ListaEncadeada()
        for documento in editor.catalogo.listar():  # valida tudo antes de gravar
            textos.inserir_fim((documento.id, _texto_do_documento(documento)))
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
        for identificador, texto in textos:
            (self.pasta / f"documento_{identificador}.txt").write_text(texto, encoding="utf-8")

    def carregar(self):
        """Pós: novo Editor com o catálogo e as linhas salvos; pilhas começam vazias."""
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
            for linha in _linhas_do_texto(conteudo, registro["numero_linhas"]):
                documento.linhas.inserir(len(documento.linhas), linha)
            documento.numero_palavras = contar_palavras(documento)
            editor.catalogo.carregar(documento)
        if isinstance(conteudo_catalogo, dict):
            editor.catalogo.proximo_id = max(editor.catalogo.proximo_id, conteudo_catalogo["proximo_id"])
        return editor

    def _pasta_versoes(self, identificador):
        return self.pasta / "versoes" / str(identificador)

    def salvar_versao(self, editor):
        """Complementar: snapshot imutável do documento ativo, numerado em sequência.

        Pós: grava vNNNN.txt e vNNNN.json, avança ``proxima_versao`` e salva o
        catálogo (para o número não se repetir em outra execução).
        """
        documento = editor._documento()
        texto = _texto_do_documento(documento)
        # A gravação do catálogo valida todos os documentos. Faça a mesma
        # verificação antes de criar arquivos da versão ou avançar o contador.
        for outro in editor.catalogo.listar():
            _texto_do_documento(outro)
        pasta_versoes = self._pasta_versoes(documento.id)
        pasta_versoes.mkdir(parents=True, exist_ok=True)
        numero = documento.proxima_versao
        destino = pasta_versoes / f"v{numero:04d}.txt"
        destino.write_text(texto, encoding="utf-8")
        (pasta_versoes / f"v{numero:04d}.json").write_text(
            json.dumps({
                "numero": numero,
                "data_hora": datetime.now().isoformat(timespec="seconds"),
                "numero_linhas": len(documento.linhas),
                "numero_palavras": documento.numero_palavras,
            }, ensure_ascii=False),
            encoding="utf-8",
        )
        documento.proxima_versao += 1
        self.salvar(editor)
        return destino

    def listar_versoes(self, documento):
        """Pós: tupla de (número, data_hora, linhas, palavras) das versões salvas, em ordem."""
        versoes = ListaEncadeada()
        for numero in range(1, documento.proxima_versao):
            metadados = self._pasta_versoes(documento.id) / f"v{numero:04d}.json"
            if metadados.exists():
                dados = json.loads(metadados.read_text(encoding="utf-8"))
                versoes.inserir_fim((numero, dados.get("data_hora", "?"),
                                     dados["numero_linhas"], dados.get("numero_palavras", "?")))
        return tuple(versoes)

    def ler_versao(self, identificador, numero):
        """Pré: a versão foi salva. Pós: tupla com as linhas daquela versão."""
        if not isinstance(numero, int) or numero < 1:
            raise PrecondicaoErro("Versão inexistente")
        destino = self._pasta_versoes(identificador) / f"v{numero:04d}.txt"
        metadados = destino.with_suffix(".json")
        if not destino.exists() or not metadados.exists():
            raise PrecondicaoErro(f"Versão {numero} inexistente")
        quantidade = json.loads(metadados.read_text(encoding="utf-8"))["numero_linhas"]
        return _linhas_do_texto(destino.read_text(encoding="utf-8"), quantidade)

    def restaurar_versao(self, editor, numero):
        """Aplica a versão como um único Lote, que pode ser desfeito e refeito.

        Pré: versão existe e difere do texto atual (restaurar algo idêntico
        empilharia um desfazer que não faz nada). Pós: devolve nº de linhas.
        """
        documento = editor._documento()
        antigas = tuple(documento.linhas)
        novas = self.ler_versao(documento.id, numero)
        if novas == antigas:
            raise PrecondicaoErro("O documento já está igual a essa versão")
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
