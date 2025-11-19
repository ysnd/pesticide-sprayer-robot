int Vs_pin = A0;
int Vd = 0;
float Vo, Bat;

void setup() {
Serial.begin(9600);
}

void loop() {
Vd = analogRead(Vs_pin);
delay(200);
Vo = Vd/1023.0*5.0;
Bat = ((Vo - 3.47)/(4.85-3.47))*100;
Serial.print("Baterai : ");
Serial.print(Bat);
Serial.println(" %");
Serial.print("Vo : ");
Serial.print(Vo);
Serial.println(" Volt");

}
