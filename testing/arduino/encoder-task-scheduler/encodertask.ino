#include <Arduino.h>
#include <TaskScheduler.h>

// Variabel
int encoder_pin = 2;             
unsigned int motor_rpm = 0;       
float velocity = 0;               
volatile byte pulses = 0;         
unsigned long timeold = 0;        
const unsigned int pulsesperturn = 20; 
const float wheel_diameter = 0.064; // Diameter roda dalam meter
const float gearbox_ratio = 1.0 / 16.0; 
static volatile unsigned long debounce = 0; 
float distance = 0;               

// Scheduler
Scheduler runner;

// Task Definitions
void calculateMetrics();
Task t1(1000, TASK_FOREVER, &calculateMetrics); // Task untuk menghitung RPM, kecepatan, dan jarak setiap detik

// Fungsi Interrupt Service Routine (ISR)
void counter() {
  if (digitalRead(encoder_pin) && (micros() - debounce > 500)) {
    debounce = micros();
    pulses++;
  }
}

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
  
  // Add tasks to the scheduler
  runner.addTask(t1);
  
  // Enable tasks
  t1.enable();
}

void loop() {
  runner.execute();
}

void calculateMetrics() {
  noInterrupts(); 
  motor_rpm = (60 * pulses) / pulsesperturn; // Hitung RPM motor
  float wheel_rpm = motor_rpm * gearbox_ratio;
  velocity = wheel_rpm * 3.1416 * wheel_diameter / 60; // Kecepatan dalam [m/s]
  float interval = 1.0; // Interval waktu dalam detik (1 detik)
  distance += velocity * interval; // Perbarui jarak total
  timeold = millis(); 

  Serial.print(millis() / 1000); Serial.print("       "); 
  Serial.print(motor_rpm, DEC); Serial.print("       ");
  Serial.print(wheel_rpm, DEC); Serial.print("       ");
  Serial.print(pulses, DEC); Serial.print("     ");
  Serial.print(velocity, 2); Serial.print("      ");
  Serial.println(distance, 2);
  
  pulses = 0; 
  interrupts(); 
}
