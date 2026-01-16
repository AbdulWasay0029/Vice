import pyttsx3

class Speaker:
    def __init__(self):
        self.engine = pyttsx3.init()
        # Set property for speed (optional)
        self.engine.setProperty('rate', 180)  # Speed of speech
        # Select a voice (try to find a non-default one if available, or stick to default)
        voices = self.engine.getProperty('voices')
        # On Windows, usually voice[1] is a female voice (Zira), voice[0] is male (David)
        if len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)

    def speak(self, text):
        """Speaks the provided text."""
        print(f"JARVIS: {text}") # Visual feedback
        self.engine.say(text)
        self.engine.runAndWait()
