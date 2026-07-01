import threading

# Define a function that will be executed in the first thread
def thread_function_1():
    for i in range(5):
        print(f"Thread 1: Iteration {i}")

# Define a function that will be executed in the second thread
def thread_function_2():
    for i in range(5):
        print(f"Thread 2: Iteration {i}")

# Create two thread objects
thread1 = threading.Thread(target=thread_function_1)
thread2 = threading.Thread(target=thread_function_2)

# Start the threads
thread1.start()
thread2.start()

# Wait for both threads to complete
thread1.join()
thread2.join()

print("Both threads have finished.")
