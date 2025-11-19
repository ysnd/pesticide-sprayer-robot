import serial
import time

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

try:
    while True:
        if ser.in_waiting > 0:
            distance = ser.readline().decode().strip()
            if distance:
                distance_value = float(distance)
                print(f"Jarak: {distance_value} cm")
                
                # Kirim perintah ke Arduino berdasarkan jarak
                if distance_value <= 16:
                    ser.write(b'S')  # Stop motor
                else:
                    ser.write(b'F')  # Move motor forward
                
        time.sleep(0.1)
except KeyboardInterrupt:
    ser.close()
    print("Program berhenti.")
