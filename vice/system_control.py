import pyautogui
import psutil
import screen_brightness_control as sbc
import time
import os

class SystemController:
    def __init__(self, speaker):
        self.speaker = speaker

    def set_volume(self, action):
        """
        action: 'up', 'down', 'mute', 'unmute', 'set <value>'
        """
        if action == "mute":
            pyautogui.press("volumemute")
            self.speaker.speak("Muted volume")
        elif action == "unmute":
            pyautogui.press("volumemute") # Toggle
            self.speaker.speak("Unmuted volume")
        elif action == "up":
            # Press multiple times for noticeable effect
            for _ in range(5):
                pyautogui.press("volumeup")
            self.speaker.speak("Volume up")
        elif action == "down":
            for _ in range(5):
                pyautogui.press("volumedown")
            self.speaker.speak("Volume down")

    def set_brightness(self, level):
        """
        level: int 0-100 or 'up'/'down'
        """
        try:
            current = sbc.get_brightness()
            if not current:
                self.speaker.speak("Cannot control brightness on this display.")
                return
            
            val = current[0]
            if level == "up":
                new_val = min(val + 10, 100)
            elif level == "down":
                new_val = max(val - 10, 0)
            else:
                new_val = int(level)
            
            sbc.set_brightness(new_val)
            self.speaker.speak(f"Brightness set to {new_val} percent")
        except Exception as e:
            print(f"Brightness Error: {e}")
            self.speaker.speak("Failed to set brightness")

    def window_action(self, action):
        """
        minimize, maximize, close, switch
        """
        if action == "minimize":
            self.speaker.speak("Minimizing window")
            # Win+D is toggle desktop (reliable), but Win+M is minimize all.
            # Best for SINGLE window is often Alt+Space, N (but unreliable).
            # We will stick to Win+Down three times to be sure, or better:
            # Win+M minimizes all windows. Users usually mean "Get this out of my face".
            pyautogui.hotkey('win', 'down')
            pyautogui.hotkey('win', 'down') 
        elif action == "maximize":
            self.speaker.speak("Maximizing window")
            pyautogui.hotkey('win', 'up')
            pyautogui.hotkey('win', 'up') # Twice to ensure from minimized state
        elif action == "close":
            self.speaker.speak("Closing window")
            pyautogui.hotkey('alt', 'f4')
        elif action == "switch":
            self.speaker.speak("Switching tasks")
            # Hold alt, press tab, release alt
            pyautogui.hotkey('alt', 'tab')

    def take_screenshot(self):
        try:
            timestamp = time.strftime("%Y%m%d-%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            
            # Try Pictures/Screenshots first
            path = os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")
            
            # Create if doesn't exist
            if not os.path.exists(path):
                print(f"[DEBUG] Creating directory: {path}")
                os.makedirs(path)
            
            full_path = os.path.join(path, filename)
            print(f"[DEBUG] Saving screenshot to: {full_path}")
            
            pyautogui.screenshot(full_path)
            self.speaker.speak("Screenshot captured and saved")
            
            # Try to open it
            os.startfile(full_path)
            
        except OSError as e:
            # Fallback to current directory if permission denied
            self.speaker.speak("Saving to current folder instead")
            pyautogui.screenshot(f"screenshot_{timestamp}.png")
        except Exception as e:
            print(f"[ERROR] Screenshot failed: {e}")
            self.speaker.speak("I couldn't take a screenshot.")

    def system_power(self, action):
        if action == "lock":
            self.speaker.speak("Locking the computer")
            os.system("rundll32.exe user32.dll,LockWorkStation")
        elif action == "shutdown":
            self.speaker.speak("Shutting down in 10 seconds")
            os.system("shutdown /s /t 10")
        elif action == "restart":
            self.speaker.speak("Restarting in 10 seconds")
            os.system("shutdown /r /t 10")
        elif action == "abort":
            os.system("shutdown /a")
            self.speaker.speak("Shutdown aborted")

    def get_system_stats(self):
        battery = psutil.sensors_battery()
        plugged = "plugged in" if battery.power_plugged else "unplugged"
        percent = battery.percent
        
        self.speaker.speak(f"Battery is at {percent} percent and {plugged}.")
