import serial
import time

# Inisialisasi koneksi serial
ser = serial.Serial('/dev/ttyUSB0', 115200) 

def read_data():
    while True:
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8').rstrip()
                data = line.split(',')
                if len(data) == 2:
                    motor_rpm = float(data[0])
                    distance = float(data[1])
                    print(f"Motor RPM: {motor_rpm}, Distance: {distance} m")
            except Exception as e:
                print(f"Error: {e}")

if __name__ == "__main__":
    time.sleep(2)  # Tunggu beberapa detik agar serial siap
    read_data()
