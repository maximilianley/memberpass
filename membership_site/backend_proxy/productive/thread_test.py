import threading
import time
def myfunc():
    i = 0
    while i < 10:
        print("thread going to sleep")
        time.sleep(5)
        i+=1

t = threading.Thread(target = myfunc)
t.start()
