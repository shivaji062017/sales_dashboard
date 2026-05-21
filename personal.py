import tkinter as tk
from tkinter import scrolledtext
import speech_recognition as sr

import datetime
import webbrowser
import os
import sqlite3
import requests
import wikipedia
import subprocess
from dotenv import load_dotenv
from openai import OpenAI

# ================= LOAD ENV =================
load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
WEATHER_KEY = os.getenv("WEATHER_API_KEY")

if not OPENAI_KEY:
    raise ValueError("OPENAI_API_KEY not found. Check your .env file.")

client = OpenAI(api_key=OPENAI_KEY)

# ================= VOICE ENGINE =================
# engine = pyttsx3.init(driverName='nsss')
# engine.setProperty('rate', 170)


def speak(text):
    subprocess.Popen(["say", text])


def listen():

    r = sr.Recognizer()

    with sr.Microphone() as source:

        print("Listening...")

        r.energy_threshold = 300
        r.pause_threshold = 1

        audio = r.listen(
            source,
            timeout=5,
            phrase_time_limit=8
        )

    try:

        command = r.recognize_google(audio)

        print("Recognized:", command)

        chat_box.insert(tk.END, "You: " + command + "\n\n")
        chat_box.see(tk.END)

        return command.lower()

    except Exception as e:

        print(e)

        speak("Sorry Shiva, I didn't understand.")

        return ""


# ================= DATABASE =================
conn = sqlite3.connect("memory.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT, value TEXT)")
conn.commit()


def save_memory(key, value):
    cursor.execute("INSERT INTO memory VALUES (?,?)", (key, value))
    conn.commit()


def get_memory(key):
    cursor.execute("SELECT value FROM memory WHERE key=?", (key,))
    result = cursor.fetchone()
    return result[0] if result else None


# ================= WEATHER =================
def get_weather(city):
    if not WEATHER_KEY:
        return "Weather API key not configured."
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_KEY}&units=metric"
    data = requests.get(url).json()
    if data.get("cod") == 200:
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"{city} temperature is {temp}°C with {desc}"
    return "City not found."


# ================= AI =================
def ask_ai(prompt):

    try:

        prompt = prompt[:100]

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are JARVIS, a smart futuristic AI assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Error: {str(e)}"


# ================= OPEN APPS (Mac) =================
def open_app(app_name):
    try:
        subprocess.run(["open", "-a", app_name])
        speak(f"Opening {app_name}")
    except:
        speak(f"Could not open {app_name}")


# ================= COMMAND PROCESSOR =================
def process_command():
    command = listen()

    if "time" in command:
        speak(datetime.datetime.now().strftime("Current time is %I:%M %p"))

    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube")

    elif "open google" in command:
        webbrowser.open("https://google.com")
        speak("Opening Google")

    elif "open github" in command:
        webbrowser.open("https://github.com")
        speak("Opening Github")

    elif "open instagram" in command:
        webbrowser.open("https://instagram.com")
        speak("Opening Instagram")

    elif "open music" in command:
        open_app("Music")

    elif "open photos" in command:
        open_app("Photos")

    elif "open videos" in command:
        open_app("TV")

    elif "open downloads" in command:
        subprocess.run(
            ["open", os.path.expanduser("~/Downloads")], shell=False)
        speak("Opening Downloads")

    elif "open mail" in command:
        open_app("Mail")

    elif "open calendar" in command:
        open_app("Calendar")

    elif "open contacts" in command:
        open_app("Contacts")

    elif "open whatsapp" in command:
        open_app("WhatsApp")

    elif "open chrome" in command:
        open_app("Google Chrome")

    elif "open safari" in command:
        open_app("Safari")

    elif "open notes" in command:
        subprocess.run(["open", "/System/Applications/Notes.app"])
        speak("Opening Notes")

    elif "weather in" in command:
        city = command.split("weather in")[-1].strip()
        speak(get_weather(city))

    elif "remember that" in command:
        note = command.replace("remember that", "")
        save_memory("note", note)
        speak("I will remember that.")

    elif "what did i tell you" in command:
        note = get_memory("note")
        if note:
            speak("You told me " + note)
        else:
            speak("You haven't told me anything.")

    elif "wikipedia" in command:
        topic = command.replace("wikipedia", "")
        try:
            speak(wikipedia.summary(topic, sentences=2))
        except Exception as e:
            print(e)
            speak("Couldn't find that on Wikipedia.")
    elif "search" in command:
        search = command.replace("search", "")
        search = search.replace("google for", "")
        search = search.strip()

        url = f"https://www.google.com/search?q={search}"

        webbrowser.open(url)

        speak(f"Searching Google for {search}")
    elif "exit" in command:
        speak("Goodbye Shiva.")
        root.quit()

    else:
        response = ask_ai(command)
        speak(response)


# ================= GUI =================
root = tk.Tk()
root.title("JARVIS ULTRA - Shiva Edition")
root.geometry("600x500")
root.configure(bg="#1e1e1e")

chat_box = scrolledtext.ScrolledText(
    root, wrap=tk.WORD, bg="#121212", fg="white", font=("Arial", 12))
chat_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

btn_frame = tk.Frame(root, bg="#1e1e1e")
btn_frame.pack(pady=10)

speak_btn = tk.Button(btn_frame, text="🎤 Speak", command=process_command,
                      bg="#00ffcc", fg="black", font=("Arial", 12))
speak_btn.grid(row=0, column=0, padx=10)

exit_btn = tk.Button(btn_frame, text="❌ Exit", command=root.quit,
                     bg="red", fg="white", font=("Arial", 12))
exit_btn.grid(row=0, column=1, padx=10)

speak("Hello Shiva. JARVIS is online.")

root.mainloop()
