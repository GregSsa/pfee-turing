#include <AccelStepper.h>
#include <SPI.h>
#include <SD.h>

// 1. CONFIGURATION & CONSTANTES

// Fichiers SD
#define SD_CS_PIN 10        // Pin Chip Select pour le module SD
#define FILE_NAME "turing.txt"

// Moteur Pas à Pas
#define DIR_PIN 3
#define STEP_PIN 2
#define MOTOR_INTERFACE 1
AccelStepper stepper(MOTOR_INTERFACE, STEP_PIN, DIR_PIN);

const int PAS_PAR_CASE = 200; // TODO Calibrage : nombre de pas pour 1 case LED

// Logique Turing
const int TAPE_LENGTH = 60;   // TODO Nombre de LEDs
const int MAX_RULES = 100;    // Nombre max de règles en mémoire

// Codes spéciaux
const int SYM_B = -1;       // Vide
const int SYM_WILD = -2;    // "*"
const int STATE_HALT = -99; // État d'arrêt

enum Direction { L, R, S }; // Gauche, Droite, Sur place

// Structure d'une règle
struct Transition {
  int currState;
  int readSym;
  int nextState;
  int writeSym;
  Direction dir;
};

// 2. VARIABLES GLOBALES

Transition rules[MAX_RULES]; // Stockage des règles chargées
int rulesCount = 0;

int tapeMemory[TAPE_LENGTH]; // La mémoire de la bande
int headIndex = 0;           // Position actuelle de la tête
int currentState = 0;        // État actuel de la machine

// Prototypes des fonctions de LedTape.ino
void setupLeds();
void writeSymbolToLed(int index, int symbol);
void loadInitialData(String data);

// 3. SETUP

void setup() {
  Serial.begin(9600);
  
  // A. Init Moteur
  stepper.setMaxSpeed(1000);
  stepper.setAcceleration(500);

  // B. Init LEDs (Appel à LedTape.ino)
  setupLeds();
  
  // C. Init Carte SD
  Serial.print("Init SD Card...");
  if (!SD.begin(SD_CS_PIN)) {
    Serial.println("ECHEC SD !");
    while (1); // Bloquage
  }
  Serial.println("OK.");

  // D. Initialisation de la bande mémoire (Tout à Blanc)
  for(int i=0; i < TAPE_LENGTH; i++) {
    tapeMemory[i] = SYM_B;
    writeSymbolToLed(i, SYM_B); // Eteindre la LED physiquement
  }

  // E. Charger les données de départ
  tapeMemory[0] = 0; writeSymbolToLed(0, 1);
  tapeMemory[1] = 0; writeSymbolToLed(1, 2);
  tapeMemory[2] = 0; writeSymbolToLed(2, 3);


  // F. Charger les règles depuis la SD
  loadRules(FILE_NAME);

  Serial.println("MACHINE PRÊTE");
  delay(2000);
}

// LOOP PRINCIPALE

void loop() {
  // 1. Vérifier l'arrêt
  if (currentState == STATE_HALT) {
    Serial.println(">>> PROGRAMME TERMINÉ (HALT) <<<");
    while(1);
  }

  // 2. LECTURE (Depuis la mémoire virtuelle)
  // On ne lit plus le capteur, on lit le tableau tapeMemory
  int symbolLu = tapeMemory[headIndex];

  Serial.print("Etat: "); Serial.print(currentState);
  Serial.print(" | Pos: "); Serial.print(headIndex);
  Serial.print(" | Lu: "); 
  if(symbolLu == SYM_B) Serial.print("B"); else Serial.print(symbolLu);

  // 3. RECHERCHE DE RÈGLE
  int ruleIdx = findRule(currentState, symbolLu);

  if (ruleIdx != -1) {
    // 4. EXÉCUTION
    executeTransition(rules[ruleIdx]);
  } else {
    Serial.println(" -> ERREUR: Aucune règle applicable ! (Blocage)");
    while(1);
  }
}

// LOGIQUE

