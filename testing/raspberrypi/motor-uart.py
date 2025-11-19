import serial
import time

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

def send_command(command):
    ser.write(command.encode())
    time.sleep(1)

try:
    while True:
        user_input = input("Enter command (F for forward, B for backward, S for stop): ").strip().upper()
        if user_input in ['F', 'B', 'S']:
            send_command(user_input)
        else:
            print("Invalid command. Please enter F, B, or S.")
except KeyboardInterrupt:
    ser.close()
    print("Program berhenti.")
