"""Etapa 7 — funcionalidades complementares do Tema 2.

1. Localizar/substituir com contagem (palavra inteira, desfeito como lote).
2. Histórico de versões salvas (sobrevive ao encerramento, restaurável).
"""

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

from dominio.editor import Editor
from dominio.persistencia import Persistencia
from tads.erros import PrecondicaoErro

RAIZ = Path(__file__).resolve().parents[1]


def total_localizado(editor, termo):
    total = 0
    for _, quantidade in editor.localizar(termo):
        total += quantidade
    return total


class TestLocalizar(unittest.TestCase):
    def setUp(self):
        self.editor = Editor()
        self.doc = self.editor.criar_documento("Busca", "Autor fictício")
        for linha in ("A casa azul.", "Nada aqui", "Casa, CASA e casa!", "casado casa-azul casarão"):
            self.editor.inserir_linha(linha)

    def test_mesma_palavra_em_varias_linhas_ignora_maiusculas(self):
        self.assertEqual(tuple(self.editor.localizar("casa")), ((0, 1), (2, 3)))
        self.assertEqual(tuple(self.editor.localizar("CASA")), ((0, 1), (2, 3)))

    def test_palavra_inteira_e_ausencia(self):
        self.assertEqual(tuple(self.editor.localizar("casado")), ((3, 1),))
        self.assertEqual(tuple(self.editor.localizar("casa-azul")), ((3, 1),))
        self.assertEqual(tuple(self.editor.localizar("inexistente")), ())

    def test_termo_invalido(self):
        for termo in ("", "   ", "duas palavras", "123", "casa!"):
            with self.assertRaises(PrecondicaoErro):
                tuple(self.editor.localizar(termo))

    def test_acentos_e_documento_vazio(self):
        self.editor.inserir_linha("Ação, AÇÃO e ação")
        self.assertEqual(tuple(self.editor.localizar("ação")), ((4, 3),))
        self.editor.criar_documento("Vazio", "Autor fictício")
        self.assertEqual(tuple(self.editor.localizar("casa")), ())


class TestSubstituir(unittest.TestCase):
    def setUp(self):
        self.editor = Editor()
        self.doc = self.editor.criar_documento("Troca", "Autor fictício")
        for linha in ("A casa azul.", "Nada aqui", "Casa, CASA e casa!", "casado casa-azul casarão"):
            self.editor.inserir_linha(linha)
        self.original = tuple(self.doc.linhas)

    def test_palavra_inteira_e_contagem(self):
        palavras_antes = self.doc.numero_palavras
        self.assertEqual(self.editor.substituir_todas("casa", "lar"), 4)
        self.assertEqual(tuple(self.doc.linhas), (
            "A lar azul.", "Nada aqui", "lar, lar e lar!", "casado casa-azul casarão",
        ))
        self.assertEqual(self.doc.numero_palavras, palavras_antes)  # 1 palavra trocada por 1

    def test_contagem_igual_ao_localizar_nas_bordas(self):
        # hífen solto, sublinhado e números não fazem parte da palavra pela tokenização
        self.editor.inserir_linha("casa- -casa casa_azul casa2 2casa pré-casa")
        esperado = total_localizado(self.editor, "casa")
        self.assertEqual(esperado, 9)
        self.assertEqual(self.editor.substituir_todas("casa", "lar"), esperado)
        self.assertEqual(total_localizado(self.editor, "casa"), 0)
        self.assertEqual(self.doc.linhas.consultar(4), "lar- -lar lar_azul lar2 2lar pré-casa")

    def test_lote_unico_de_undo_e_redo(self):
        self.doc.linhas.posicionar(1)
        pilha_antes = len(self.doc.desfazer)
        self.editor.substituir_todas("casa", "lar")
        self.assertEqual(len(self.doc.desfazer), pilha_antes + 1)  # uma ação só
        depois = tuple(self.doc.linhas)
        self.editor.desfazer()
        self.assertEqual(tuple(self.doc.linhas), self.original)
        self.assertEqual(self.doc.linhas.indice_cursor, 1)
        self.editor.refazer()
        self.assertEqual(tuple(self.doc.linhas), depois)

    def test_sem_ocorrencia_nao_cria_acao(self):
        pilha_antes = len(self.doc.desfazer)
        self.assertEqual(self.editor.substituir_todas("inexistente", "x"), 0)
        self.assertEqual(len(self.doc.desfazer), pilha_antes)
        self.assertEqual(tuple(self.doc.linhas), self.original)

    def test_substituto_invalido_nao_altera_nada(self):
        for substituto in ("", "   ", "a\nb", "a\rb"):
            with self.assertRaises(PrecondicaoErro):
                self.editor.substituir_todas("casa", substituto)
        self.assertEqual(tuple(self.doc.linhas), self.original)

    def test_substituto_com_varias_palavras(self):
        self.assertEqual(self.editor.substituir_todas("azul", "verde claro"), 1)
        self.assertEqual(self.doc.linhas.consultar(0), "A casa verde claro.")

    def test_acento_decomposto_localiza_substitui_e_desfaz(self):
        original = "a\u0301rvore, ÁRVORE; arvore e pré-árvore"
        self.editor.inserir_linha(original)
        self.assertEqual(total_localizado(self.editor, "árvore"), 2)
        self.assertEqual(total_localizado(self.editor, "a\u0301rvore"), 2)
        self.assertEqual(self.editor.substituir_todas("a\u0301rvore", "planta"), 2)
        self.assertEqual(self.doc.linhas.consultar(4),
                         "planta, planta; arvore e pré-árvore")
        self.editor.desfazer()
        self.assertEqual(self.doc.linhas.consultar(4), original)


