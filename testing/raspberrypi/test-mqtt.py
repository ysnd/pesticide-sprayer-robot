import paho.mqtt.client as mqtt
import logging

# Konfigurasi Logging
logging.basicConfig(
    filename='mqtt_received_data.log',  # Nama file log
    level=logging.INFO,           # Level logging
    format='%(asctime)s - %(message)s'  # Format log
)

# Callback ketika koneksi ke broker berhasil
def on_connect(client, userdata, flags, rc):
    logging.info("Connected with result code " + str(rc))
    # Berlangganan ke topik tertentu
    client.subscribe("your/topic")  # Ganti dengan topik yang sesuai

# Callback ketika pesan diterima
def on_message(client, userdata, msg):
    logging.info(f"Received message: {msg.topic} - {msg.payload.decode()}")

# Inisialisasi klien MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

# Hubungkan ke broker MQTT (gunakan alamat lokal)
broker_address = "localhost" 
broker_port = 1883  
client.connect(broker_address, broker_port, 60)


client.loop_start()

try:
    while True:
        pass  
except KeyboardInterrupt:
    # Hentikan loop dan disconnect saat skrip dihentikan
    client.loop_stop()
    client.disconnect()
    logging.info("Disconnected and stopped listening.")
