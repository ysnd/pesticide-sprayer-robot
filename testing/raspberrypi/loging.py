import subprocess
import time


process = subprocess.Popen(['mosquitto_sub', '-h', 'localhost', '-t', '#'], stdout=subprocess.PIPE, text=True)

with open("mqtt_messages.log", "a") as logfile:
    while True:
        output = process.stdout.readline().strip()
        if output:
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            logfile.write(f"{timestamp} {output}\n")
