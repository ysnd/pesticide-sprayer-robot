#include <Arduino.h> 
#include <Wire.h> 
#include <Adafruit_TCS34725.h> 
unsigned int motor2_rpm = 58;
float distance_ultrasonic2 = 5.62;
float total_distance2 = 2.1;
#define trigPin 7 
#define echoPin 8 
const int analogPin = A0;  // Pin ADC untuk membaca tegangan baterai 
const int encoder1_pin = 2; // Pin encoder 1 (gunakan pin 0 untuk interrupt 2 pada Leonardo)
const int RPWML = 9;  // Pin PWM uAntuk motor kiri
const int LPWML = 10;  // Pin arah untuk motor kiri
const int RPWMR = 5;  // Pin PWM untuk motor kanan
const int LPWMR = 6;  // Pin arah untuk motor kanan

// Variabel untuk encoder 
unsigned int motor1_rpm = 0;      // RPM motor 1 
volatile byte pulses1 = 0;        // Jumlah pulsa yang dibaca oleh Arduino dari encoder 1 dalam satu detik 
unsigned long timeold = 0;        // Waktu sebelumnya 
const unsigned int pulsesperturn = 20; // Jumlah pulsa per putaran pada disk encoder 
const float wheel_diameter = 0.064; // Diameter roda dalam meter 
const float gearbox_ratio = 1.0 / 16.0; // Rasio gearbox 1/16 
static volatile unsigned long debounce1 = 0; // Waktu debounce untuk encoder 1 
float total_distance1 = 0; // Jarak total yang ditempuh oleh roda 1 dalam meter 

// Variabel untuk sensor ultrasonik dan tegangan 
long duration; 
float distance_ultrasonic; 
float vIn = 0.0; // Tegangan input 

// Variabel untuk sensor warna TCS34725 
Adafruit_TCS34725 tcs = Adafruit_TCS34725(TCS34725_INTEGRATIONTIME_50MS, TCS34725_GAIN_4X); 
float red, green, blue; // Nilai warna 

// Variabel untuk pengaturan waktu 
unsigned long previousMillisDistance = 0; 
unsigned long previousMillisVoltage = 0; 
unsigned long previousMillisSend = 0; 
unsigned long previousMillisColor = 0; 
const long intervalDistance = 1000; // Interval pengukuran jarak dalam milidetik 
const long intervalVoltage = 1000;   // Interval pembacaan tegangan dalam milidetik 
const long intervalSend = 1000;      // Interval pengiriman data dalam milidetik 
const long intervalColor = 1000;     // Interval pembacaan warna dalam milidetik 

// Fungsi setup 
void setup() { 
  pinMode(trigPin, OUTPUT); 
  pinMode(echoPin, INPUT); 
  pinMode(encoder1_pin, INPUT); 
  pinMode(RPWML, OUTPUT);
  pinMode(LPWML, OUTPUT);
  pinMode(RPWMR, OUTPUT);
  pinMode(LPWMR, OUTPUT); 
  Serial.begin(9600); // Inisialisasi komunikasi serial
  attachInterrupt(digitalPinToInterrupt(encoder1_pin), counter1, RISING); 

  // Inisialisasi sensor warna TCS34725 
  if (!tcs.begin()) { 
    Serial.println("Gagal menginisialisasi TCS34725!"); 
    while (1); 
  } 
} 

// Fungsi loop utama 
void loop() { 
  unsigned long currentMillis = millis(); 

  // Pengukuran jarak 
  if (currentMillis - previousMillisDistance >= intervalDistance) { 
    previousMillisDistance = currentMillis; 
    measureDistance(); 
  } 

  // Pembacaan tegangan 
  if (currentMillis - previousMillisVoltage >= intervalVoltage) { 
    previousMillisVoltage = currentMillis; 
    readVoltage(); 
  } 

  // Menghitung dan mengirim data 
  if (currentMillis - previousMillisSend >= intervalSend) { 
    previousMillisSend = currentMillis; 
    calculateAndSend(); 
  } 

  // Pembacaan warna 
  if (currentMillis - previousMillisColor >= intervalColor) { 
    previousMillisColor = currentMillis; 
    readColor(); 
  } 

  if (Serial.available() > 0) { 
    String command = Serial.readStringUntil('\n'); 
    if (command == "maju") { 
      maju(); 
    } else if (command == "mundur") { 
      mundur(); 
    } else if (command == "stop") { 
      stop(); 
    } else if (command == "kanan") { 
      kanan(); 
    } else if (command == "kiri") { 
      kiri(); 
    } 
  } 
} 

