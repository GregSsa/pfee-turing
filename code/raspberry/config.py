# FICHIER DE CONFIGURATION

# Communication Série (Arduino)
DEFAULT_SERIAL_PORT = '/dev/ttyUSB0'
BAUDRATE = 115200
SERIAL_TIMEOUT = 1  # Secondes

# Paramètres Mécaniques & Bande
# Nombre de pas du moteur pour déplacer la bande d'une cellule exactemenent.
# A calibrer en fonction du diamètre de la poulie et du micro-stepping (200 = 1 tour complet standard sans microstep)
STEPS_PER_CELL = 200 

# Longueur logique de la bande
TAPE_LENGTH = 60

# Position initiale de la tête de lecture
INITIAL_HEAD_POSITION = 0 

# Fichiers et Dossiers
# Dossier contenant les tables de transition (.txt)
TRANSITION_DIR = "../transition_table"
BRAINFUCK_DIR = "../brainfuck_prgm"

# Fichier de sauvegarde de la calibration des couleurs
CALIBRATION_FILE = "calibration.json"

# Paramètres de Simulation
# Délai entre chaque étape en mode simulation (secondes)
SIMULATION_DELAY = 0.5

# Calibration des Couleurs par Défaut

# Mappe un charactère (symbole) à une valeur RGB (0-255).
DEFAULT_COLOR_MAP = {
    '0': (64, 64, 64),      # Gris / Chiffre Zero
    '1': (255, 0, 0),       # Rouge
    '2': (0, 255, 0),       # Vert
    '3': (0, 0, 255),       # Bleu
    '4': (255, 255, 0),     # Jaune
    '5': (0, 255, 255),     # Cyan
    '6': (255, 0, 255),     # Magenta
    '7': (255, 165, 0),     # Orange
    '8': (128, 0, 128),     # Violet
    '9': (255, 192, 203),   # Rose
    '+': (255, 255, 255),   # Blanc
    '-': (200, 200, 200),   # Blanc cassé
    '*': (100, 100, 255),   # Bleu clair
    '=': (0, 128, 128),     # Teal
    'B': (0, 0, 0)          # Noir / Case Vide
}

# Brainfuck
# Mapping des valeurs mémoires (0-255) vers des couleurs RGB.
# Les seuils déterminent les cycles de couleur.
BF_COLOR_CYCLE_1 = 85
BF_COLOR_CYCLE_2 = 170
