import serial
import time

# Inisialisasi komunikasi serial dengan Arduino
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
time.sleep(2)  # Tunggu inisialisasi serial

def send_command(command, speed=0):
    message = f"{command}{speed}\n"
    ser.write(message.encode())
    time.sleep(1)

try:
    while True:
        user_input = input("Enter command (F for forward, B for backward, S for stop) and speed (0-255): ").strip().upper()
        if user_input.startswith('F') or user_input.startswith('B'):
            command = user_input[0]
            speed = int(user_input[1:].strip())
            if 0 <= speed <= 255:
                send_command(command, speed)
            else:
                print("Invalid speed. Please enter a value between 0 and 255.")
        elif user_input == 'S':
            send_command('S')
        else:
            print("Invalid command. Please enter F, B, or S followed by speed.")
except KeyboardInterrupt:
    ser.close()
    print("Program berhenti.")
