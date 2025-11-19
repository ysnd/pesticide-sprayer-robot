#include <TaskScheduler.h>

#define sensorPin A0  // Pin digital untuk sensor IR
volatile unsigned int count = 0;  // Variabel untuk menghitung slot

Scheduler runner;  // Buat objek Scheduler

void countSlot();  // Deklarasi fungsi untuk interrupt
void measureRPM();  // Deklarasi fungsi untuk menghitung RPM

// Buat tugas untuk menghitung RPM setiap 1000 ms
Task t1(1000, TASK_FOREVER, &measureRPM);

void setup() {
  Serial.begin(9600);
  pinMode(sensorPin, INPUT);
  attachInterrupt(digitalPinToInterrupt(sensorPin), countSlot, FALLING);  // Interrupt pada tepi jatuh sinyal
  
  runner.init();  // Inisialisasi scheduler
  runner.addTask(t1);  // Tambahkan tugas ke scheduler
  t1.enable();  // Aktifkan tugas
}

void loop() {
  runner.execute();  // Jalankan scheduler
}

void countSlot() {
  count++;
}

void measureRPM() {
  noInterrupts();  // Nonaktifkan interrupt sementara
  unsigned int countCopy = count;
  count = 0;
  interrupts();  // Aktifkan kembali interrupt

  float rpm = (countCopy / 20.0) * 60.0;  // Hitung RPM
  Serial.print("RPM: ");
  Serial.println(rpm);
}
