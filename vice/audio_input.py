import speech_recognition as sr
import sounddevice as sd
import numpy as np
import queue
import time

class Listener:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        
        # Audio configuration
        self.samplerate = 16000
        self.channels = 1
        self.dtype = 'int16'
        
        # State
        self.noise_floor = 500 # Initial guess
        self.dynamic_threshold = 1000
        self.rolling_energy = []
        
        print(f"[System] Microphone initialized. Sample Rate: {self.samplerate}")

    def _update_noise_floor(self, energy):
        """Roling average noise floor update"""
        self.rolling_energy.append(energy)
        if len(self.rolling_energy) > 50: # Keep last ~2-3 seconds of stats
            self.rolling_energy.pop(0)
        
        # Avg of the quietest 20% frames to find floor
        if self.rolling_energy:
            sorted_energy = sorted(self.rolling_energy)
            low_end = sorted_energy[:max(1, int(len(sorted_energy) * 0.2))]
            self.noise_floor = int(np.mean(low_end))
            # Trigger is fairly sensitive: 3x noise floor or min 800
            self.dynamic_threshold = max(self.noise_floor * 3, 800)

    def wait_for_sound(self):
        """
        Blocking loop. Returns True when loud sound is detected.
        Does NOT record audio for transcription.
        """
        # print("\r[State] IDLE... (waiting for voice)", end="", flush=True)
        with sd.InputStream(samplerate=self.samplerate, channels=self.channels, 
                          dtype=self.dtype) as stream:
            while True:
                # Read 200ms chunks
                data, overflow = stream.read(int(self.samplerate * 0.2))
                if overflow:
                    pass # Ignore overflow in idle
                
                energy = np.max(np.abs(data))
                self._update_noise_floor(energy)

                if energy > self.dynamic_threshold:
                    # print(f"\n[Trigger] Detected Energy: {energy} (Threshold: {self.dynamic_threshold})")
                    return True
                
                # Optional: Sleep tiny bit to reduce CPU? 
                # InputStream.read is blocking so no sleep needed.

    def listen_and_recognize(self):
        """
        Called WHEN intent to speak is established.
        Records until silence.
        """
        q = queue.Queue()
        
        def callback(indata, frames, time, status):
            q.put(indata.copy())

        # print(" -> [State] LISTENING", flush=True)

        audio_frames = []
        silence_start = None
        max_silence = 0.8 # Shorter silence timeout for snappiness
        max_record_time = 8.0 # Max command length
        
        # Pre-roll: We missed the first 200ms in 'wait_for_sound', usually that's fine 
        # for "Jarvis" (J-arvis), but we might want to be faster. 
        # The architecture accepts this latency for now.

        with sd.InputStream(samplerate=self.samplerate, channels=self.channels, 
                          dtype=self.dtype, callback=callback):
            
            start_time = time.time()
            first_sound_seen = False
            
            while True:
                data = q.get()
                audio_frames.append(data)
                energy = np.max(np.abs(data))

                # Update max record timeout
                if time.time() - start_time > max_record_time:
                    break

                # Dynamic VAD Logic
                if energy > self.dynamic_threshold * 0.8: # Hysteresis: keep recording if slightly lower than trigger
                    silence_start = None
                    first_sound_seen = True
                else:
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > max_silence:
                        # Only stop if we actually heard something substantial first
                        if first_sound_seen: 
                            break
                        # If we haven't heard anything yet (rare since we just triggered), keep waiting briefly
                        if time.time() - start_time > 1.0: # Quit if 1s of silence at start
                           break
        
        if not audio_frames:
            return None

        # Process
        # print(" -> [State] TRANSCRIBING")
        audio_data_np = np.concatenate(audio_frames, axis=0)
        audio_bytes = audio_data_np.tobytes()
        audio_source = sr.AudioData(audio_bytes, self.samplerate, 2)
        
        try:
            # We assume "jarvis" is the wake word, so we want the engine to be biased if possible, 
            # but Google Web API doesn't support phrases easily without cloud config.
            text = self.recognizer.recognize_google(audio_source)
            return text.lower()
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            print("[Error] Offline or API error.")
            return None
        except Exception as e:
            print(f"[Error] {e}")
            return None
