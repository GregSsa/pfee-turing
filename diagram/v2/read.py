import json
from graphviz import Digraph
import sys

file = sys.argv[1]

with open(file, "r") as f:
    data = json.load(f)

dot = Digraph(name=data["name"], format="png", graph_attr={"rankdir": "LR"})

# Ajouter les états
for st in data["states"]:
    shape = "doublecircle" if st["id"] == 255 else "circle"
    dot.node(str(st["id"]), label=st["label"], shape=shape)

# Ajouter les transitions
for tr in data["transitions"]:
    label = f"{tr['read']} / {tr['write']} , {tr['move']}"
    dot.edge(str(tr["from"]), str(tr["next"]), label=label)

dot.render("machine_turing_" + file, view=False)
