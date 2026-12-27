#include <Arduino_GFX_Library.h>
#include <math.h>
#include <string.h>

// DISPLAY SETUP
#define TFT_CS 10
#define TFT_DC 9
#define TFT_RST 8

Arduino_DataBus *bus = new Arduino_HWSPI(TFT_DC, TFT_CS);
Arduino_GFX *gfx = new Arduino_GC9A01(bus, TFT_RST, 0, true);

// COLORS
#define BLACK 0x0000
#define WHITE 0xFFFF
#define GREEN 0x07E0
#define YELLOW 0xFFE0
#define RED 0xF800
#define DARK 0x3186
#define CYAN 0x07FF
#define BLUE 0x001F
#define PURPLE 0x901F
#define PINK 0xF81F

// DISPLAY MODES
enum DisplayMode {
  CPU_MODE,
  GPU_MODE,
  RAM_MODE,
  BASS_MODE,
  AUDIO_MODE
};

DisplayMode currentMode = CPU_MODE;

const unsigned long MODE_DURATION = 10000;
const unsigned long GAUGE_INTERVAL = 500;
const unsigned long BASS_INTERVAL = 45;
const unsigned long AUDIO_INTERVAL = 35;

unsigned long lastModeChange = 0;
unsigned long lastGaugeUpdate = 0;
unsigned long lastBassUpdate = 0;
unsigned long lastAudioUpdate = 0;

// SIMULATED VALUES
int cpuUsage = 24;
int gpuUsage = 42;
int ramUsage = 38;

// GAUGE SETTINGS
const int GAUGE_SEGMENTS = 60;
const int GAUGE_RADIUS = 92;
const int GAUGE_X = 120;
const int GAUGE_Y = 150;

bool previousActive[GAUGE_SEGMENTS];
uint16_t previousColors[GAUGE_SEGMENTS];

int previousPercentage = -1;

// BASS SETTINGS
const int BASS_BAR_COUNT = 21;
const int BASS_BAR_WIDTH = 5;
const int BASS_BAR_GAP = 4;
const int BASS_BASELINE = 120;
const int BASS_MAX_HEIGHT = 48;

int previousBassHeights[BASS_BAR_COUNT];

// AUDIO SETTINGS
const int AUDIO_BAR_COUNT = 31;
const int AUDIO_BAR_WIDTH = 3;
const int AUDIO_BAR_GAP = 3;
const int AUDIO_BASELINE = 120;
const int AUDIO_MAX_HEIGHT = 35;

int previousAudioHeights[AUDIO_BAR_COUNT];

// GAUGE COLOR
uint16_t getGaugeColor(int value) {
  if (value < 50) return GREEN;
  if (value < 80) return YELLOW;
  return RED;
}

// CENTERED TEXT
void drawCenteredText(const char *text, int y, int textSize, uint16_t color) {
  gfx->setTextSize(textSize);
  gfx->setTextColor(color);

  int textWidth = strlen(text) * 6 * textSize;
  int x = (240 - textWidth) / 2;

  gfx->setCursor(x, y);
  gfx->print(text);
}

// GAUGE BACKGROUND
void drawGaugeBackground() {
  for (int i = 0; i < GAUGE_SEGMENTS; i++) {
    float angle = PI + (PI * i / (GAUGE_SEGMENTS - 1));

    int x = GAUGE_X + cos(angle) * GAUGE_RADIUS;
    int y = GAUGE_Y + sin(angle) * GAUGE_RADIUS;

    gfx->fillCircle(x, y, 4, DARK);

    previousActive[i] = false;
    previousColors[i] = DARK;
  }
}

// GAUGE UPDATE
void updateGauge(int value) {
  value = constrain(value, 0, 100);

  int activeSegments = map(value, 0, 100, 0, GAUGE_SEGMENTS);
  uint16_t activeColor = getGaugeColor(value);

  for (int i = 0; i < GAUGE_SEGMENTS; i++) {
    bool active = i < activeSegments;
    uint16_t color = active ? activeColor : DARK;

    if (previousActive[i] != active || previousColors[i] != color) {
      float angle = PI + (PI * i / (GAUGE_SEGMENTS - 1));

      int x = GAUGE_X + cos(angle) * GAUGE_RADIUS;
      int y = GAUGE_Y + sin(angle) * GAUGE_RADIUS;

      gfx->fillCircle(x, y, 4, color);

      previousActive[i] = active;
      previousColors[i] = color;
    }
  }

  if (value != previousPercentage) {

    // SMALLER CENTERED CLEARING AREA
    gfx->fillRect(70, 106, 100, 40, BLACK);

    char percentageText[6];

    snprintf(
      percentageText,
      sizeof(percentageText),
      "%d%%",
      value
    );

    drawCenteredText(percentageText, 111, 3, WHITE);

    previousPercentage = value;
  }
}

// GAUGE PAGE
void drawGaugePage(const char *label, int value) {
  gfx->fillScreen(BLACK);

  previousPercentage = -1;

  drawCenteredText(label, 29, 3, CYAN);

  drawGaugeBackground();

  updateGauge(value);
}

// BASS PAGE
void drawBassPage() {
  gfx->fillScreen(BLACK);

  drawCenteredText("BASS MODE", 35, 2, CYAN);

  gfx->drawFastHLine(
    22,
    BASS_BASELINE,
    196,
    DARK
  );

  for (int i = 0; i < BASS_BAR_COUNT; i++) {
    previousBassHeights[i] = -1;
  }
}

