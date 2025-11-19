import cv2
import paho.mqtt.client as mqtt
from flask import Flask, Response
import logging
import serial
import threading
import time
from gpiozero import LED

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
camera_on = False
camera = None

# Configuration
FULL_HEIGHT_CM = 50.0
vmax = 4.2
vmin = 3.0

# Serial setup
SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 9600
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
time.sleep(2)

# GPIO setup
pump = LED(17)

# MQTT functions
def on_connect(client, userdata, flags, rc):
    logging.info("Connected with result code " + str(rc))
    client.subscribe("camera/control")
    client.subscribe("pump/control")

def on_message(client, userdata, msg):
    global camera_on, camera
    message = msg.payload.decode().strip().lower()
    logging.info(f"Received message: {msg.topic} - {message}")
    
    if msg.topic == "camera/control":
        if message == "start":
            if not camera_on:
                logging.info("Starting camera")
                camera_on = True
                camera = cv2.VideoCapture(0)
                client.publish("camera/status", "started")
        elif message == "stop":
            logging.info("Stopping camera")
            camera_on = False
            if camera:
                camera.release()
                camera = None
            client.publish("camera/status", "stopped")
    
    elif msg.topic == "pump/control":
        if message == "on":
            pump.on()
            logging.info("Pump ON")
        elif message == "off":
            pump.off()
            logging.info("Pump OFF")

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect("192.168.43.200", 1883, 60)  # IP broker Mosquitto
mqtt_client.loop_start()

last_data = {
    "rpm": None,
    "distance": None,
    "ultrasonic_distance": None,
    "vIn": None,
    "red": None,
    "green": None,
    "blue": None,
    "persen_full": None,
    "persen_battery": None
}

def control_motor_by_color(red, green, blue):
    if green > red and green > blue:
        ser.write(b'maju\n')
        logging.info("Hijau")
    elif red > green and red > blue:
        ser.write(b'kiri\n')
        logging.info("Merah")
    elif blue > red and blue > green:
        ser.write(b'kanan\n')
        logging.info("Biru")
    else:
        ser.write(b'stop\n')
        logging.info("Stop")

def read_serial():
    while True:
        if ser.in_waiting > 0:
            data = ser.readline().decode().strip()
            if data:
                try:
                    data_parts = data.split(',')
                    if len(data_parts) != 7:
                        raise ValueError(f"Expected 7 values, but got {len(data_parts)}")

                    rpm_str, distance_str, ultrasonic_distance_str, vIn_str, red_str, green_str, blue_str = data_parts
                    rpm_value = float(rpm_str)
                    distance_value = float(distance_str)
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
                        rpm_value != last_data["rpm"] or
                        distance_value != last_data["distance"] or
                        ultrasonic_distance != last_data["ultrasonic_distance"] or
                        vIn != last_data["vIn"] or
                        red != last_data["red"] or
                        green != last_data["green"] or
                        blue != last_data["blue"] or
                        persen_full != last_data["persen_full"] or
                        persen_battery != last_data["persen_battery"]
                    ):
                        logging.info(f"Motor 1 RPM: {rpm_value:.2f}")
                        logging.info(f"Motor 1 Jarak: {distance_value:.2f} cm")
                        logging.info(f"Ultrasonic Distance: {ultrasonic_distance:.2f} cm")
                        logging.info(f"Tegangan Baterai: {vIn:.2f} V")
                        logging.info(f"Persentase Baterai: {persen_battery:.2f} %")
                        logging.info(f"Red: {red:.2f}, Green: {green:.2f}, Blue: {blue:.2f}")
                        logging.info(f"Tanki Pestisida: {persen_full:.2f} %")
                        
                        mqtt_client.publish("motor/rpm", f"{rpm_value:.2f}")
                        mqtt_client.publish("motor/distance", f"{distance_value:.2f}")
                        mqtt_client.publish("home/tank", f"{persen_full:.2f}")
                        mqtt_client.publish("home/batt", f"{persen_battery:.2f}")
                        mqtt_client.publish("sensor/color", f"{red:.2f},{green:.2f},{blue:.2f}")

                        control_motor_by_color(red, green, blue)

                        last_data["rpm"] = rpm_value
                        last_data["distance"] = distance_value
                        last_data["ultrasonic_distance"] = ultrasonic_distance
                        last_data["vIn"] = vIn
                        last_data["red"] = red
                        last_data["green"] = green
                        last_data["blue"] = blue
                        last_data["persen_full"] = persen_full
                        last_data["persen_battery"] = persen_battery

                except ValueError as e:
                    logging.error(f"Received invalid data: {data} - Error: {e}")

        time.sleep(0.1)

# Start serial reading thread
serial_thread = threading.Thread(target=read_serial)
serial_thread.daemon = True
serial_thread.start()

@app.route('/video_feed')
def video_feed():
    if camera_on:
        logging.info("Providing video feed")
        return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
    else:
        logging.info("Camera is off")
        return "Camera is off"

def generate_frames():
    global camera
    while camera_on:
        success, frame = camera.read()
        if not success:
            logging.error("Failed to grab frame")
            break
        else:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    if camera:
        camera.release()
        logging.info("Camera released")

if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=5000)
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        ser.close()
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        logging.info("Program berhenti.")
