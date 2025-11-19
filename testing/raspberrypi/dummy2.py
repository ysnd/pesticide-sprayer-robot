import tkinter as tk
from tkinter import ttk
import paho.mqtt.client as mqtt

# Konfigurasi broker MQTT
MQTT_BROKER = "192.168.43.20"  # Ganti dengan IP broker MQTT kamu
MQTT_PORT = 1883
MQTT_TOPIC_RPM = "motor/rpm"
MQTT_TOPIC_DISTANCE = "motor/distance"
MQTT_TOPIC_TANK = "home/tank"
MQTT_TOPIC_BATT = "home/batt"
MQTT_TOPIC_COLOR = "sensor/color"

# Membuat koneksi MQTT
mqtt_client = mqtt.Client()

def connect_mqtt():
    try:
        mqtt_client.connect(MQTT_BROKER, MQTT_PORT)
        mqtt_client.loop_start()
        print("Connected to MQTT broker.")
    except Exception as e:
        print(f"Failed to connect to MQTT broker: {e}")

# Callback fungsi untuk tombol
def publish_data():
    try:
        # Ambil data dari input
        rpm_value = rpm_entry.get()
        distance_value = distance_entry.get()
        persen_full = tank_entry.get()
        persen_battery = batt_entry.get()
        red = color_red_entry.get()
        green = color_green_entry.get()
        blue = color_blue_entry.get()

        # Publish data ke MQTT
        mqtt_client.publish(MQTT_TOPIC_RPM, rpm_value)
        mqtt_client.publish(MQTT_TOPIC_DISTANCE, distance_value)
        mqtt_client.publish(MQTT_TOPIC_TANK, persen_full)
        mqtt_client.publish(MQTT_TOPIC_BATT, persen_battery)
        mqtt_client.publish(MQTT_TOPIC_COLOR, f"{red},{green},{blue}")

        # Informasi bahwa data telah dikirim
        status_label.config(text="Data sent successfully!")
    except Exception as e:
        status_label.config(text=f"Error: {e}")

# Membuat GUI
root = tk.Tk()
root.title("MQTT Data Publisher")

# Layout
ttk.Label(root, text="RPM:").grid(column=0, row=0, padx=10, pady=5, sticky="e")
rpm_entry = ttk.Entry(root)
rpm_entry.grid(column=1, row=0, padx=10, pady=5)

ttk.Label(root, text="Distance (cm):").grid(column=0, row=1, padx=10, pady=5, sticky="e")
distance_entry = ttk.Entry(root)
distance_entry.grid(column=1, row=1, padx=10, pady=5)

ttk.Label(root, text="Pesticide Tank (%):").grid(column=0, row=2, padx=10, pady=5, sticky="e")
tank_entry = ttk.Entry(root)
tank_entry.grid(column=1, row=2, padx=10, pady=5)

ttk.Label(root, text="Battery (%):").grid(column=0, row=3, padx=10, pady=5, sticky="e")
batt_entry = ttk.Entry(root)
batt_entry.grid(column=1, row=3, padx=10, pady=5)

ttk.Label(root, text="Red:").grid(column=0, row=4, padx=10, pady=5, sticky="e")
color_red_entry = ttk.Entry(root)
color_red_entry.grid(column=1, row=4, padx=10, pady=5)

ttk.Label(root, text="Green:").grid(column=0, row=5, padx=10, pady=5, sticky="e")
color_green_entry = ttk.Entry(root)
color_green_entry.grid(column=1, row=5, padx=10, pady=5)

ttk.Label(root, text="Blue:").grid(column=0, row=6, padx=10, pady=5, sticky="e")
color_blue_entry = ttk.Entry(root)
color_blue_entry.grid(column=1, row=6, padx=10, pady=5)

send_button = ttk.Button(root, text="Send Data", command=publish_data)
send_button.grid(column=0, row=7, columnspan=2, pady=10)

status_label = ttk.Label(root, text="")
status_label.grid(column=0, row=8, columnspan=2, pady=5)

# Mulai koneksi MQTT dan GUI
connect_mqtt()
root.mainloop()

# Menutup koneksi MQTT saat aplikasi ditutup
mqtt_client.loop_stop()
mqtt_client.disconnect()
