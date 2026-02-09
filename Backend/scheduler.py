import time
import subprocess

while True:
    subprocess.run(["python", "train.py"])
    time.sleep(86400)
