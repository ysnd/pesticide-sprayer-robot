import paho.mqtt.client as mqtt
import serial
import time

FULL_HEIGHT_CM = 50.0
vmax = 4.2
vmin = 3.0

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

# Callback untuk saat terhubung ke broker MQTT
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("home/tank")
    client.subscribe("home/batt")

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
            data = ser.readline().decode('utf-8').strip()
            print(f"Data received: {data}")  # Debugging data received
            if data:  # Pastikan data tidak kosong
                try:
                    # Pisahkan data RPM, jarak total, jarak air, dan tegangan baterai
                    rpm_str, total_distance_str, distance_str, vin_str = data.split(',')
                    motor_rpm = float(rpm_str)
                    total_distance = float(total_distance_str)
                    distance_value = float(distance_str)
                    vin_value = float(vin_str)
                    
                    # Hitung persentase kapasitas tangki
                    persen_full = ((FULL_HEIGHT_CM - distance_value) / FULL_HEIGHT_CM) * 100
                    persen_full = max(0, min(100, persen_full))
                    
                    # Hitung persentase kapasitas baterai
                    battery_percentage = ((vin_value - vmin) / (vmax - vmin)) * 100
                    battery_percentage = max(0, min(100, battery_percentage))
                    
                    # Cetak dan kirim data ke MQTT dengan dua angka di belakang koma
                    print(f"Motor RPM: {motor_rpm}, Jarak: {total_distance} m")
                    print(f"Tanki Pestisida: {persen_full:.2f} %")
                    print(f"Baterai: {battery_percentage:.2f} %")
                    client.publish("home/tank", f"{persen_full:.2f}")
                    client.publish("home/batt", f"{battery_percentage:.2f}")
                    client.publish("home/motor_rpm", f"{motor_rpm}")
                    client.publish("home/total_distance", f"{total_distance}")
                except ValueError:
                    print(f"Received invalid data: {data}")
            else:
                print("No data received from serial")
        time.sleep(1)  # Kurangi waktu sleep untuk meningkatkan responsivitas
except KeyboardInterrupt:
    ser.close()
    client.loop_stop()
    client.disconnect()
    print("Program berhenti.")
