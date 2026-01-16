import os
import webbrowser
import datetime
import subprocess

class ActionExecutor:
    def __init__(self, speaker):
        self.speaker = speaker
        # Map spoken names to commands or executables
        self.app_map = {
            "chrome": "chrome",
            "google chrome": "chrome",
            "vscode": "code",
            "visual studio code": "code",
            "notepad": "notepad",
            "calculator": "calc",
            "downloads": "downloads", # Special handling
            "settings": "start ms-settings:",
            "command prompt": "cmd",
            "terminal": "wt"
        }

    def search_web(self, query):
        self.speaker.speak(f"Searching for {query}")
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)

    def open_application(self, app_name):
        app_name = app_name.lower().strip()
        print(f"[DEBUG] Attempting to open: {app_name}")

        # Map for direct "start" commands
        cmd_map = {
            "chrome": "start chrome",
            "google chrome": "start chrome",
            "browser": "start chrome",
            "vscode": "code", # Assuming code is in path
            "visual studio code": "code",
            "notepad": "start notepad",
            "calculator": "calc",
            "calc": "calc",
            "settings": "start ms-settings:",
            "command prompt": "start cmd",
            "terminal": "wt",
            "word": "start winword",
            "excel": "start excel",
            "explorer": "explorer"
        }

        command = None
        
        # 1. Check strict map
        if app_name in cmd_map:
            command = cmd_map[app_name]
        # 2. Heuristic for common things
        elif "downloads" in app_name:
             path = os.path.join(os.path.expanduser("~"), "Downloads")
             self.speaker.speak("Opening Downloads")
             os.startfile(path)
             return
        
        if command:
            self.speaker.speak(f"Opening {app_name}")
            try:
                # shell=True is essential for "start chrome" to work
                subprocess.Popen(command, shell=True) 
            except Exception as e:
                self.speaker.speak(f"Error opening {app_name}")
                print(f"[ERROR] {e}")
        else:
            # 3. Last ditch effort: try to start it as a generic file/command
            # This allows "open spotify" IF spotify.exe is in path or registered
            try:
                self.speaker.speak(f"Trying to launch {app_name}")
                subprocess.Popen(f"start {app_name}", shell=True)
            except:
                self.speaker.speak(f"I don't know how to open {app_name}")

    def tell_time(self):
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p") # 02:30 PM
        self.speaker.speak(f"It is {time_str}")

    def exit_assistant(self):
        self.speaker.speak("Going to sleep. Goodbye!")
        exit(0)
