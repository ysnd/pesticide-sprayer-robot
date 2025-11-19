#include <Arduino.h>

/// Variables //////////////////////////////////////////////////////////////////////////////////////////////////////////////
const int encoder_pin = 12;             // Pin 12, donde se conecta el encoder
unsigned int rpm = 0;                   // Revoluciones por minuto calculadas
float velocity = 0;                     // Velocidad en [Km/h]
volatile byte pulses = 0;               // Número de pulsos leidos por el ESP32 en un segundo
unsigned long timeold = 0;              // Tiempo
const unsigned int pulsesperturn = 20;   // Número de muescas que tiene el disco del encoder
const int wheel_diameter = 64;          // Diámetro de la rueda pequeña [mm]
static volatile unsigned long debounce = 0; // Tiempo del rebote

// Declaración de la función counter
void IRAM_ATTR counter();

//// Configuración del ESP32 /////////////////////////////////////////////////////////
void setup() {
    Serial.begin(9600);            // Configuración del puerto serie
    pinMode(encoder_pin, INPUT);   // Configuración del pin 12
    attachInterrupt(digitalPinToInterrupt(encoder_pin), counter, RISING); // Configuración de la interrupción para el pin 12
    pulses = 0;
    rpm = 0;
    timeold = 0;
    Serial.print("Seconds ");
    Serial.print("RPM ");
    Serial.print("Pulses ");
    Serial.println("Velocity[Km/h]");
}

//// Programa principal ///////////////////////////////////////////////////////////////////////
void loop() {
    if (millis() - timeold >= 1000) {  // Se actualiza cada segundo
        noInterrupts();  // No procesar interrupciones durante los cálculos
        rpm = (60 * 1000 / pulsesperturn) / (millis() - timeold) * pulses; // Calculamos las revoluciones por minuto
        velocity = rpm * 3.1416 * wheel_diameter * 60 / 1000000; // Cálculo de la velocidad en [Km/h]
        timeold = millis(); // Almacenamos el tiempo actual
        Serial.print(millis() / 1000); Serial.print("       "); // Se envia al puerto serie el valor de tiempo, de las rpm y los pulsos
        Serial.print(rpm, DEC); Serial.print("   ");
        Serial.print(pulses, DEC); Serial.print("     ");
        Serial.println(velocity, 2);
        pulses = 0;  // Inicializamos los pulsos
        interrupts(); // Reiniciamos el procesamiento de interrupciones
    }
}

//// Fin de programa principal //////////////////////////////////////////////////////////////////////////////////
/////////////////////////// Función que cuenta los pulsos buenos ///////////////////////////////////////////
void IRAM_ATTR counter() {
    if (digitalRead(encoder_pin) && (micros() - debounce > 500) && digitalRead(encoder_pin)) {
        debounce = micros(); // Almacena el tiempo para comprobar que no contamos el rebote que hay en la señal
        pulses++;  // Suma el pulso bueno que entra
    }
}
