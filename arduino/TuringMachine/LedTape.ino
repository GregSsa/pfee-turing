#include <Adafruit_NeoPixel.h>

// Configuration du ruban
#define LED_PIN    6
#define LED_COUNT  60 // TODO Nombre de LEDs
#define BRIGHTNESS 50 // Luminosité (0-255)

Adafruit_NeoPixel strip(LED_COUNT, LED_PIN, NEO_GRB + NEO_KHZ800);

uint32_t colors[] = {
  strip.Color(255, 0, 0),   // 0: Rouge
  strip.Color(0, 255, 0),   // 1: Vert
  strip.Color(0, 0, 255),   // 2: Bleu
  strip.Color(255, 255, 0), // 3: Jaune
  strip.Color(0, 255, 255), // 4: Cyan
  strip.Color(255, 0, 255), // 5: Magenta
  strip.Color(255, 255, 255),// 6: Blanc fort
  strip.Color(128, 0, 128), // 7: Violet
  strip.Color(255, 165, 0), // 8: Orange
  strip.Color(128, 128, 128)// 9: Gris
};
uint32_t colorBlank = strip.Color(0, 0, 0); // B (-1) = Éteint

// Initialisation du ruban
void setupLeds() {
  strip.begin();
  strip.show(); // Tout éteindre au début
  strip.setBrightness(BRIGHTNESS);
}

// Convertit un symbole entier en couleur et l'affiche sur une LED précise
void writeSymbolToLed(int index, int symbol) {
  if (index < 0 || index >= LED_COUNT) return; // TODO rajoue LED erreur

  if (symbol == -1 || symbol == 1000) {
    strip.setPixelColor(index, colorBlank);
  } else if (symbol >= 0 && symbol <= 9) {
    strip.setPixelColor(index, colors[symbol]);
  }
  
  strip.show();
}

// Fonction pour charger une donnée initiale sur la bande (ex: "101")
// Appelée au démarrage
void loadInitialData(String data) {
  for(int i=0; i<data.length(); i++) {
    // Astuce char to int: '3' - '0' = 3
    int sym = data.charAt(i) - '0'; 
    writeSymbolToLed(i, sym);
  }
}

void highlightHead(int index) {
}


