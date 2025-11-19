import paho.mqtt.client as mqtt
import serial
import threading
import time
from gpiozero import pin

# Konfigurasi
FULL_HEIGHT_CM = 50.0  
vmax = 4.2  
vmin = 3.0  

# Setup Serial
SERIAL_PORT = '/dev/ttyUSB1'  
BAUD_RATE = 9600
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
time.sleep(2)  

# Setup GPIO untuk relay
pump = pin(17)  

# Fungsi MQTT
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("motor/rpm")
    client.subscribe("motor/distance")
    client.subscribe("relay/control")  

def on_message(client, userdata, msg):
    if msg.topic == "pump/control":
        command = msg.payload.decode().strip().lower()
        if command == "on":
            relay.on()
            print("Pump ON")
        elif command == "off":
            relay.off()
            print("Pump OFF")

# Setup MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("192.168.43.200", 1883, 60)  

client.loop_start()

last_data = {
    "rpm1": None,
    "distance1": None,
    "rpm2": None,
    "distance2": None,
    "ultrasonic_distance": None,
    "vIn": None,
    "red": None,
    "green": None,
    "blue": None,
    "persen_full": None,
    "persen_battery": None
}

def control_motor_by_color(red, green, blue):
    if green > 0.42 and green > red and green > blue:
        ser.write(b'maju\n')
        print("Hijau")
    elif red > 0.7 and red > green and red > blue:
        ser.write(b'kiri\n')
        print("Merah")
    elif blue > 0.32 and blue > red and blue > green:
        ser.write(b'kanan\n')
        print("Biru")
    else:
        ser.write(b'stop\n')
        print("Stop")

def read_serial():
    while True:
        if ser.in_waiting > 0:
            data = ser.readline().decode().strip()
            if data:
                try:
                    data_parts = data.split(',')
                    if len(data_parts) != 9:
                        raise ValueError(f"Expected 9 values, but got {len(data_parts)}")

                    rpm1_str, distance1_str, rpm2_str, distance2_str, ultrasonic_distance_str, vIn_str, red_str, green_str, blue_str = data_parts
                    rpm1_value = float(rpm1_str)
                    distance1_value = float(distance1_str)
                    rpm2_value = float(rpm2_str)
                    distance2_value = float(distance2_str)
                    ultrasonic_distance = float(ultrasonic_distance_str)
                    vIn = float(vIn_str)
                    red = float(red_str)
                    green = float(green_str)
                    blue = float(blue_str)

                    persen_full = ((FULL_HEIGHT_CM - ultrasonic_distance) / FULL_HEIGHT_CM) * 100
                    persen_full = max(0, min(100, persen_full))

                    persen_battery = ((vIn - vmin) / (vmax - vmin)) * 100
                    persen_battery = max(0, min(100, persen_battery))

                    if (
                        rpm1_value != last_data["rpm1"] or
                        distance1_value != last_data["distance1"] or
                        rpm2_value != last_data["rpm2"] or
                        distance2_value != last_data["distance2"] or
                        ultrasonic_distance != last_data["ultrasonic_distance"] or
                        vIn != last_data["vIn"] or
                        red != last_data["red"] or
                        green != last_data["green"] or
                        blue != last_data["blue"] or
                        persen_full != last_data["persen_full"] or
                        persen_battery != last_data["persen_battery"]
                    ):
                        print(f"Motor 1 RPM: {rpm1_value:.2f}")
                        print(f"Motor 1 Jarak: {distance1_value:.2f} cm")
                        print(f"Motor 2 RPM: {rpm2_value:.2f}")
                        print(f"Motor 2 Jarak: {distance2_value:.2f} cm")
                        print(f"Ultrasonic Distance: {ultrasonic_distance:.2f} cm")
                        print(f"Tegangan Baterai: {vIn:.2f} V")
                        print(f"Persentase Baterai: {persen_battery:.2f} %")
                        print(f"Red: {red:.2f}, Green: {green:.2f}, Blue: {blue:.2f}")
                        print(f"Tanki Pestisida: {persen_full:.2f} %")
                        
                        client.publish("motor/rpm1", f"{rpm1_value:.2f}")
                        client.publish("motor/distance1", f"{distance1_value:.2f}")
                        client.publish("motor/rpm2", f"{rpm2_value:.2f}")
                        client.publish("motor/distance2", f"{distance2_value:.2f}")
                        client.publish("home/tank", f"{persen_full:.2f}")
                        client.publish("home/batt", f"{persen_battery:.2f}")
                        client.publish("sensor/color", f"{red:.2f},{green:.2f},{blue:.2f}")

                        control_motor_by_color(red, green, blue)

                        last_data["rpm1"] = rpm1_value
                        last_data["distance1"] = distance1_value
                        last_data["rpm2"] = rpm2_value
                        last_data["distance2"] = distance2_value
                        last_data["ultrasonic_distance"] = ultrasonic_distance
                        last_data["vIn"] = vIn
                        last_data["red"] = red
                        last_data["green"] = green
                        last_data["blue"] = blue
                        last_data["persen_full"] = persen_full
                        last_data["persen_battery"] = persen_battery

                except ValueError as e:
                    print(f"Received invalid data: {data} - Error: {e}")

        time.sleep(0.1)

# Inisialisasi thread untuk membaca data serial
serial_thread = threading.Thread(target=read_serial)
serial_thread.daemon = True
serial_thread.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    ser.close()
    client.loop_stop()
    client.disconnect()
    print("Program berhenti.")
