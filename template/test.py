import os
import time

print("PID:", os.getpid(), flush=True)

i = 0
while True:
    print("tick", i, flush=True)
    i += 1
    time.sleep(2)