// Fungsi untuk mengukur jarak 
void measureDistance() { 
  digitalWrite(trigPin, LOW); 
  delayMicroseconds(2); 
  digitalWrite(trigPin, HIGH); 
  delayMicroseconds(10); 
  digitalWrite(trigPin, LOW); 

  duration = pulseIn(echoPin, HIGH); 
  distance_ultrasonic = (duration * 0.034) / 2; // Menghitung jarak dalam cm 
  if (distance_ultrasonic > 50) { 
    distance_ultrasonic = 50; // Batasi jarak maksimum 
  } 
} 

// Fungsi untuk membaca tegangan 
void readVoltage() { 
  int adcValue = analogRead(analogPin); 
  vIn = (adcValue * 5.0) / 1024.0; // Mengkonversi nilai ADC ke tegangan 
} 

// Fungsi untuk menghitung RPM dan jarak serta mengirim data 
void calculateAndSend() { 
  motor1_rpm = (60 * pulses1) / pulsesperturn; // Hitung RPM motor 1 
  float wheel_rpm1 = motor1_rpm * gearbox_ratio; // Hitung RPM roda 1 
  float velocity1 = wheel_rpm1 * 3.1416 * wheel_diameter / 60; // Kecepatan roda 1 dalam m/s 
  float interval = 1.0; // Interval waktu dalam detik (1 detik) 
  total_distance1 += velocity1 * interval; // Perbarui jarak total roda 1 

  
  Serial.print(motor2_rpm); 
  Serial.print(","); 
  Serial.print(total_distance2, 2); 
  Serial.print(","); 
  Serial.print(distance_ultrasonic2, 2); 
  Serial.print(","); 
  Serial.print(vIn, 2); 
  Serial.print(","); 
  Serial.print(red, 0);  // Mengirimkan nilai RGB 
  Serial.print(","); 
  Serial.print(green, 0); 
  Serial.print(","); 
  Serial.println(blue, 0); // Pastikan setiap baris data diakhiri dengan newline 
  pulses1 = 0; // Reset jumlah pulsa encoder 1 
} 

// Fungsi Interrupt Service Routine (ISR) untuk encoder 1 
void counter1() { 
  if (digitalRead(encoder1_pin) && (micros() - debounce1 > 500)) { 
    debounce1 = micros(); 
    pulses1++; 
  } 
} 

// Fungsi untuk membaca warna dari sensor TCS34725 
void readColor() { 
  uint16_t r, g, b, c; 
   
  // Membaca nilai RGB dari sensor 
  tcs.getRawData(&r, &g, &b, &c); 

  // Normalisasi nilai RGB 
  red = (float)r / c * 255.0; 
  green = (float)g / c * 255.0; 
  blue = (float)b / c * 255.0; 

  // Pembatasan nilai warna agar tidak melebihi 255 
  if (red > 255) red = 255; 
  if (green > 255) green = 255; 
  if (blue > 255) blue = 255; 
} 

// Fungsi untuk mengontrol motor maju 
void maju() { 
  analogWrite(RPWMR, 100);
  analogWrite(LPWMR, 0);
  analogWrite(RPWML, 100);
  analogWrite(LPWML, 0);
} 

// Fungsi untuk mengontrol motor mundur 
void mundur() { 
  analogWrite(RPWMR, 0);
  analogWrite(LPWMR, 100);
  analogWrite(RPWML, 0);
  analogWrite(LPWML, 100);
} 

// Fungsi untuk menghentikan motor 
void stop() { 
  analogWrite(RPWMR, 0);
  analogWrite(LPWMR, 0);
  analogWrite(RPWML, 0);
  analogWrite(LPWML, 0); 
} 

// Fungsi untuk mengontrol motor ke kanan 
void kanan() { 
  analogWrite(RPWMR, 50); // Kanan 1
  analogWrite(LPWMR, 0); // Kiri 1
  analogWrite(RPWML, 0); // Kanan 2
  analogWrite(LPWML, 55);  // Kiri 2  
} 

// Fungsi untuk mengontrol motor ke kiri 
void kiri() { 
  analogWrite(RPWMR, 0); // Kanan 1
  analogWrite(LPWMR, 50); // Kiri 1
  analogWrite(RPWML, 55); // Kanan 2
  analogWrite(LPWML, 0);  // Kiri 1 
} 
