import re
from vice.system_control import SystemController
from vice.search_control import SearchController

class IntentParser:
    def __init__(self, executor):
        self.executor = executor
        self.system = SystemController(executor.speaker)
        self.search = SearchController(executor.speaker)
        self._compile_patterns()

    def _compile_patterns(self):
        """
        Compiles regex patterns for intent matching.
        Order matters: Specific commands first, generic/fallback last.
        """
        self.patterns = [
            # --- System Power ---
            (r"\b(abort|cancel|stop)\s+shutdown\b", self.system.system_power, ["abort"]),
            (r"\b(shutdown|turn off)\s+(computer|pc|system)\b", self.system.system_power, ["shutdown"]),
            (r"\b(restart|reboot)\s+(computer|pc|system)\b", self.system.system_power, ["restart"]),
            (r"\b(lock)\s+(screen|computer|pc)\b", self.system.system_power, ["lock"]),
            (r"\b(go to sleep|exit|quit|bye|deactivate)\b", self.executor.exit_assistant, []),

            # --- Hardware Control ---
            # Brightness: "set brightness 50", "brightness 50%"
            (r"\b(set\s+)?brightness.*?(?P<level>\d+)", self.system.set_brightness, ["{level}"]),
            (r"\b(brightness)\s+(up|increase|higher)\b", self.system.set_brightness, ["up"]),
            (r"\b(brightness)\s+(down|decrease|lower)\b", self.system.set_brightness, ["down"]),
            
            # Volume: "volume up", "speak up", "mute"
            (r"\b(mute|silent mode)\b", self.system.set_volume, ["mute"]),
            (r"\b(unmute|speak up)\b", self.system.set_volume, ["unmute"]),
            (r"\b(volume)\s+(up|louder|increase)\b", self.system.set_volume, ["up"]),
            (r"\b(volume)\s+(down|quieter|decrease)\b", self.system.set_volume, ["down"]),
            
            # --- Windows / App Management ---
            (r"\b(minimize|minimise|hide)\s+(window|app)\b", self.system.window_action, ["minimize"]),
            (r"\b(maximize|maximise|fullscreen)\s+(window|app)\b", self.system.window_action, ["maximize"]),
            (r"\b(close|quit)\s+(current\s+)?(window|app|program)\b", self.system.window_action, ["close"]),
            (r"\b(switch)\s+(window|task|app)\b", self.system.window_action, ["switch"]),
            (r"\b(screenshot|capture screen|snip)\b", self.system.take_screenshot, []),
            (r"\b(battery|power)\s+(status|level|stats)\b", self.system.get_system_stats, []),

            # --- Utilities ---
            (r"\b(time|clock)\b", self.executor.tell_time, []),
            
            # --- Search & Content (Specific) ---
            # "search wikipedia for X", "define X", "what is X"
            (r"\b(wikipedia|define|what is|who is|tell me about)\s+(?P<query>.+)", self._handle_wikipedia, ["{query}"]),
            (r"\b(play|youtube)\s+(?P<query>.+)", self._handle_youtube, ["{query}"]),

            # --- App Launching ---
            # "open chrome", "launch notepad"
            (r"\b(open|start|launch)\s+(?P<app>.+)", self.executor.open_application, ["{app}"]),

            # --- Search (Generic Fallback) ---
            # "search for cats", "google searching"
            (r"\b(search|google)\s+(for\s+)?(?P<query>.+)", self.executor.search_web, ["{query}"]),
        ]

    def parse_and_execute(self, text):
        text = text.lower().strip()
        print(f"[DEBUG] Processing Intent: '{text}'")

        for pattern, func, args in self.patterns:
            match = re.search(pattern, text)
            if match:
                # Extract named groups from regex
                kwargs = match.groupdict()
                
                # Format arguments
                clean_args = []
                for arg in args:
                    # If arg is a template string like "{query}", format it
                    if isinstance(arg, str) and "{" in arg and "}" in arg:
                        try:
                            clean_args.append(arg.format(**kwargs).strip())
                        except KeyError:
                            # Fallback if group missing logic
                            clean_args.append(arg)
                    else:
                        clean_args.append(arg)
                
                print(f"[DEBUG] Matched: {func.__name__} | Args: {clean_args}")
                try:
                    func(*clean_args)
                except Exception as e:
                    print(f"[ERROR] Execution failed: {e}")
                    self.executor.speaker.speak("I encountered an error executing that command.")
                return

        # Fallback if no patterns match
        self.executor.speaker.speak("I'm not sure how to help with that.")

    def _handle_wikipedia(self, query):
        """Helper to clean query for wikipedia"""
        # Strip common prefixes if they got stuck in the capture group
        query = re.sub(r"^(search|for|who is|wikipedia|define|what is|tell me about)\s+", "", query)
        if query:
            self.search.search_wikipedia(query.strip())
        else:
            self.executor.speaker.speak("What should I look up?")

    def _handle_youtube(self, query):
        """Helper to clean query for youtube"""
        # Strip common prefixes
        query = re.sub(r"^(on|youtube|video|music)\s+", "", query) 
        if query:
            self.search.search_youtube(query.strip())
        else:
            self.executor.open_application("youtube")
