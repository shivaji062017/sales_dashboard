import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageDraw
import threading
import math
import speech_recognition as sr
import pyttsx3
from openai import OpenAI
from dotenv import load_dotenv
import os

# ================= CONFIG =================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

engine = pyttsx3.init()
engine.setProperty('rate', 170)

# ================= AI FUNCTION =================


def ask_ai(prompt):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system",
                "content": "You are JARVIS, a futuristic holographic AI assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

# ================= VOICE =================


def speak(text):
    engine.say(text)
    engine.runAndWait()


def listen_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        status_label.configure(text="Listening...")
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)
        user_input.insert(0, text)
        status_label.configure(text="Ready")
    except:
        status_label.configure(text="Error")

# ================= SEND =================


def send_message():
    msg = user_input.get()
    if not msg:
        return

    chat_box.insert("end", f"You: {msg}\n\n")
    user_input.delete(0, "end")

    status_label.configure(text="Thinking...")
    app.update()

    response = ask_ai(msg)

    chat_box.insert("end", f"JARVIS: {response}\n\n")
    chat_box.see("end")
    status_label.configure(text="Ready")

    threading.Thread(target=speak, args=(response,)).start()


# ================= NEON ORB ANIMATION =================
angle = 0


def animate():
    global angle
    canvas.delete("all")

    radius = 80 + 10 * math.sin(angle)
    glow = 100 + 20 * math.sin(angle)

    # Glow effect
    canvas.create_oval(150-glow, 150-glow, 150+glow, 150+glow,
                       outline="#00ffff", width=2)

    # Core orb
    canvas.create_oval(150-radius, 150-radius, 150+radius, 150+radius,
                       fill="#00ffff", outline="#00ffff")

    angle += 0.1
    app.after(50, animate)


# ================= GUI =================
app = ctk.CTk()
app.title("JARVIS HOLOGRAM - Shiva Edition")
app.geometry("800x700")
app.configure(fg_color="#0a0a0f")

title = ctk.CTkLabel(app, text="JARVIS AI HOLOGRAM SYSTEM",
                     font=("Orbitron", 24, "bold"),
                     text_color="#00ffff")
title.pack(pady=10)

canvas = tk.Canvas(app, width=300, height=300,
                   bg="#0a0a0f", highlightthickness=0)
canvas.pack()
animate()

chat_box = ctk.CTkTextbox(app, width=700, height=200,
                          fg_color="#111122",
                          text_color="#00ffff")
chat_box.pack(pady=15)

user_input = ctk.CTkEntry(app, width=500,
                          fg_color="#111122",
                          text_color="#00ffff")
user_input.pack(side="left", padx=15, pady=10)

send_button = ctk.CTkButton(app,
                            text="Send",
                            fg_color="#00ffff",
                            text_color="black",
                            command=send_message)
send_button.pack(side="left", padx=5)

voice_button = ctk.CTkButton(app,
                             text="🎤",
                             fg_color="#ff00ff",
                             command=listen_voice)
voice_button.pack(side="left", padx=5)

status_label = ctk.CTkLabel(app,
                            text="Ready",
                            text_color="#00ffff")
status_label.pack(pady=10)

app.mainloop()
