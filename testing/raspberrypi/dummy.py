import paho.mqtt.client as mqtt
import logging
import serial
import threading
import time

# Set up logging
logging.basicConfig(level=logging.INFO)

# Configuration constants
FULL_HEIGHT_CM = 50.0
vmax = 4.2
vmin = 3.0

# Serial setup
SERIAL_PORT = 'COM10'  # Make sure this is the correct COM port for your Arduino
BAUD_RATE = 9600
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)  # Wait for serial connection to establish
except serial.SerialException as e:
    logging.error(f"Failed to connect to serial port {SERIAL_PORT}: {e}")
    exit(1)

# MQTT setup and functions
def on_connect(client, userdata, flags, rc):
    """Callback function for when the client connects to the MQTT broker."""
    if rc == 0:
        logging.info("Connected to MQTT broker successfully")
        client.subscribe("pump/control")
    else:
        logging.error(f"Failed to connect to MQTT broker with code {rc}")

def on_message(client, userdata, msg):
    """Callback function for when a message is received from the MQTT broker."""
    try:
        message = msg.payload.decode().strip().lower()
        logging.info(f"Received message on {msg.topic}: {message}")

        if msg.topic == "pump/control":
            if message == "on":
                # Implement hardware control logic if needed
                logging.info("Pump ON command received")
            elif message == "off":
                # Implement hardware control logic if needed
                logging.info("Pump OFF command received")
    except Exception as e:
        logging.error(f"Error processing message: {e}")

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

try:
    mqtt_client.connect("192.168.43.20", 1883, 60)  # Update with your MQTT broker IP
    mqtt_client.loop_start()
except Exception as e:
    logging.error(f"Failed to connect to MQTT broker: {e}")
    exit(1)

# Shared data dictionary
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
    """Control motor movement based on color sensor data."""
    try:
        if green > 107.1 and green > red and green > blue:
            ser.write(b'maju\n')
            logging.info("Color detected: Green - Moving forward")
        elif red > 178.5 and red > green and red > blue:
            ser.write(b'kiri\n')
            logging.info("Color detected: Red - Turning left")
        elif blue > 81.6 and blue > red and blue > green:
            ser.write(b'kanan\n')
            logging.info("Color detected: Blue - Turning right")
        else:
            ser.write(b'stop\n')
            logging.info("No specific color detected - Stopping")
    except Exception as e:
        logging.error(f"Error controlling motor: {e}")

def read_serial():
    while True:
        try:
            if ser.in_waiting > 0:
                data = ser.readline().decode().strip()
                logging.info(f"Raw data received: {data}")
                
                if data:
                    data_parts = data.split(',')
                    logging.info(f"Data parts: {data_parts}")
                    
                    if len(data_parts) == 7:
                        rpm_str, distance_str, ultrasonic_distance_str, vIn_str, red_str, green_str, blue_str = data_parts
                        rpm_value = float(rpm_str)
                        distance_value = float(distance_str)
                        ultrasonic_distance = float(ultrasonic_distance_str)
                        vIn = float(vIn_str)
                        red = float(red_str)
                        green = float(green_str)
                        blue = float(blue_str)
                        
                        logging.info(f"Parsed values - RPM: {rpm_value}, Distance: {distance_value}, Ultrasonic Distance: {ultrasonic_distance}, VIn: {vIn}, Red: {red}, Green: {green}, Blue: {blue}")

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
                            logging.info(f"Motor 1 Distance: {distance_value:.2f} cm")
                            logging.info(f"Ultrasonic Distance: {ultrasonic_distance:.2f} cm")
                            logging.info(f"Battery Voltage: {vIn:.2f} V")
                            logging.info(f"Battery Percentage: {persen_battery:.2f} %")
                            logging.info(f"Red: {red:.2f}, Green: {green:.2f}, Blue: {blue:.2f}")
                            logging.info(f"Pesticide Tank: {persen_full:.2f} %")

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

                    else:
                        logging.warning(f"Incorrect number of values received: {len(data_parts)}")
        except Exception as e:
            logging.error(f"Error in serial reading: {e}")

        time.sleep(0.1)



# Start serial reading thread
serial_thread = threading.Thread(target=read_serial)
serial_thread.daemon = True
serial_thread.start()

if __name__ == '__main__':
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        ser.close()
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        logging.info("Program terminated.")
