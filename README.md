# Jarvis Voice Assistant

A fast, local, and reliable voice assistant for Windows, designed for speed and productivity.

## ⚡ Quick Start

### 1. Installation
If you are running this for the first time:
```powershell
pip install -r requirements.txt
```
*(Note: If you encounter errors with `pyaudio`, the system is configured to use `sounddevice` as a robust fallback.)*

### 2. Run the Assistant
Double-click `run.bat` (or run `python main.py` in terminal).

### 3. Usage
1.  **Wait for Calibration:** When you see **"Calibrating..."**, stay <ins>SILENT</ins> for 2 seconds.
2.  **Ready:** Wait for the message **"READY"**.
3.  **Speak:** Say **"Jarvis"**, followed by your command.

---

## 🗣️ Command Reference

### 🖥️ System & Windows
| Action | Example Command | Notes |
| :--- | :--- | :--- |
| **Volume** | "Jarvis, volume up", "Mute", "Unmute" | Can also say "Silent mode" |
| **Brightness** | "Brightness up", "Set brightness to 50" | Works best on Laptops |
| **Windows** | "Minimize window", "Maximize", "Switch app" | "Hide window" also works |
| **Screen** | "Take a screenshot", "Lock screen" | Saves to `Pictures/Screenshots` |
| **Power** | "Shutdown computer", "Restart" | Gives a 10s cancelable timer |
| **Battery** | "Check battery", "System stats" | Reads % and plug status |

### 🌐 Web & Knowledge
| Action | Example Command | Notes |
| :--- | :--- | :--- |
| **Search** | "Search for Python tutorials" | Opens default browser |
| **Definitions** | "What is Python?", "Who is Elon Musk?" | Reads definition from Wiki |
| **Wikipedia** | "Wikipedia Quantum Physics" | Reads summary aloud |
| **YouTube** | "Play Lo-Fi beats", "Open YouTube" | Searches or opens Home |
| **Time** | "What time is it?" | |

### 📂 Apps
| Action | Example Command | Notes |
| :--- | :--- | :--- |
| **Launch** | "Open VSCode", "Open Calculator", "Start Chrome" | Supports standard Windows apps |
| **Close** | "Close window", "Close app" | Simulates Alt+F4 |

---

## ⚠️ Troubleshooting & Limitations

1.  **Microphone Issues ("It ignores me")**
    *   **Cause:** Background noise during the 2-second calibration at startup.
    *   **Fix:** Restart the app and keep the room quiet until it says "READY".
    *   **Fix:** Ensure your microphone is the *Default Recording Device* in Windows Settings.

2.  **Brightness Doesn't Change**
    *   **Cause:** Desktop monitors (HDMI/DP) often don't support software brightness control (DDC/CI).
    *   **Fix:** Works 100% on Laptops. For desktops, try enabling DDC/CI in your monitor's OSD menu.

3.  **Screenshots**
    *   **Location:** Saved to `C:\Users\username\Pictures\Screenshots`.
    *   **Fallback:** If that folder is blocked (e.g., OneDrive errors), it saves to the current Jarvis folder.

4.  **Speech Quality**
    *   **Voice:** Uses the built-in Windows TTS engine. You can change the voice (Male/Female) in **Windows Settings > Time & Language > Speech**. Setup will prefer "Microsoft Zira" (Female) if available.

---

## 🔧 Developer Info

*   **Wake Word:** `jarvis` (Case-insensitive)
*   **VAD (Voice Activity Detection):** Custom energy-based logic using `sounddevice` and `numpy`.
*   **STT (Speech-to-Text):** Google Web Speech API (High accuracy, requires internet).
*   **Automation:** `pyautogui` for keyboard simulation, `psutil` for system stats, `screen_brightness_control` for display.

### Directory Structure
```text
Jarvis/
├── main.py                # Main loop & Calibration
├── run.bat                # Launcher script
├── requirements.txt       # Python dependencies
└── vice/                  # Core Modules
    ├── audio_input.py     # Microphone logic
    ├── audio_output.py    # TTS Speaker
    ├── intent_parser.py   # Command routing
    ├── system_control.py  # OS automation
    └── search_control.py  # Web tools
```
