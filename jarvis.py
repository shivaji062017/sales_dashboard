import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import os
import subprocess
import requests

# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 180)
engine.setProperty('volume', 0.9)

# Get system voice (male/female)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)  # 0 for male, 1 for female

# ==================== TEXT-TO-SPEECH ====================


def speak(text):
    """JARVIS speaks"""
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

# ==================== SPEECH-TO-TEXT ====================


def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("🎤 Listening...")

        # Improve accuracy
        recognizer.adjust_for_ambient_noise(source, duration=1)
        recognizer.energy_threshold = 3000
        recognizer.pause_threshold = 0.7

        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)
            command = recognizer.recognize_google(audio)
            print(f"User: {command}")
            return command.lower()

        except sr.WaitTimeoutError:
            print("⚠️ Timeout: No speech detected")
            return None

        except sr.UnknownValueError:
            speak("Sorry sir, I didn't catch that.")
            return None

        except sr.RequestError:
            speak("Network error.")
            return None
# ==================== GREETING ====================


def greet():
    """JARVIS greets based on time"""
    hour = datetime.datetime.now().hour

    if 0 <= hour < 12:
        greeting = "Good morning, sir. I am JARVIS. How can I assist you?"
    elif 12 <= hour < 18:
        greeting = "Good afternoon, sir. I am JARVIS. How can I assist you?"
    else:
        greeting = "Good evening, sir. I am JARVIS. How can I assist you?"

    speak(greeting)

# ==================== COMMAND PROCESSING ====================


def get_time():
    """Get current time"""
    return datetime.datetime.now().strftime('%I:%M %p')


def get_date():
    """Get current date"""
    return datetime.datetime.now().strftime('%A, %B %d, %Y')


def open_application(app_name):
    """Open applications"""
    if 'chrome' in app_name:
        os.startfile(
            'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe')
    elif 'notepad' in app_name:
        os.startfile('notepad')
    elif 'calculator' in app_name:
        os.startfile('calc')
    elif 'notepad' in app_name:
        subprocess.Popen('notepad')
    else:
        speak(f"I don't have {app_name} in my database yet, sir.")


def web_search(query):
    """Search on Google"""
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)
    speak(f"Searching Google for {query}")


def youtube_search(query):
    """Search on YouTube"""
    url = f"https://www.youtube.com/results?search_query={query}"
    webbrowser.open(url)
    speak(f"Opening YouTube search for {query}")


def process_command(command):
    """Process user commands"""

    # Greetings
    if any(word in command for word in ['hello', 'hi', 'hey']):
        speak("Hello, sir. How may I help you?")

    # Identity
    elif any(word in command for word in ['who are you', 'your name', 'what is your name']):
        speak("I am JARVIS, your personal AI assistant. I am here to help you with various tasks.")

    # Time
    elif 'time' in command:
        time = get_time()
        speak(f"Sir, the current time is {time}")

    # Date
    elif 'date' in command:
        date = get_date()
        speak(f"Sir, today's date is {date}")

    # Weather (basic)
    elif 'weather' in command:
        speak("I'm checking the weather for you, sir.")
        speak("Currently, I don't have a weather API integrated. Please check weather.com or weather.gov")

    # Google Search
    elif 'search' in command or 'google' in command:
        speak("What would you like me to search for, sir?")
        query = listen()
        if query:
            web_search(query)

    # YouTube Search
    elif 'youtube' in command or 'video' in command:
        speak("What would you like to search on YouTube, sir?")
        query = listen()
        if query:
            youtube_search(query)

    # Open Applications
    elif 'open' in command:
        if 'chrome' in command:
            speak("Opening Chrome, sir.")
            open_application('chrome')
        elif 'notepad' in command:
            speak("Opening Notepad, sir.")
            open_application('notepad')
        elif 'calculator' in command:
            speak("Opening Calculator, sir.")
            open_application('calculator')

    # Tell a joke
    elif 'joke' in command:
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "What do you call a fake noodle? An impasta!",
            "Why did the scarecrow win an award? He was outstanding in his field!",
            "What did one ocean say to the other ocean? Nothing, they just waved!"
        ]
        import random
        speak(random.choice(jokes))

    # Shutdown
    elif 'shutdown' in command or 'shut down' in command:
        speak("Shutting down the system, sir. Goodbye!")
        os.system('shutdown /s /t 1')

    # Exit
    elif any(word in command for word in ['goodbye', 'bye', 'exit', 'quit']):
        speak("Goodbye, sir. It was a pleasure assisting you. Have a great day!")
        return False

    else:
        speak("I'm sorry sir, I didn't understand that command. Could you please repeat?")

    return True

# ==================== MAIN FUNCTION ====================


def main():
    """Main JARVIS loop"""
    print("=" * 60)
    print("🤖 JARVIS - Personal AI Voice Assistant")
    print("=" * 60)

    greet()

    while True:
        command = listen()
        if command:
            should_continue = process_command(command)
            if not should_continue:
                break


if __name__ == "__main__":
    main()
