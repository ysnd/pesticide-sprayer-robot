
#include <TaskScheduler.h>

// Variabel
int encoder_pin = 13;
unsigned int motor_rpm = 0;
float velocity = 0;
volatile byte pulses = 0;
unsigned long timeold = 0;
const unsigned int pulsesperturn = 20;
const float wheel_diameter = 0.064; // Diameter roda dalam meter
const float gearbox_ratio = 1.0 / 16.0;
static volatile unsigned long debounce = 0;
float distance = 0;

// Deklarasi Scheduler
Scheduler runner;

// Fungsi Interrupt Service Routine (ISR)
void IRAM_ATTR counter() {
  if (digitalRead(encoder_pin) && (micros() - debounce > 500)) {
    debounce = micros();
    pulses++;
  }
}

// Fungsi untuk perhitungan RPM dan Jarak
void calculateRPMandDistance() {
  noInterrupts();
  motor_rpm = (60 * pulses) / pulsesperturn; // Hitung RPM motor
  float wheel_rpm = motor_rpm * gearbox_ratio;
  velocity = wheel_rpm * 3.1416 * wheel_diameter / 60; // Kecepatan dalam [m/s]
  float interval = 1.0; // Interval waktu dalam detik (1 detik)
  distance += velocity * interval; // Perbarui jarak total
  timeold = millis();
  
  Serial.print("Motor     : ");
  Serial.print(motor_rpm, DEC); Serial.println(" [RPM]");
  Serial.print("Roda      : ");
  Serial.print(wheel_rpm, DEC); Serial.println(" [RPM]");
  Serial.print("Pulsa     : ");
  Serial.println(pulses, DEC);
  Serial.print("Kecepatan : ");
  Serial.print(velocity, 2); Serial.println(" [m/s]");
  Serial.print("Jarak     : ");
  Serial.print(distance, 2); Serial.println(" [m]");
  Serial.println("----------------------------");

  pulses = 0;
  interrupts();
}

// Tugas terjadwal untuk perhitungan RPM dan Jarak
Task task1(1000, TASK_FOREVER, &calculateRPMandDistance);

// Fungsi setup
void setup() {
  Serial.begin(115200);
  pinMode(encoder_pin, INPUT);
  attachInterrupt(digitalPinToInterrupt(encoder_pin), counter, RISING);
  pulses = 0;
  motor_rpm = 0;
  timeold = millis();

  Serial.print("Seconds ");
  Serial.print("Motor RPM ");
  Serial.print("Wheel RPM ");
  Serial.print("Pulses ");
  Serial.print("Velocity[m/s] ");
  Serial.println("Distance[m]");

  // Tambahkan tugas ke runner
  runner.addTask(task1);
  task1.enable();
}

// Fungsi loop utama
void loop() {
  runner.execute(); // Jalankan scheduler
}
