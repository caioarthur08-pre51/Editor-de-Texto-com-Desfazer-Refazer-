from types import SimpleNamespace

from dominio.analise import grafo_coocorrencia
from tads.grafo import Grafo

g = Grafo(5)
for p in "abcde":
    g.adicionar_vertice(p)
for x, y in (("a", "b"), ("a", "c"), ("b", "d"), ("c", "e")):
    g.adicionar_aresta(x, y)
print("Grafo manual  BFS(a):", list(g.bfs("a")))
print("Grafo manual  DFS(a):", list(g.dfs("a")))

DOC1 = SimpleNamespace(linhas=[
    "A casa azul guarda uma árvore e uma história.",
    "A árvore cresce perto da casa.",
    "O texto reúne palavras e ideias no jardim.",
])
g1 = grafo_coocorrencia(DOC1)
print("Doc 1  vértices:", len(g1.vertices), "| arestas:", g1.arestas)
print("Doc 1  BFS(casa):", list(g1.bfs("casa")))
print("Doc 1  DFS(casa):", list(g1.dfs("casa")))