class TestVersoes(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.armazenamento = Persistencia(self.pasta.name)
        self.editor = Editor()
        self.doc = self.editor.criar_documento("Diário", "Autor fictício")

    def tearDown(self):
        self.pasta.cleanup()

    def test_versoes_numeradas_e_listadas(self):
        self.editor.inserir_linha("primeira versão")
        self.armazenamento.salvar_versao(self.editor)
        self.editor.inserir_linha("segunda linha")
        self.armazenamento.salvar_versao(self.editor)
        versoes = self.armazenamento.listar_versoes(self.doc)
        self.assertEqual(tuple((n, linhas, palavras) for n, _, linhas, palavras in versoes),
                         ((1, 1, 2), (2, 2, 4)))
        self.assertEqual(self.armazenamento.ler_versao(self.doc.id, 1), ("primeira versão",))

    def test_versao_inexistente(self):
        self.assertEqual(self.armazenamento.listar_versoes(self.doc), ())
        for numero in (0, -1, 1, 99, "1"):
            with self.assertRaises(PrecondicaoErro):
                self.armazenamento.ler_versao(self.doc.id, numero)

    def test_restaurar_altera_contagem_e_pode_ser_desfeita(self):
        self.editor.inserir_linha("um dois")
        self.armazenamento.salvar_versao(self.editor)
        self.editor.inserir_linha("três quatro cinco")
        self.assertEqual(self.doc.numero_palavras, 5)
        self.armazenamento.restaurar_versao(self.editor, 1)
        self.assertEqual(tuple(self.doc.linhas), ("um dois",))
        self.assertEqual(self.doc.numero_palavras, 2)
        self.editor.desfazer()
        self.assertEqual(tuple(self.doc.linhas), ("um dois", "três quatro cinco"))
        self.assertEqual(self.doc.numero_palavras, 5)
        self.editor.refazer()
        self.assertEqual(tuple(self.doc.linhas), ("um dois",))
        self.editor.desfazer()
        self.editor.desfazer()  # desfaz também a inserção anterior: pilha íntegra
        self.assertEqual(tuple(self.doc.linhas), ("um dois",))

    def test_documento_vazio_e_linhas_em_branco(self):
        self.armazenamento.salvar_versao(self.editor)           # v1: vazio
        self.editor.inserir_linha("")
        self.armazenamento.salvar_versao(self.editor)           # v2: uma linha em branco
        self.editor.inserir_linha("texto")
        self.editor.inserir_linha("")
        self.armazenamento.salvar_versao(self.editor)           # v3: branco, texto, branco
        self.assertEqual(self.armazenamento.ler_versao(self.doc.id, 1), ())
        self.assertEqual(self.armazenamento.ler_versao(self.doc.id, 2), ("",))
        self.assertEqual(self.armazenamento.ler_versao(self.doc.id, 3), ("", "texto", ""))
        self.armazenamento.restaurar_versao(self.editor, 1)
        self.assertEqual(len(self.doc.linhas), 0)
        self.assertEqual(self.doc.linhas.indice_cursor, -1)
        self.editor.desfazer()
        self.assertEqual(tuple(self.doc.linhas), ("", "texto", ""))

    def test_restaurar_versao_identica_e_recusado(self):
        self.editor.inserir_linha("igual")
        self.armazenamento.salvar_versao(self.editor)
        pilha_antes = len(self.doc.desfazer)
        with self.assertRaises(PrecondicaoErro):
            self.armazenamento.restaurar_versao(self.editor, 1)
        self.assertEqual(len(self.doc.desfazer), pilha_antes)

    def test_quebra_de_linha_nao_corrompe_o_disco(self):
        self.editor.inserir_linha("ok")
        self.armazenamento.salvar(self.editor)
        self.doc.linhas.atualizar(0, "a\rb")  # entrada inválida vinda de fora do console
        with self.assertRaises(PrecondicaoErro):
            self.armazenamento.salvar(self.editor)
        with self.assertRaises(PrecondicaoErro):
            self.armazenamento.salvar_versao(self.editor)
        recarregado = self.armazenamento.carregar()
        self.assertEqual(tuple(recarregado.catalogo.buscar(self.doc.id).linhas), ("ok",))

    def test_versao_nao_e_criada_se_outro_documento_impede_salvamento(self):
        self.editor.inserir_linha("texto válido")
        self.editor.criar_documento("Outro", "Autor fictício")
        self.editor.inserir_linha("linha\ninválida")
        self.editor.selecionar_documento(self.doc.id)

        with self.assertRaises(PrecondicaoErro):
            self.armazenamento.salvar_versao(self.editor)

        self.assertEqual(self.doc.proxima_versao, 1)
        self.assertEqual(self.armazenamento.listar_versoes(self.doc), ())
        versao = Path(self.pasta.name) / "versoes" / str(self.doc.id) / "v0001.txt"
        self.assertFalse(versao.exists())
        self.assertFalse(versao.with_suffix(".json").exists())

    def test_arquivo_adulterado_e_detectado(self):
        self.editor.inserir_linha("uma linha")
        destino = self.armazenamento.salvar_versao(self.editor)
        destino.write_text("uma linha\nlinha intrusa", encoding="utf-8")
        with self.assertRaises(PrecondicaoErro):
            self.armazenamento.ler_versao(self.doc.id, 1)


class TestOutraExecucao(unittest.TestCase):
    """Salva num processo Python, encerra, e confere em outro processo independente."""

    def executar(self, codigo, pasta):
        resultado = subprocess.run(
            (sys.executable, "-c", textwrap.dedent(codigo), pasta),
            cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=60,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},  # acentos no Windows
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return resultado.stdout

    def test_versao_sobrevive_ao_encerramento(self):
        with tempfile.TemporaryDirectory() as pasta:
            self.executar("""
                import sys
                from dominio.editor import Editor
                from dominio.persistencia import Persistencia
                editor = Editor()
                editor.criar_documento("Rascunho", "Autor fictício")
                doc = editor.criar_documento("Relato fictício", "Ana Exemplo")
                editor.inserir_linha("A casa era azul.")
                editor.inserir_linha("")
                armazenamento = Persistencia(sys.argv[1])
                armazenamento.salvar_versao(editor)
                editor.substituir_todas("casa", "sala")
                editor.inserir_linha("Fim do relato.")
                armazenamento.salvar(editor)
            """, pasta)
            saida = self.executar("""
                import json, sys
                from dominio.persistencia import Persistencia
                armazenamento = Persistencia(sys.argv[1])
                editor = armazenamento.carregar()
                doc = editor.selecionar_documento(2)
                estado = {"id": doc.id, "titulo": doc.titulo, "autor": doc.autor,
                          "linhas": list(doc.linhas), "palavras": doc.numero_palavras,
                          "pilha_desfazer": len(doc.desfazer),
                          "versoes": [v[0] for v in armazenamento.listar_versoes(doc)]}
                armazenamento.restaurar_versao(editor, 1)
                estado["restaurado"] = list(doc.linhas)
                estado["palavras_restaurado"] = doc.numero_palavras
                editor.desfazer()
                estado["apos_desfazer"] = list(doc.linhas)
                estado["proximo_id"] = editor.criar_documento("Novo").id
                print(json.dumps(estado, ensure_ascii=False))
            """, pasta)
        estado = json.loads(saida)
        self.assertEqual((estado["id"], estado["titulo"], estado["autor"]),
                         (2, "Relato fictício", "Ana Exemplo"))
        self.assertEqual(estado["linhas"], ["A sala era azul.", "", "Fim do relato."])
        self.assertEqual(estado["palavras"], 7)
        self.assertEqual(estado["pilha_desfazer"], 0)  # pilhas são só da sessão
        self.assertEqual(estado["versoes"], [1])
        self.assertEqual(estado["restaurado"], ["A casa era azul.", ""])
        self.assertEqual(estado["palavras_restaurado"], 4)
        self.assertEqual(estado["apos_desfazer"], estado["linhas"])
        self.assertEqual(estado["proximo_id"], 3)


if __name__ == "__main__":
    unittest.main()
