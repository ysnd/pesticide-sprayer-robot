#define sensorPin 14  // Pin digital untuk sensor IR
volatile unsigned int count = 0;  // Variabel untuk menghitung slot
unsigned long timePrevious = 0;
unsigned long interval = 1000;  // Interval waktu dalam milidetik untuk pengukuran

void setup() {
  Serial.begin(9600);
  pinMode(sensorPin, INPUT);
  attachInterrupt(digitalPinToInterrupt(sensorPin), countSlot, FALLING);  // Interrupt pada tepi jatuh sinyal
}

void loop() {
  unsigned long timeNow = millis();
  if (timeNow - timePrevious >= interval) {
    noInterrupts();  // Nonaktifkan interrupt sementara
    unsigned int countCopy = count;
    count = 0;
    interrupts();  // Aktifkan kembali interrupt

    float rpm = (countCopy / 20.0) * (60000.0 / interval);  // Hitung RPM
    Serial.print("RPM: ");
    Serial.println(rpm);

    timePrevious = timeNow;
  }
}

void countSlot() {
  count++;
}
