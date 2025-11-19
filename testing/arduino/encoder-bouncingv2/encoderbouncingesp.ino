#include <Arduino.h>
#include <TaskScheduler.h>

// Variabel
const int encoder_pin = 14;             // Pin 2, dimana encoder terhubung       
unsigned int motor_rpm = 0;            // RPM motor
volatile byte pulses = 0;              // Jumlah pulsa yang dibaca oleh ESP32 dalam satu detik
unsigned long timeold = 0;             // Waktu sebelumnya
const unsigned int pulsesperturn = 20; // Jumlah muescas pada disk encoder
const float wheel_diameter = 0.064;    // Diameter roda dalam meter
const float gearbox_ratio = 1.0 / 16.0; // Rasio gearbox 1/16
static volatile unsigned long debounce = 0; // Waktu debounce
float distance = 0;                    // Jarak total yang ditempuh dalam meter

// Scheduler
Scheduler runner;

// Fungsi Interrupt Service Routine (ISR)
void IRAM_ATTR counter() {
  if (digitalRead(encoder_pin) && (micros() - debounce > 500)) {
    debounce = micros();
    pulses++;
  }
}

// Fungsi untuk menghitung RPM dan jarak
void calculateAndSend() {
  motor_rpm = (60 * pulses) / pulsesperturn; // Hitung RPM motor
  float wheel_rpm = motor_rpm * gearbox_ratio; // Hitung RPM roda
  float velocity = wheel_rpm * 3.1416 * wheel_diameter / 60; // Kecepatan dalam m/s
  float interval = 1.0; // Interval waktu dalam detik (1 detik)
  distance += velocity * interval; // Perbarui jarak total
  
  // Kirim data ke Serial
  Serial.print(motor_rpm);
  Serial.print(",");
  Serial.println(distance, 2);

  pulses = 0; // Reset jumlah pulsa
}

Task t1(1000, TASK_FOREVER, &calculateAndSend); // Tugas untuk menghitung dan mengirim data setiap 1 detik

// Fungsi setup
void setup() {
  Serial.begin(115200);
  pinMode(encoder_pin, INPUT);
  attachInterrupt(digitalPinToInterrupt(encoder_pin), counter, RISING);

  pulses = 0;
  motor_rpm = 0;
  timeold = millis();

  Serial.println("Motor RPM,Distance[m]");

  runner.init();
  runner.addTask(t1);
  t1.enable();
}

// Fungsi loop utama
void loop() {
  runner.execute();
}
