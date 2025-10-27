import json
import os
from graphviz import Digraph

# === CONFIGURATION ===
JSON_FILE = "poc_global.json"   # nom du fichier JSON global
OUTPUT_DIR = "output_fsm"       # dossier où stocker les diagrammes
VIEW = False                    # mettre True si tu veux ouvrir automatiquement (Linux avec xdg-utils)

# === LECTURE DU JSON ===
try:
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"❌ Erreur : fichier {JSON_FILE} introuvable.")
    exit(1)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# === CRÉATION DU DIAGRAMME ===
fsm = Digraph(data["machine"]["name"], format="png")
fsm.attr(rankdir="LR", size="8,5", splines="true")

# --- ajout des états ---
for state in data["states"]:
    shape = "doublecircle" if "HALT" in state else "circle"
    fsm.node(state, state, shape=shape)

# --- ajout des transitions ---
for t in data["transitions"]:
    # création du label lisible
    label_parts = []
    if "read" in t: label_parts.append(f"read: {t['read']}")
    if "write" in t: label_parts.append(f"write: {t['write']}")
    if "move" in t: label_parts.append(f"move: {t['move']}")
    label = "\\n".join(label_parts)
    fsm.edge(t["source"], t["dest"], label=label)

# === GÉNÉRATION DU FICHIER ===
output_path = os.path.join(OUTPUT_DIR, data["machine"]["name"])
fsm.render(output_path, view=VIEW)
print(f"✅ Diagramme généré : {output_path}.png")
