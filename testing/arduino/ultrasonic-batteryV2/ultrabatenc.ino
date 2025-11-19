#include <Arduino.h>
#include <TaskScheduler.h>

// Deklarasi pin
#define trigPin 7
#define echoPin 8
const int analogPin = A0;  // Pin ADC untuk membaca tegangan baterai
int encoder_pin = 2;       // Pin encoder

// Variabel
float vIn = 0.0;           // Tegangan input
long duration;
float distance;
unsigned int motor_rpm = 0;      // RPM motor
volatile byte pulses = 0;        // Jumlah pulsa yang dibaca oleh Arduino dalam satu detik
unsigned long timeold = 0;       // Waktu sebelumnya
const unsigned int pulsesperturn = 20; // Jumlah muescas pada disk encoder
const float wheel_diameter = 0.064; // Diameter roda dalam meter
const float gearbox_ratio = 1.0 / 16.0; // Rasio gearbox 1/16
static volatile unsigned long debounce = 0; // Waktu debounce
float total_distance = 0; // Jarak total yang ditempuh dalam meter

// Membuat scheduler
Scheduler ts;

// Deklarasi tugas
void measureDistance();
void readVoltage();
void calculateAndSend();
void counter();

Task t1(1000, TASK_FOREVER, &measureDistance, &ts, true);
Task t2(1000, TASK_FOREVER, &readVoltage, &ts, true);
Task t3(1000, TASK_FOREVER, &calculateAndSend, &ts, true);

// Fungsi setup
void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(encoder_pin, INPUT);
  Serial.begin(115200); // Inisialisasi komunikasi serial
  attachInterrupt(digitalPinToInterrupt(encoder_pin), counter, RISING);
  timeold = millis();

  Serial.println("Motor RPM,Distance[m],Water Distance,Voltage");
}

// Fungsi loop utama
void loop() {
  ts.execute();
}

// Fungsi untuk mengukur jarak
void measureDistance() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  duration = pulseIn(echoPin, HIGH);
  distance = (duration * 0.034) / 2; // Menghitung jarak dalam cm
  if (distance > 50) {
    distance = 50;
  }
}

// Fungsi untuk membaca tegangan
void readVoltage() {
  int adcValue = analogRead(analogPin);
  vIn = (adcValue * 5.0) / 1024.0; // Mengkonversi nilai ADC ke tegangan
}

// Fungsi untuk menghitung RPM dan jarak serta mengirim data
void calculateAndSend() {
  motor_rpm = (60 * pulses) / pulsesperturn; // Hitung RPM motor
  float wheel_rpm = motor_rpm * gearbox_ratio; // Hitung RPM roda
  float velocity = wheel_rpm * 3.1416 * wheel_diameter / 60; // Kecepatan dalam m/s
  float interval = 1.0; // Interval waktu dalam detik (1 detik)
  total_distance += velocity * interval; // Perbarui jarak total

  // Kirim data ke Serial
  Serial.print(motor_rpm);
  Serial.print(",");
  Serial.print(total_distance, 2);
  Serial.print(",");
  Serial.print(distance, 2);
  Serial.print(",");
  Serial.println(vIn, 2);

  pulses = 0; // Reset jumlah pulsa
}

// Fungsi Interrupt Service Routine (ISR)
void counter() {
  if (digitalRead(encoder_pin) && (micros() - debounce > 500)) {
    debounce = micros();
    pulses++;
  }
}
