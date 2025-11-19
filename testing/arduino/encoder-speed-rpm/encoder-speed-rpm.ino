/// Variables //////////////////////////////////////////////////////////////////////////////////////////////////////////////
int encoder_pin = 3;             // Pin 3, dimana encoder terhubung (pin interrupt 0 di Arduino Leonardo)
unsigned int rpm = 0;            // Revolusi per menit yang dihitung
float velocity = 0;              // Kecepatan dalam [Km/h]
volatile byte pulses = 0;        // Jumlah pulsa yang dibaca oleh Arduino dalam satu detik
unsigned long timeold = 0;       // Waktu 
unsigned int pulsesperturn = 20; // Jumlah muesca yang dimiliki disk encoder
const int wheel_diameter = 64;   // Diameter roda kecil [mm]
static volatile unsigned long debounce = 0; // Waktu debounce
////  Konfigurasi Arduino ///////////////////////////////////////////////////////////////
void setup(){
   Serial.begin(9600); // Konfigurasi port serial  
   pinMode(encoder_pin, INPUT); // Konfigurasi pin nomor 3
   attachInterrupt(digitalPinToInterrupt(encoder_pin), counter, RISING); // Konfigurasi interrupt untuk pin 3
   pulses = 0;
   rpm = 0;
   timeold = 0;
   Serial.print("Seconds ");
   Serial.print("RPM ");
   Serial.print("Pulses ");
   Serial.println("Velocity[Km/h]");
}
////  Program utama /////////////////////////////////////////////////////////////////////
void loop(){
   if (millis() - timeold >= 1000){  // Update setiap detik
      noInterrupts(); // Matikan interrupt saat kalkulasi
      rpm = (60 * 1000 / pulsesperturn ) / (millis() - timeold) * pulses; // Hitung revolusi per menit
      velocity = rpm * 3.1416 * wheel_diameter * 60 / 1000000; // Hitung kecepatan dalam [Km/h]
      timeold = millis(); // Simpan waktu saat ini
      Serial.print(millis()/1000); Serial.print("       ");
      Serial.print(rpm, DEC); Serial.print("   ");
      Serial.print(pulses, DEC); Serial.print("     ");
      Serial.println(velocity, 2); 
      pulses = 0;  // Reset jumlah pulsa
      interrupts(); // Hidupkan kembali interrupt
   }
}
//// Akhir program utama //////////////////////////////////////////////////////////////////
/////////////////////////// Fungsi untuk menghitung pulsa yang valid ///////////////////////////////////////////
void counter(){
  if(digitalRead(encoder_pin) && (micros()-debounce > 500) && digitalRead(encoder_pin)) { 
        debounce = micros(); // Simpan waktu untuk memastikan tidak ada debounce
        pulses++; // Tambahkan pulsa yang valid
  } 
}