// Trouve l'index de la règle correspondante
int findRule(int state, int symbol) {

  for (int i = 0; i < rulesCount; i++)
  {
    if (rules[i].currState == state)
    {

      // Correspondance exacte OU Joker (*)
      if (rules[i].readSym == symbol || rules[i].readSym == SYM_WILD) {
        return i;
      }
    }
  }
  return -1; // Pas trouvé
}

void executeTransition(Transition t) {
  
  // A. ÉCRITURE (Si le symbole change)
  if (t.writeSym != t.readSym) {

    // mémoire
    tapeMemory[headIndex] = t.writeSym;

    // visuel
    writeSymbolToLed(headIndex, t.writeSym);
    
    Serial.print(" -> Ecrit: "); 
    if(t.writeSym == SYM_B) Serial.print("B"); else Serial.print(t.writeSym);
  }

  // B. CHANGEMENT D'ÉTAT
  currentState = t.nextState;

  // C. DÉPLACEMENT TÊTE
  if (t.dir == R) {
    Serial.println(" -> Droite");
    headIndex++;
    stepper.move(PAS_PAR_CASE);
  } 
  else if (t.dir == L) {
    Serial.println(" -> Gauche");
    headIndex--;
    stepper.move(-PAS_PAR_CASE);
  } 
  else {
    Serial.println(" -> Reste");
  }

  // Sécurités de bord de bande
  if (headIndex < 0) headIndex = 0;
  if (headIndex >= TAPE_LENGTH) headIndex = TAPE_LENGTH - 1;

  // Attente fin de mouvement moteur
  while (stepper.distanceToGo() != 0) {
    stepper.run();
  }
  
  delay(200); // Petite pause pour observer (modifiable)
}

// 6. PARSING CARTE SD

void loadRules(const char* filename) {
  File file = SD.open(filename);
  if (!file) {
    Serial.println("Erreur ouverture fichier !");
    while(1);
  }

  Serial.println("\nChargement des règles...");
  rulesCount = 0;

  while (file.available() && rulesCount < MAX_RULES) {
    String line = file.readStringUntil('\n');
    line.trim();
    
    // Ignorer lignes vides ou commentaires ou métadonnées
    if (line.length() == 0 || line.startsWith("#") || line.startsWith("[")) continue;
    if (line.indexOf("->") == -1) continue;

    // Parsing Ligne: "0, 0 -> 0, 0, R"
    
    // 1. Séparer gauche / droite
    int arrowPos = line.indexOf("->");
    String left = line.substring(0, arrowPos);
    String right = line.substring(arrowPos + 2);

    // 2. Extraire les valeurs
    // Gauche: State, Read
    int c1 = left.indexOf(',');
    String s_state = left.substring(0, c1);
    String s_read = left.substring(c1 + 1);

    // Droite: NextState, Write, Dir
    int c2 = right.indexOf(',');
    int c3 = right.lastIndexOf(',');
    String s_next = right.substring(0, c2);
    String s_write = right.substring(c2 + 1, c3);
    String s_dir = right.substring(c3 + 1);

    // 3. Stocker
    rules[rulesCount].currState = s_state.toInt();
    rules[rulesCount].readSym = parseSym(s_read);
    
    if (s_next.indexOf("HALT") != -1) rules[rulesCount].nextState = STATE_HALT;
    else rules[rulesCount].nextState = s_next.toInt();

    rules[rulesCount].writeSym = parseSym(s_write);

    if (s_dir.indexOf('R') != -1) rules[rulesCount].dir = R;
    else if (s_dir.indexOf('L') != -1) rules[rulesCount].dir = L;
    else rules[rulesCount].dir = S;

    rulesCount++;
  }
  file.close();
  Serial.print(rulesCount); Serial.println(" règles chargées.");
}

// Convertit les String en int (gère B et *)
int parseSym(String s) {
  s.trim();
  if (s == "B") return SYM_B;
  if (s == "*") return SYM_WILD;
  return s.toInt();
}