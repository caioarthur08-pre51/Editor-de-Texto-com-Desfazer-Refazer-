"""Camada de aplicação: operações em linhas, undo/redo e macros transacionais."""

from dataclasses import dataclass
import re
from typing import Optional
from tads.lista_estatica import ListaEstatica
from tads.lista_encadeada import ListaEncadeada
from tads.pilha import Pilha
from tads.erros import PrecondicaoErro
from dominio.catalogo import Catalogo
from dominio.texto import palavras, contar_palavras


@dataclass
class Acao:
    tipo: str
    indice: int
    antes: Optional[str]
    depois: Optional[str]
    cursor_antes: int
    cursor_depois: int


@dataclass
class Lote:
    acoes: ListaEncadeada
    cursor_antes: int
    cursor_depois: int


class Editor:
    def __init__(self, capacidade_documentos=100):
        self.catalogo = Catalogo(capacidade_documentos)
        self.ativo = None
        self.clipboard = ListaEstatica(5)

    def criar_documento(self, titulo, autor="Autor fictício"):
        self.ativo = self.catalogo.criar(titulo, autor)
        return self.ativo

    def selecionar_documento(self, identificador):
        self.ativo = self.catalogo.buscar(identificador)
        return self.ativo

    def excluir_documento(self, identificador):
        documento = self.catalogo.excluir(identificador)
        if self.ativo is documento:
            self.ativo = None
        return documento

    def _documento(self):
        if self.ativo is None:
            raise PrecondicaoErro("Selecione um documento")
        return self.ativo

    def _registrar(self, acao):
        documento = self._documento()
        documento.desfazer.empilhar(acao)
        documento.refazer.limpar()
        documento.numero_palavras = contar_palavras(documento)
        documento.revisao += 1

    
    def _inserir(self, texto):
        if not isinstance(texto, str):
            raise PrecondicaoErro("O texto da linha deve ser uma string")

        documento = self._documento()
        linhas = documento.linhas
        antes = linhas.indice_cursor
        indice = antes + 1
        linhas.inserir(indice, texto)
        return Acao("inserir", indice, None, texto, antes, indice)


    def inserir_linha(self, texto):
        acao = self._inserir(texto)
        self._registrar(acao)
        return acao

    
    def _alterar(self, texto):
        if not isinstance(texto, str):
            raise PrecondicaoErro("O texto da linha deve ser uma string")

        linhas = self._documento().linhas
        indice = linhas.indice_cursor
        if indice < 0:
            raise PrecondicaoErro("Documento sem linha selecionada")
        anterior = linhas.atualizar(indice, texto)
        return Acao("alterar", indice, anterior, texto, indice, indice)


    def alterar_linha(self, texto):
        acao = self._alterar(texto)
        self._registrar(acao)
        return acao

    def _apagar(self):
        linhas = self._documento().linhas
        indice = linhas.indice_cursor
        if indice < 0:
            raise PrecondicaoErro("Documento vazio")
        anterior = linhas.remover(indice)
        return Acao("apagar", indice, anterior, None, indice, linhas.indice_cursor)

    def apagar_linha(self):
        acao = self._apagar()
        self._registrar(acao)
        return acao.antes

    def mover_cursor(self, direcao):
        linhas = self._documento().linhas
        if direcao == "subir":
            return linhas.subir()
        if direcao == "descer":
            return linhas.descer()
        raise PrecondicaoErro("Direção desconhecida")

    def copiar_linha(self):
        linhas = self._documento().linhas
        if linhas.cursor is None:
            raise PrecondicaoErro("Documento vazio")
        texto = linhas.cursor.texto
        if len(self.clipboard) == self.clipboard.capacidade:
            self.clipboard.remover(0)
        self.clipboard.adicionar(texto)
        return texto

    def recortar_linha(self):
        texto = self.copiar_linha()
        self.apagar_linha()
        return texto

    def colar_linha(self, indice_recorte=-1):
        if not len(self.clipboard):
            raise PrecondicaoErro("Clipboard vazio")
        if indice_recorte == -1:
            indice_recorte = len(self.clipboard) - 1
        return self.inserir_linha(self.clipboard.consultar(indice_recorte))

    def localizar(self, termo):
        """Percorre palavras de cada linha pela lista simples e produz (linha, ocorrências)."""
        procurado = termo.casefold()
        termos = palavras(procurado)
        if len(termos) != 1 or termos.consultar(0) != procurado:
            raise PrecondicaoErro("Informe uma palavra válida")
        for indice, linha in enumerate(self._documento().linhas):
            ocorrencias = 0
            for palavra in palavras(linha):
                if palavra == procurado:
                    ocorrencias += 1
            if ocorrencias:
                yield indice, ocorrencias

    def substituir_todas(self, termo, substituto):
        """Complementar: substitui palavra inteira, conta ocorrências e desfaz como lote."""
        termos = palavras(termo)
        if not termo or len(termos) != 1 or termos.consultar(0) != termo.casefold() or not substituto:
            raise PrecondicaoErro("Termo ou substituto inválido")
        documento = self._documento()
        linhas = documento.linhas
        cursor_antes = linhas.indice_cursor
        padrao = re.compile(r"(?<![\w-])" + re.escape(termo) + r"(?![\w-])", re.IGNORECASE)
        acoes = ListaEncadeada()
        total = 0
        for indice in range(len(linhas)):
            antigo = linhas.consultar(indice)
            ocorrencias_lista = 0
            for palavra in palavras(antigo):
                if palavra == termo.casefold():
                    ocorrencias_lista += 1
            if not ocorrencias_lista:
                continue
            novo, quantidade = padrao.subn(lambda _: substituto, antigo)
            if quantidade:
                linhas.atualizar(indice, novo)
                acoes.inserir_fim(Acao("alterar", indice, antigo, novo, indice, indice))
                total += quantidade
        if total:
            self._restaurar_cursor(cursor_antes)
            self._registrar(Lote(acoes, cursor_antes, cursor_antes))
        return total

    def enfileirar_macro(self, comando, argumento=None):
        """Comandos aceitos: inserir, alterar, apagar; fila preserva a ordem."""
        if comando not in ("inserir", "alterar", "apagar"):
            raise PrecondicaoErro("Comando de macro desconhecido")
        if comando != "apagar" and argumento is None:
            raise PrecondicaoErro("Comando precisa de texto")
        self._documento().macro.enfileirar((comando, argumento))

    def executar_macro(self):
        """Executa FIFO; falha reverte o lote inteiro e esvazia comandos pendentes."""
        documento = self._documento()
        if not len(documento.macro):
            raise PrecondicaoErro("Macro vazia")
        cursor_antes = documento.linhas.indice_cursor
        acoes = ListaEncadeada()
        try:
            while len(documento.macro):
                comando, argumento = documento.macro.desenfileirar()
                if comando == "inserir":
                    acao = self._inserir(argumento)
                elif comando == "alterar":
                    acao = self._alterar(argumento)
                else:
                    acao = self._apagar()
                acoes.inserir_fim(acao)
        except PrecondicaoErro:
            documento.macro.limpar()
            self._reverter_acoes(acoes)
            self._restaurar_cursor(cursor_antes)
            raise
        lote = Lote(acoes, cursor_antes, documento.linhas.indice_cursor)
        self._registrar(lote)
        return len(acoes)

    def desfazer(self):
        documento = self._documento()
        acao = documento.desfazer.desempilhar()
        self._desfazer_acao(acao)
        documento.refazer.empilhar(acao)
        documento.numero_palavras = contar_palavras(documento)
        documento.revisao += 1

    def refazer(self):
        documento = self._documento()
        acao = documento.refazer.desempilhar()
        self._refazer_acao(acao)
        documento.desfazer.empilhar(acao)
        documento.numero_palavras = contar_palavras(documento)
        documento.revisao += 1

    def _reverter_acoes(self, acoes):
        reversa = Pilha()
        for acao in acoes:
            reversa.empilhar(acao)
        while len(reversa):
            self._desfazer_simples(reversa.desempilhar())

    def _desfazer_acao(self, acao):
        if isinstance(acao, Lote):
            self._reverter_acoes(acao.acoes)
            self._restaurar_cursor(acao.cursor_antes)
        else:
            self._desfazer_simples(acao)
            self._restaurar_cursor(acao.cursor_antes)

    def _refazer_acao(self, acao):
        if isinstance(acao, Lote):
            for parte in acao.acoes:
                self._refazer_simples(parte)
            self._restaurar_cursor(acao.cursor_depois)
        else:
            self._refazer_simples(acao)
            self._restaurar_cursor(acao.cursor_depois)

    def _desfazer_simples(self, acao):
        linhas = self._documento().linhas
        if acao.tipo == "inserir":
            linhas.remover(acao.indice)
        elif acao.tipo == "apagar":
            linhas.inserir(acao.indice, acao.antes)
        else:
            linhas.atualizar(acao.indice, acao.antes)

    def _refazer_simples(self, acao):
        linhas = self._documento().linhas
        if acao.tipo == "inserir":
            linhas.inserir(acao.indice, acao.depois)
        elif acao.tipo == "apagar":
            linhas.remover(acao.indice)
        else:
            linhas.atualizar(acao.indice, acao.depois)

    def _restaurar_cursor(self, indice):
        linhas = self._documento().linhas
        if len(linhas) == 0:
            linhas.cursor = None
            linhas.indice_cursor = -1
        else:
            linhas.posicionar(max(0, min(indice, len(linhas) - 1)))
