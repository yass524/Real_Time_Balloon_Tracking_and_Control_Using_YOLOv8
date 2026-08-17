
#include <math.h>

// Motor X
#define X_STEP_PIN  2  
#define X_DIR_PIN   3  

// Motor Y
#define Y_STEP_PIN  5 
#define Y_DIR_PIN   6    

// Gun Control
#define GUN_PIN     8

#define DELAY_US  500
#define FOV_DEGREES 72.0
#define RESOLUTION 320.0
#define CAMERA_TO_TARGET_CM 180.0
#define DEG_TO_RAD (PI / 180.0)
#define STEPS_PER_CM 1.415  // Update if microstepping or gear ratio changes

#define DEAD_ZONE_PIXELS 5
#define MIN_MOVE_CM 0.5
#define MAX_JUMP_CM 20.0

#define X_SHIFT_PIXELS -34 // Compensation for camera offset
#define Y_SHIFT_PIXELS -14 // Optional vertical tuning

float currentX_cm = 0;
float currentY_cm = 0;
bool shootFlag = false;

unsigned long lastSeenTime = 0;
const unsigned long TIMEOUT_MS = 2000; // Recenter after 2 seconds of no input

void setup() {
    pinMode(X_STEP_PIN, OUTPUT);
    pinMode(X_DIR_PIN, OUTPUT);
    pinMode(Y_STEP_PIN, OUTPUT);
    pinMode(Y_DIR_PIN, OUTPUT);
    pinMode(GUN_PIN, OUTPUT);

    digitalWrite(GUN_PIN, LOW);
    Serial.begin(115200);

    lastSeenTime = millis();
}

void moveMotor(int stepPin, int dirPin, float distance_cm) {
    int steps = abs(distance_cm * STEPS_PER_CM);
    if (steps > 0) {
        digitalWrite(dirPin, distance_cm >= 0 ? HIGH : LOW);
        delay(5);
        for (int i = 0; i < steps; i++) {
            digitalWrite(stepPin, HIGH);
            delayMicroseconds(DELAY_US);
            digitalWrite(stepPin, LOW);
            delayMicroseconds(DELAY_US);
        }
    }
}

void triggerGun() {
    digitalWrite(GUN_PIN, HIGH);
    delay(100);
    digitalWrite(GUN_PIN, LOW);
    shootFlag = false;
}

void processCoordinates(String data) {
    int commaIndex = data.indexOf(',');
    if (commaIndex == -1) return;

    float x = data.substring(0, commaIndex).toFloat();
    float y = data.substring(commaIndex + 1).toFloat();

    float dx = x - (RESOLUTION / 2.0) + X_SHIFT_PIXELS;
    float dy = y - (RESOLUTION / 2.0) + Y_SHIFT_PIXELS;

    if (abs(dx) <= DEAD_ZONE_PIXELS && abs(dy) <= DEAD_ZONE_PIXELS) {
        shootFlag = true;
        return;
    }

    float degPerPixel = FOV_DEGREES / RESOLUTION;
    float angleX_rad = (dx * degPerPixel) * DEG_TO_RAD;
    float angleY_rad = (dy * degPerPixel) * DEG_TO_RAD;

    angleX_rad = constrain(angleX_rad, -PI/2, PI/2);
    angleY_rad = constrain(angleY_rad, -PI/2, PI/2);

    float targetX_cm = CAMERA_TO_TARGET_CM * angleX_rad;
    float targetY_cm = CAMERA_TO_TARGET_CM * angleY_rad;

    float deltaX_cm = targetX_cm - currentX_cm;
    float deltaY_cm = targetY_cm - currentY_cm;

    if (abs(deltaX_cm) > MAX_JUMP_CM || abs(deltaY_cm) > MAX_JUMP_CM) return;

    if (abs(deltaX_cm) >= MIN_MOVE_CM) moveMotor(X_STEP_PIN, X_DIR_PIN, deltaX_cm);
    if (abs(deltaY_cm) >= MIN_MOVE_CM) moveMotor(Y_STEP_PIN, Y_DIR_PIN, -deltaY_cm);  // Reversed Y

    currentX_cm = targetX_cm;
    currentY_cm = targetY_cm;

    shootFlag = true;
}

void loop() {
    if (Serial.available()) {
        String input = Serial.readStringUntil('\n');
        input.trim();
        processCoordinates(input);
        lastSeenTime = millis();  // Reset the recenter timer
    }

    if (shootFlag) {
        triggerGun();
    }

    // Recenter if no target for TIMEOUT_MS
    if (millis() - lastSeenTime > TIMEOUT_MS) {
        float deltaX = -currentX_cm;
        float deltaY = -currentY_cm;

        if (abs(deltaX) >= MIN_MOVE_CM) moveMotor(X_STEP_PIN, X_DIR_PIN, deltaX);
        if (abs(deltaY) >= MIN_MOVE_CM) moveMotor(Y_STEP_PIN, Y_DIR_PIN, -deltaY);  // Reversed

        currentX_cm = 0;
        currentY_cm = 0;
        lastSeenTime = millis();  // Prevent immediate repeat
    }
}