import json
from graphviz import Digraph

with open('all_prgm.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for prog in data["programs"]:
    fsm = Digraph(prog["name"], format="png")
    fsm.attr(rankdir="LR", size="8,5")

    for s in prog["states"]:
        shape = "doublecircle" if s.upper() == "HALT" else "circle"
        fsm.node(s, s, shape=shape)

    for t in prog["transitions"]:
        label = f"{t['read']} / {t['write']}, {t['move']}"
        fsm.edge(t["source"], t["dest"], label=label)

    fsm.render(prog["name"], view=False)
    print(f"✅ Diagramme généré : {prog['name']}.png")
