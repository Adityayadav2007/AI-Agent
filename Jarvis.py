import tkinter as tk
import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import pywhatkit
import os
import subprocess
import threading
import time

# --- Initialize Core Components ---
try:
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id) # voices[0] is typically a male voice (David)
    engine.setProperty('rate', 180) # Speed of speech
except ImportError:
    print("pyttsx3 library not found. Please install it using: pip install pyttsx3")
    exit()
except RuntimeError as e:
    print(f"Failed to initialize pyttsx3 engine: {e}")
    print("Ensure you have a SAPI5 compatible TTS engine installed on your system.")
    exit()

# --- GUI Setup ---
class JarvisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S.")
        self.root.geometry("800x600")
        self.root.configure(bg='black')

        self.label_title = tk.Label(root, text="J.A.R.V.I.S", font=("Courier", 40, "bold"), fg="cyan", bg="black")
        self.label_title.pack(pady=20)

        self.status_frame = tk.Frame(root, bg="black")
        self.status_frame.pack(pady=10, fill=tk.X, padx=20)
        
        self.label_status_title = tk.Label(self.status_frame, text="STATUS:", font=("Courier", 16, "bold"), fg="lime green", bg="black")
        self.label_status_title.pack(side=tk.LEFT)
        self.label_status = tk.Label(self.status_frame, text="Initializing...", font=("Courier", 16), fg="white", bg="black", wraplength=600, justify=tk.LEFT)
        self.label_status.pack(side=tk.LEFT, padx=10)
        
        self.command_frame = tk.Frame(root, bg="black")
        self.command_frame.pack(pady=10, fill=tk.X, padx=20)

        self.label_command_title = tk.Label(self.command_frame, text="COMMAND:", font=("Courier", 16, "bold"), fg="lime green", bg="black")
        self.label_command_title.pack(side=tk.LEFT)
        self.label_command = tk.Label(self.command_frame, text="...", font=("Courier", 16), fg="white", bg="black", wraplength=600, justify=tk.LEFT)
        self.label_command.pack(side=tk.LEFT, padx=10)

        # A text widget for activity log
        self.activity_log = tk.Text(root, height=15, width=90, font=("Courier", 12), fg="cyan", bg="#1C1C1C", relief="solid", bd=1, highlightbackground="cyan")
        self.activity_log.pack(pady=20, padx=20)

        self.add_log_entry("JARVIS Engine Initialized.")
        
    def update_status(self, text):
        self.label_status.config(text=text)
        self.add_log_entry(f"[STATUS] {text}")
        self.root.update_idletasks()

    def update_command(self, text):
        self.label_command.config(text=text)
        self.add_log_entry(f"[COMMAND] {text}")
        self.root.update_idletasks()

    def add_log_entry(self, text):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.activity_log.insert(tk.END, f"[{timestamp}] {text}\n")
        self.activity_log.see(tk.END) # Auto-scroll to the bottom
        self.root.update_idletasks()

# --- JARVIS Core Functions ---
def speak(audio_string):
    """Function to speak the given text"""
    gui.update_status(f"Speaking: {audio_string[:30]}...")
    engine.say(audio_string)
    engine.runAndWait()

def wish_me():
    """Greets the user based on the time of day"""
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good Morning Sir! I am Jarvis. How may I assist you today")
    elif 12 <= hour < 18:
        speak("Good Afternoon Sir! I am Jarvis. How may I assist you today")
    else:
        speak("Good Evening Sir! I am Jarvis. How may I assist you today")
    speak("I am Jarvis. How may I assist you today?")

