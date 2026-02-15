"""
Robust Voice Personal Assistant (Notebook-friendly)

Behavior:
- Attempts to use speech_recognition for voice input and pyttsx3 for TTS.
- If those libraries or microphone are unavailable, falls back to text input/output.
- Uses simple keyword-based NLP to respond to queries and always replies.
- Colorful HTML output for Jupyter/Colab via IPython.display.

Optional installs (run in a terminal or notebook cell if you want voice features):
!pip install SpeechRecognition pyttsx3
# PyAudio is often required for microphone access:
# Windows: pip install pipwin; pipwin install pyaudio
# macOS/Linux: install portaudio system package then pip install pyaudio
"""

import random
import time
from IPython.display import display, HTML, clear_output

# Try imports for voice features; set flags if unavailable
_have_sr = False
_have_pyttsx3 = False

try:
    import speech_recognition as sr
    _have_sr = True
except Exception:
    _have_sr = False

try:
    import pyttsx3
    _have_pyttsx3 = True
except Exception:
    _have_pyttsx3 = False

# ---------- UI helper ----------
def colorful_message(message, color="black", size=16):
    """Display a colored HTML message in Jupyter/Colab or print if not available."""
    try:
        display(HTML(f"<p style='color:{color}; font-size:{size}px; margin:6px 0;'>{message}</p>"))
    except Exception:
        # Fallback to plain print if display fails
        print(message)

def clear_messages():
    try:
        clear_output(wait=True)
    except Exception:
        pass

# ---------- TTS wrapper ----------
_engine = None
if _have_pyttsx3:
    try:
        _engine = pyttsx3.init()
        _engine.setProperty("rate", 150)
        _engine.setProperty("volume", 1.0)
    except Exception:
        _engine = None
        _have_pyttsx3 = False

def speak(text):
    """Speak text if TTS available; always display the message."""
    colorful_message(f"Assistant: {text}", color="#2b7cff")
    if _engine:
        try:
            _engine.say(text)
            _engine.runAndWait()
        except Exception:
            # If TTS fails, just continue
            pass
    else:
        # Fallback: print to console
        print("Assistant:", text)

# ---------- Listening wrapper ----------
_recognizer = None
if _have_sr:
    try:
        _recognizer = sr.Recognizer()
    except Exception:
        _recognizer = None
        _have_sr = False

def listen(timeout=5, phrase_time_limit=7):
    """
    Try to listen from microphone and return recognized text (lowercased).
    If speech_recognition or microphone is unavailable, fall back to text input().
    Returns None if nothing recognized.
    """
    # If speech_recognition is not available, use text input fallback
    if not _have_sr or _recognizer is None:
        try:
            user_text = input("You (type): ")
            return user_text.lower().strip()
        except Exception:
            return None

    # Try microphone capture
    try:
        with sr.Microphone() as source:
            _recognizer.adjust_for_ambient_noise(source, duration=0.6)
            colorful_message("Listening... (speak now)", color="#ff8c00")
            try:
                audio = _recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            except sr.WaitTimeoutError:
                colorful_message("No speech detected (timeout).", color="red")
                return None
    except Exception:
        # Microphone not accessible; fallback to text input
        colorful_message("Microphone not available; switching to text input.", color="brown")
        try:
            user_text = input("You (type): ")
            return user_text.lower().strip()
        except Exception:
            return None

    # Try recognition
    try:
        text = _recognizer.recognize_google(audio)
        colorful_message(f"You said: {text}", color="#0b6623")
        return text.lower().strip()
    except sr.UnknownValueError:
        colorful_message("Sorry, I couldn't understand that.", color="red")
        return None
    except sr.RequestError:
        colorful_message("Speech recognition service unavailable.", color="red")
        return None
    except Exception:
        return None