uint16_t getBassColor(int index) {
  if (index < 7) return CYAN;
  if (index < 14) return PURPLE;
  return PINK;
}

// BASS VISUALIZER
void updateBassVisualizer() {
  for (int i = 0; i < BASS_BAR_COUNT; i++) {

    float wave1 = sin(millis() * 0.004 + i * 0.48);
    float wave2 = sin(millis() * 0.002 + i * 0.85);

    float combined = abs(wave1 * 0.65 + wave2 * 0.35);

    int height = 5 + combined * BASS_MAX_HEIGHT;

    height = constrain(height, 4, BASS_MAX_HEIGHT);

    if (height != previousBassHeights[i]) {

      int x = 23 + i * (BASS_BAR_WIDTH + BASS_BAR_GAP);

      gfx->fillRect(
        x,
        BASS_BASELINE - BASS_MAX_HEIGHT,
        BASS_BAR_WIDTH,
        BASS_MAX_HEIGHT * 2,
        BLACK
      );

      gfx->fillRect(
        x,
        BASS_BASELINE - height,
        BASS_BAR_WIDTH,
        height * 2,
        getBassColor(i)
      );

      previousBassHeights[i] = height;
    }
  }
}

// NORMAL AUDIO PAGE
void drawAudioPage() {
  gfx->fillScreen(BLACK);

  drawCenteredText("AUDIO", 35, 2, CYAN);

  gfx->drawFastHLine(
    25,
    AUDIO_BASELINE,
    190,
    DARK
  );

  for (int i = 0; i < AUDIO_BAR_COUNT; i++) {
    previousAudioHeights[i] = -1;
  }
}

uint16_t getAudioColor(int index) {
  if (index < 10) return BLUE;
  if (index < 21) return CYAN;
  return PURPLE;
}

// NORMAL AUDIO VISUALIZER
void updateAudioVisualizer() {
  for (int i = 0; i < AUDIO_BAR_COUNT; i++) {

    float wave1 = sin(millis() * 0.005 + i * 0.35);
    float wave2 = sin(millis() * 0.009 - i * 0.22);
    float wave3 = sin(millis() * 0.002 + i * 0.7);

    float combined = abs(
      wave1 * 0.45 +
      wave2 * 0.30 +
      wave3 * 0.25
    );

    int height = 3 + combined * AUDIO_MAX_HEIGHT;

    height = constrain(height, 3, AUDIO_MAX_HEIGHT);

    if (height != previousAudioHeights[i]) {

      int x = 27 + i * (AUDIO_BAR_WIDTH + AUDIO_BAR_GAP);

      gfx->fillRect(
        x,
        AUDIO_BASELINE - AUDIO_MAX_HEIGHT,
        AUDIO_BAR_WIDTH,
        AUDIO_MAX_HEIGHT * 2,
        BLACK
      );

      gfx->fillRect(
        x,
        AUDIO_BASELINE - height,
        AUDIO_BAR_WIDTH,
        height * 2,
        getAudioColor(i)
      );

      previousAudioHeights[i] = height;
    }
  }
}

// SWITCH MODES
void switchMode() {
  currentMode = (DisplayMode)((currentMode + 1) % 5);

  if (currentMode == CPU_MODE) {
    drawGaugePage("CPU", cpuUsage);
  }
  else if (currentMode == GPU_MODE) {
    drawGaugePage("GPU", gpuUsage);
  }
  else if (currentMode == RAM_MODE) {
    drawGaugePage("RAM", ramUsage);
  }
  else if (currentMode == BASS_MODE) {
    drawBassPage();
  }
  else if (currentMode == AUDIO_MODE) {
    drawAudioPage();
  }

  lastModeChange = millis();
}

// SETUP
void setup() {
  gfx->begin();
  gfx->fillScreen(BLACK);

  randomSeed(analogRead(A0));

  for (int i = 0; i < BASS_BAR_COUNT; i++) {
    previousBassHeights[i] = -1;
  }

  for (int i = 0; i < AUDIO_BAR_COUNT; i++) {
    previousAudioHeights[i] = -1;
  }

  drawGaugePage("CPU", cpuUsage);

  lastModeChange = millis();
}

// MAIN LOOP
void loop() {
  unsigned long now = millis();

  if (now - lastModeChange >= MODE_DURATION) {
    switchMode();
  }

  // CPU / GPU / RAM
  if (
    currentMode != BASS_MODE &&
    currentMode != AUDIO_MODE &&
    now - lastGaugeUpdate >= GAUGE_INTERVAL
  ) {
    lastGaugeUpdate = now;

    if (currentMode == CPU_MODE) {
      cpuUsage = random(10, 96);
      updateGauge(cpuUsage);
    }
    else if (currentMode == GPU_MODE) {
      gpuUsage = random(5, 100);
      updateGauge(gpuUsage);
    }
    else if (currentMode == RAM_MODE) {
      ramUsage = random(25, 85);
      updateGauge(ramUsage);
    }
  }

  // BASS ANIMATION
  if (
    currentMode == BASS_MODE &&
    now - lastBassUpdate >= BASS_INTERVAL
  ) {
    lastBassUpdate = now;
    updateBassVisualizer();
  }

  // AUDIO ANIMATION
  if (
    currentMode == AUDIO_MODE &&
    now - lastAudioUpdate >= AUDIO_INTERVAL
  ) {
    lastAudioUpdate = now;
    updateAudioVisualizer();
  }
}