def take_command():
    """Listens for a command from the user and returns it as a string"""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        gui.update_status("Listening for command...")
        gui.update_command("...")
        r.pause_threshold = 1
        r.energy_threshold = 300 # Adjust if your mic is too sensitive or not sensitive enough
        audio = r.listen(source)

    try:
        gui.update_status("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        gui.update_command(f"User said: {query}")
    except Exception as e:
        print(e)
        gui.update_status("Could not understand. Please say that again.")
        gui.update_command("Recognition failed.")
        return "None"
    return query.lower()

def execute_command(query):
    """Executes the command given by the user"""
    if 'wikipedia' in query:
        speak('Searching Wikipedia...')
        query = query.replace("wikipedia", "")
        try:
            results = wikipedia.summary(query, sentences=2)
            speak("According to Wikipedia")
            print(results)
            speak(results)
        except wikipedia.exceptions.PageError:
            speak(f"Sorry sir, I could not find any results for {query} on Wikipedia.")
        except wikipedia.exceptions.DisambiguationError as e:
            speak(f"There are multiple results for {query}. Please be more specific. For example: {e.options[0]}")

    elif 'open youtube' in query:
        speak("Opening YouTube for you, sir.")
        pywhatkit.playonyt("trending") # Opens YouTube on the trending page

    elif 'open google' in query:
        speak("Opening Google, sir.")
        pywhatkit.search("how to be a billionaire") # You can change the default search

    elif 'open github' in query:
        speak("Opening GitHub, sir.")
        pywhatkit.search("github")

    elif 'the time' in query:
        str_time = datetime.datetime.now().strftime("%I:%M %p") # e.g., "08:30 PM"
        speak(f"Sir, the time is {str_time}")

    elif 'the date' in query:
        str_date = datetime.datetime.now().strftime("%B %d, %Y") # e.g., "December 25, 2023"
        speak(f"Sir, today's date is {str_date}")

    elif 'open notepad' in query:
        speak("Opening Notepad.")
        os.startfile("notepad.exe")

    elif 'open WhatsApp' in query:
        speak("Opening WhatsApp for you, sir.")
        pywhatkit.search("WhatApp")

    elif 'open calculator' in query:
        speak("Opening Calculator.")
        # On Windows
        if os.name == 'nt':
            subprocess.Popen('calc.exe')
        # On macOS
        elif os.name == 'posix':
            subprocess.Popen('/System/Applications/Calculator.app/Contents/MacOS/Calculator')

    elif 'open command prompt' in query or 'open terminal' in query:
        speak("Opening Command Prompt.")
        os.system("start cmd")

    elif 'goodbye' in query or 'exit' in query or 'stop' in query:
        speak("Goodbye, sir. It was a pleasure to assist you. Shutting down.")
        gui.root.quit() # This will close the GUI and end the script
        return True # Signal to exit the loop
        
    return False

def main_task_loop():
    """The main loop for Jarvis's listening and responding logic."""
    time.sleep(1) # Give GUI time to initialize fully
    wish_me()
    
    # Main loop
    while True:
        # Passive listening for the wake word "Jarvis"
        gui.update_status("In standby. Say 'Jarvis' to activate.")
        gui.update_command("...")
        
        r = sr.Recognizer()
        with sr.Microphone() as source:
            r.pause_threshold = 1
            r.energy_threshold = 300
            try:
                audio = r.listen(source, timeout=10, phrase_time_limit=2) # Listen for a short phrase
                wake_word_query = r.recognize_google(audio, language='en-in').lower()
                print(f"Wake word check: {wake_word_query}") # For debugging
                
                if 'jarvis' in wake_word_query:
                    speak("Yes, Sir?")
                    query = take_command()
                    if query != "None":
                        should_exit = execute_command(query)
                        if should_exit:
                            break # Exit the while loop
                
            except sr.WaitTimeoutError:
                # This is normal, just means no one spoke
                pass
            except sr.UnknownValueError:
                # This is also normal, means noise was detected but not recognized as speech
                gui.update_status("Noise detected. Still in standby.")
                pass
            except Exception as e:
                print(f"An error occurred during wake word listening: {e}")
                time.sleep(1)


if __name__ == "__main__":
    # Setup GUI
    root = tk.Tk()
    gui = JarvisGUI(root)

    # Run the main Jarvis logic in a separate thread to keep the GUI responsive
    task_thread = threading.Thread(target=main_task_loop)
    task_thread.daemon = True # This makes the thread exit when the main program exits
    task_thread.start()

    # Start the Tkinter event loop
    root.mainloop()
