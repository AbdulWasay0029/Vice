import wikipedia
import webbrowser

class SearchController:
    def __init__(self, speaker):
        self.speaker = speaker

    def search_wikipedia(self, query):
        self.speaker.speak(f"Searching Wikipedia for {query}")
        try:
            # Get summary (limited to 2 sentences)
            summary = wikipedia.summary(query, sentences=2)
            
            # Clean up text (remove [1], [2] styles etc)
            import re
            clean_summary = re.sub(r'\[\d+\]', '', summary)
            
            print(f"[Results] {clean_summary}") # Ensure user can read it too
            
            # Combine to ensure engine handles it as one block
            self.speaker.speak(f"According to Wikipedia. {clean_summary}")
            
        except wikipedia.exceptions.DisambiguationError as e:
            self.speaker.speak("There are many results for that. Please be more specific.")
        except wikipedia.exceptions.PageError:
            self.speaker.speak("I couldn't find a Wikipedia page for that.")
        except Exception as e:
            print(f"Wiki Error: {e}")
            self.speaker.speak("Something went wrong with the search.")

    def search_youtube(self, query):
        self.speaker.speak(f"Playing {query} on YouTube")
        url = f"https://www.youtube.com/results?search_query={query}"
        webbrowser.open(url)
