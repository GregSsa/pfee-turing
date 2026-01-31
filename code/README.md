# Machine de Turing Électromécanique

Ce projet implémente le code de contrôle pour une machine de Turing physique.
L'architecture repose sur un **Raspberry Pi** (Cerveau/Logique) qui communique via USB avec un **Arduino** (Contrôleur Matériel).

## Architecture

*   **Raspberry Pi (Python)** : Gère la logique de la machine de Turing, l'interpréteur Brainfuck, et l'interface utilisateur.
*   **Arduino (C++)** : Contrôle les composants physiques (Moteur Pas à Pas, Ruban LED, Capteur de Couleur).

## Structure des Dossiers

*   `raspberry/` : Code Python principal (à exécuter sur le Pi).
    *   `main.py` : Point d'entrée du programme (Menu principal).
    *   `config.py` : **Fichier de configuration** (Variables, Ports, Calibration).
    *   `turing.py` : Logique de la Machine de Turing (Lecture table, États).
    *   `brainfuck.py` : Interpréteur Brainfuck (Visualisation sur bande).
    *   `hardware.py` : Gestion de la communication Série avec l'Arduino.
    *   `mock_hardware.py` : Simulation du matériel pour les tests sans machine.
    *   `hardware_test.py` : Script de test unitaire des composants.
*   `firmware/` : Code Arduino (`firmware.ino`).
*   `transition_table/` : Contient les algorithmes de Turing (`.txt`).
*   `brainfuck_prgm/` : Contient les programmes Brainfuck (`.bf`).

## Configuration (`raspberry/config.py`)

Toutes les variables ajustables sont centralisées dans `config.py`. Les plus importantes sont :

*   **`DEFAULT_SERIAL_PORT`** : Port USB de l'Arduino (ex: `/dev/ttyUSB0` ou `COM3`).
*   **`STEPS_PER_CELL`** : Nombre de pas moteur pour avancer d'une case. **Crucial** pour que la tête s'aligne bien avec les cases.
*   **`TAPE_LENGTH`** : Longueur de la bande LED (nombre de LEDs).
*   **`DEFAULT_COLOR_MAP`** : Association entre les Symboles (ex: '1', '+') et les Couleurs RGB des LEDs.

## Utilisation

1.  **Lancer le Contrôleur :**
    ```bash
    cd raspberry
    python3 main.py
    ```
    *   **Option 1** : Exécuter une machine de Turing (choisir un fichier `.txt`).
    *   **Option 2** : Exécuter un programme Brainfuck (choisir un fichier `.bf`).
    *   **Option 3** : Mode Calibration (Scanner des couleurs pour les associer à des symboles).

2.  **Mode Simulation (Sans Matériel) :**
    ```bash
    python3 main.py --sim
    ```
    Permet de visualiser le fonctionnement dans le terminal sans Arduino connecté.

3.  **Tester le Matériel :**
    ```bash
    python3 hardware_test.py
    ```
    Permet de tester individuellement les LEDs, le Moteur et le Capteur.

## Fichiers de Programmes

*   **Tables de Transition (`.txt`)** : Format `EtatCourant, SymboleLu -> NouvelEtat, SymboleEcrit, Mouvement`.
    *   Exemple : `q0, 1 -> q0, 1, R` (Si état q0 et lit 1 -> Reste q0, écrit 1, Droite).
*   **Brainfuck (`.bf`)** : Code standard Brainfuck.
    *   En mode Brainfuck, le ruban physique affiche les **Instructions** (`+`, `-`, `>`) et la tête se déplace dessus.
    *   La **Mémoire** (Données) est affichée dans le terminal.
