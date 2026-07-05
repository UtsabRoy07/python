from win10toast import ToastNotifier
import time
import threading
import keyboard  # pip install keyboard

toaster = ToastNotifier()
running = True

def notifier():
    while running:
        toaster.show_toast(
            "💧 Drink Water Reminder", 
            "Stay hydrated! Take a short break and drink a glass of water.",
            duration=10
        )
        time.sleep(300)

# Run notifier in background
t = threading.Thread(target=notifier, daemon=True)
t.start()

print("🚀 Drink Water Reminder started. Press 'Esc' anytime to stop.")

# Wait until user presses Esc
keyboard.wait("esc")
running = False
print("⏹ Reminder stopped by user.")
