from graphviz import Digraph

# Création du graphe
fsm = Digraph('Machine_Turing_ADD', format='png')
fsm.attr(rankdir='LR', size='8,5')

# États
fsm.node('S0', 'Lecture A', shape='circle')
fsm.node('S1', 'Lecture B', shape='circle')
fsm.node('S2', 'Addition', shape='circle')
fsm.node('S3', 'Écriture résultat', shape='circle')
fsm.node('HALT', 'HALT', shape='doublecircle')

# Transitions
fsm.edge('S0', 'S1', label='+ / ➡️')
fsm.edge('S1', 'S2', label='= / ⬅️')
fsm.edge('S2', 'S3', label='Σ / ⬅️')
fsm.edge('S3', 'HALT', label='▢ / ➡️')

# Génération
fsm.render('machine_turing_add', view=False)

from transitions.extensions import GraphMachine as Machine

states = ['S0', 'S1', 'S2', 'S3', 'HALT']

transitions = [
    { 'trigger': 'read_plus', 'source': 'S0', 'dest': 'S1' },
    { 'trigger': 'read_equals', 'source': 'S1', 'dest': 'S2' },
    { 'trigger': 'sum_done', 'source': 'S2', 'dest': 'S3' },
    { 'trigger': 'end', 'source': 'S3', 'dest': 'HALT' }
]

machine = Machine(states=states, transitions=transitions, initial='S0', auto_transitions=False)
machine.get_graph().draw('fsm_add.png', prog='dot')
