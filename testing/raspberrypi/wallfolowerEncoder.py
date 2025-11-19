import serial
import time

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

wheel_circumference = 10.0  # cm, keliling roda
pulses_per_revolution = 20  # Jumlah pulsa per putaran

try:
    while True:
        if ser.in_waiting > 0:
            data = ser.readline().decode().strip()
            if data:
                try:
                    distance_str, pulse_count_str = data.split(',')
                    distance_value = float(distance_str)
                    pulse_count = int(pulse_count_str)
                    
                    # Hitung jarak yang ditempuh
                    distance_traveled_value = (pulse_count / pulses_per_revolution) * wheel_circumference
                    print(f"Jarak: {distance_value} cm, Jarak Tempuh: {distance_traveled_value} cm")
                    
                    # Kirim perintah ke Arduino berdasarkan jarak
                    if distance_value <= 7:  # Menggunakan 7 cm sebagai threshold
                        ser.write(b'S')  # Stop motor
                    else:
                        ser.write(b'F')  # Move motor forward
                
                except ValueError:
                    print(f"Invalid data: {data}")
                
        time.sleep(0.1)
except KeyboardInterrupt:
    ser.close()
    print("Program berhenti.")
