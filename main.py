import time
from vice.audio_input import Listener
from vice.audio_output import Speaker
from vice.actions import ActionExecutor
from vice.intent_parser import IntentParser

def main():
    print("-------------------------------------------------")
    print("   JARVIS - Voice Automation System (Refactored) ")
    print("-------------------------------------------------")
    
    # Initialize Core Components
    try:
        speaker = Speaker()
        listener = Listener()
        executor = ActionExecutor(speaker)
        parser = IntentParser(executor)
    except Exception as e:
        print(f"[CRITICAL] Failed to initialize: {e}")
        return

    speaker.speak("Systems online.")
    
    WAKE_WORD = "jarvis"
    active_session_expiry = 0
    SESSION_TIMEOUT = 8.0 # Seconds to keep listening after wake word

    while True:
        # 1. Efficient Blocking Wait (Local Energy Gate)
        # print("\r[.]", end="", flush=True)
        if listener.wait_for_sound():
            
            # 2. Record & Transcribe (Cloud)
            print("\n[!] Listening...", flush=True)
            text = listener.listen_and_recognize()
            
            if not text:
                continue
            
            # 3. Wake Word & Session Logic
            now = time.time()
            is_active = now < active_session_expiry
            command = ""
            
            if WAKE_WORD in text:
                print(f"[Wake] Detected '{WAKE_WORD}'")
                active_session_expiry = now + SESSION_TIMEOUT
                # Extract command: "Jarvis open chrome" -> "open chrome"
                # Split by wake word, take the last part
                parts = text.split(WAKE_WORD)
                command = parts[-1].strip()
                
                # If they just said "Jarvis", notify and wait
                if not command:
                    speaker.speak("Yes?")
                    continue 

            elif is_active:
                print(f"[Session] Active (expires in {int(active_session_expiry - now)}s)")
                command = text
                active_session_expiry = now + SESSION_TIMEOUT # Extend session
            
            else:
                print(f"[Ignored] '{text}' (No wake word)")
                continue

            # 4. Execute
            if command:
                parser.parse_and_execute(command)

if __name__ == "__main__":
    main()
