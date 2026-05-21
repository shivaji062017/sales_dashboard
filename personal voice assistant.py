import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import os

# Initialize speech recognition and text-to-speech
listener = sr.Recognizer()
engine = pyttsx3.init()

# Configure voice properties
engine.setProperty('rate', 150)  # Speech speed
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # Female voice (0=male, 1=female)

# ==================== TEXT-TO-SPEECH ====================


def talk(text):
    """Convert text to speech"""
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()

# ==================== SPEECH-TO-TEXT ====================


def listen():
    """Listen to user command from microphone"""
    try:
        with sr.Microphone() as source:
            print("🎤 Listening...")
            listener.adjust_for_ambient_noise(source)
            voice = listener.listen(source, timeout=5)
            command = listener.recognize_google(voice)
            command = command.lower()
            print(f"You said: {command}")
            return command
    except sr.UnknownValueError:
        talk("Sorry, I didn't catch that. Please repeat.")
        return ""
    except sr.RequestError:
        talk("Sorry, there's an issue with the internet connection.")
        return ""
    except sr.Timeout:
        talk("No input detected. Listening again...")
        return ""

# ==================== COMMAND PROCESSING ====================


def get_time():
    """Return current time"""
    return datetime.datetime.now().strftime('%I:%M %p')


def get_date():
    """Return current date"""
    return datetime.datetime.now().strftime('%A, %B %d, %Y')


def process_command(command):
    """Process user commands"""

    if 'hello' in command or 'hi' in command:
        talk("Hello! How can I help you today?")

    elif 'your name' in command:
        talk("I'm your Python voice assistant. Nice to meet you!")

    elif 'time' in command:
        time = get_time()
        talk(f"The current time is {time}")

    elif 'date' in command:
        date = get_date()
        talk(f"Today's date is {date}")

    elif 'google' in command or 'search' in command:
        talk("What would you like to search for?")
        search_term = listen()
        if search_term:
            url = f"https://www.google.com/search?q={search_term}"
            webbrowser.open(url)
            talk(f"Searching Google for {search_term}")

    elif 'youtube' in command:
        talk("What would you like to watch on YouTube?")
        video = listen()
        if video:
            url = f"https://www.youtube.com/results?search_query={video}"
            webbrowser.open(url)
            talk(f"Opening YouTube search for {video}")

    elif 'weather' in command:
        talk("I don't have weather API integrated yet, but you can check weather.com")

    elif 'who are you' in command or 'what is your name' in command:
        talk("I am your personal voice assistant built with Python.")

    elif 'thank you' in command or 'thanks' in command:
        talk("You're welcome! Anything else?")

    elif 'goodbye' in command or 'bye' in command or 'exit' in command:
        talk("Goodbye! Have a great day!")
        return False

    elif 'open notepad' in command or 'notepad' in command:
        os.system('notepad')
        talk("Opening Notepad")

    elif 'joke' in command:
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "What do you call a fake noodle? An impasta!",
            "Why did the scarecrow win an award? Because he was outstanding in his field!"
        ]
        import random
        talk(random.choice(jokes))

    else:
        talk("Sorry, I didn't understand that. Please try again.")

    return True

# ==================== MAIN FUNCTION ====================


def main():
    """Main voice assistant loop"""
    talk("Voice assistant activated. How can I help you?")

    while True:
        command = listen()
        if command:
            should_continue = process_command(command)
            if not should_continue:
                break


if __name__ == "__main__":
    print("=" * 50)
    print("🤖 PERSONAL VOICE ASSISTANT")
    print("=" * 50)
    print("Commands: hello, time, date, search, youtube, joke, goodbye")
    print("=" * 50)
    main()
