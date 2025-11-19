import paho.mqtt.client as mqtt
import serial
import time

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

# Callback untuk saat terhubung ke broker MQTT
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("home/led")

# Callback untuk saat pesan diterima dari broker MQTT
def on_message(client, userdata, msg):
    message = msg.payload.decode()
    print(f"Received message: {message}")
    if message == "ON":
        ser.write(b'1')
    elif message == "OFF":
        ser.write(b'0')

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect("192.168.43.200", 1883, 60)

client.loop_start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    ser.close()
    client.loop_stop()
    client.disconnect()
    print("Program berhenti.")
