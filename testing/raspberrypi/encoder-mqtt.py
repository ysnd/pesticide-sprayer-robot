import paho.mqtt.client as mqtt
import serial
import time

# Konfigurasi
FULL_HEIGHT_CM = 50.0  # Misalkan ini tinggi maksimum tanki, sesuaikan dengan kebutuhan
vmax = 4.2  # Tegangan maksimum baterai
vmin = 3.0  # Tegangan minimum baterai

# Setup Serial
SERIAL_PORT = 'COM12' 
BAUD_RATE = 115200
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
time.sleep(2)  # Tunggu beberapa detik agar koneksi stabil

# Fungsi MQTT
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("motor/rpm")
    client.subscribe("motor/distance")

def on_message(client, userdata, msg):
    pass

# Setup MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("192.168.50.215", 1883, 60)  

client.loop_start()

try:
    while True:
        if ser.in_waiting > 0:
            data = ser.readline().decode().strip()
            if data:
                try:
                     
                    rpm_str, distance_str = data.split(',')
                    rpm_value = float(rpm_str)
                    distance_value = float(distance_str)

                    # Hitung tanki jika diperlukan (tidak perlu jika hanya RPM dan distance)
                    persen_full = ((FULL_HEIGHT_CM - distance_value) / FULL_HEIGHT_CM) * 100
                    persen_full = max(0, min(100, persen_full))

                    # Kirim data ke MQTT
                    print(f"Motor RPM: {rpm_value:.2f}")
                    print(f"Jarak: {distance_value:.2f} cm")
                    print(f"Tanki Pestisida: {persen_full:.2f} %")
                    
                    client.publish("motor/rpm", f"{rpm_value:.2f}")
                    client.publish("motor/distance", f"{distance_value:.2f}")
                    client.publish("home/tank", f"{persen_full:.2f}")

                except ValueError:
                    print(f"Received invalid data: {data}")

        time.sleep(3)

except KeyboardInterrupt:
    ser.close()
    client.loop_stop()
    client.disconnect()
    print("Program berhenti.")