# ---------- Simple NLP responder ----------
def generate_response(user_text):
    """Return a response string for the given user_text. 'quit' returned to signal exit."""
    if not user_text:
        return "I didn't catch that. Could you say it again?"

    # Normalize
    text = user_text.lower()

    # Quit commands
    if any(word in text for word in ["quit", "exit", "goodbye", "bye", "stop"]):
        return "quit"

    # Greetings
    if any(word in text for word in ["hello", "hi", "hey", "good morning", "good evening"]):
        return random.choice([
            "Hello! How can I help you today?",
            "Hi there! What would you like to do?",
            "Hey! I'm listening."
        ])

    # How are you
    if "how are you" in text or "how's it going" in text:
        return random.choice([
            "I'm doing great, thanks! How about you?",
            "Feeling helpful and ready to assist you."
        ])

    # Time
    if "time" in text and "what" in text or text.strip() == "time":
        return f"The current time is {time.strftime('%I:%M %p')}."

    # Date
    if "date" in text or "day" in text:
        return f"Today is {time.strftime('%A, %d %B %Y')}."

    # Simple math (basic extraction)
    if any(op in text for op in ["plus", "minus", "times", "multiplied", "divided", "divide", "+", "-", "*", "/"]):
        # Try to extract two numbers
        tokens = text.replace("?", "").replace(",", " ").split()
        nums = []
        for t in tokens:
            try:
                nums.append(float(t))
            except:
                # map small words to numbers
                word_to_num = {
                    "one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10
                }
                if t in word_to_num:
                    nums.append(float(word_to_num[t]))
        if len(nums) >= 2:
            a, b = nums[0], nums[1]
            if "plus" in text or "add" in text or "+" in text:
                return f"{a} + {b} = {a + b}"
            if "minus" in text or "subtract" in text or "-" in text:
                return f"{a} - {b} = {a - b}"
            if "times" in text or "multiplied" in text or "*" in text:
                return f"{a} * {b} = {a * b}"
            if "divided" in text or "divide" in text or "/" in text:
                if b == 0:
                    return "I can't divide by zero."
                return f"{a} / {b} = {a / b}"

    # Jokes
    if "joke" in text:
        jokes = [
            "Why did the programmer quit his job? Because he didn't get arrays.",
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "I would tell you a UDP joke, but you might not get it."
        ]
        return random.choice(jokes)

    # Weather fallback
    if "weather" in text:
        return "I can't fetch live weather here, but check your local weather app for the latest update."

    # Open app fallback
    if "open" in text and ("browser" in text or "chrome" in text or "firefox" in text):
        return "I can't open applications from here, but I can guide you how to do it."

    # Generic fallback so the assistant always replies
    fallback_templates = [
        "That's an interesting question. Can you give me more details?",
        "I don't have a precise answer for that, but I can help you look it up or try another approach.",
        "I may not know everything yet, but I'm learning. Tell me more so I can help."
    ]
    return random.choice(fallback_templates)

# ---------- Main assistant loop ----------
def voice_personal_assistant():
    clear_messages()
    colorful_message("🎧 Personal Assistant started. Speak or type your command.", color="#6a1b9a", size=18)
    speak("Hello! I am your personal assistant. Say something and I will respond. Say quit to stop.")

    while True:
        user_text = listen()
        if user_text is None:
            # If listening failed, allow typed retry or quit
            try:
                choice = input("No input detected. Type your message or 'quit' to exit: ").strip()
            except Exception:
                choice = None
            if not choice:
                continue
            user_text = choice.lower().strip()

        response = generate_response(user_text)

        if response == "quit":
            speak("Goodbye! If you need me again, just call me.")
            break

        speak(response)

# ---------- Run assistant safely ----------
if __name__ == "__main__":
    try:
        voice_personal_assistant()
    except KeyboardInterrupt:
        colorful_message("Assistant stopped by user (KeyboardInterrupt).", color="red")
    except Exception as e:
        colorful_message(f"An unexpected error occurred: {e}", color="red")
        # Provide a graceful fallback message
        try:
            speak("An error occurred. Switching to text-only mode.")
        except Exception:
            print("An error occurred. Please check your environment.")
