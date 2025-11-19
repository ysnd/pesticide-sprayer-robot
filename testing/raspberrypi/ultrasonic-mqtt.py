import paho.mqtt.client as mqtt
import serial
import time

FULL_HEIGHT_CM = 50.0

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

# Callback untuk saat terhubung ke broker MQTT
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("home/tank")

# Callback untuk saat pesan diterima dari broker MQTT
def on_message(client, userdata, msg):
    pass  # Tidak diperlukan dalam proyek ini

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

 
client.connect("192.168.43.200", 1883, 60)

client.loop_start()

try:
    while True:
        if ser.in_waiting > 0:
            distance = ser.readline().decode().strip()
            distance_value = float(distance)
            persen_full = ((FULL_HEIGHT_CM - distance_value)/FULL_HEIGHT_CM)*100
            persen_full = max(0, min(100, persen_full))
            print(f"Tanki Pestisida: {persen_full} %")
            client.publish("home/tank", persen_full)
        time.sleep(1)
except KeyboardInterrupt:
    ser.close()
    client.loop_stop()
    client.disconnect()
    print("Program berhenti.")
