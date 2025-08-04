import speech_recognition as sr
import pyttsx3
import threading
import time
from ai_brain import AIBrain

class VoiceController:
    def __init__(self, ai_brain=None):
        self.ai_brain = ai_brain or AIBrain()
        
        # Speech recognition setup
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Text-to-speech setup
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)  # Speed of speech
        self.tts_engine.setProperty('volume', 0.9)  # Volume level
        
        # Voice settings
        self.listening = False
        self.wake_word = "computer"
        self.commands_enabled = True
        
        # Calibrate microphone
        self._calibrate_microphone()
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise"""
        try:
            with self.microphone as source:
                print("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Microphone calibrated.")
        except Exception as e:
            print(f"Error calibrating microphone: {e}")
    
    def speak(self, text):
        """Convert text to speech"""
        try:
            print(f"AI: {text}")
            # Use threading to avoid run loop conflicts
            import threading
            
            def speak_thread():
                try:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                except:
                    pass
            
            thread = threading.Thread(target=speak_thread, daemon=True)
            thread.start()
            thread.join(timeout=5)  # Wait max 5 seconds
            
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
    
    def listen_once(self, timeout=5):
        """Listen for a single voice command"""
        try:
            with self.microphone as source:
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            print("Processing speech...")
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text.lower()
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Error with speech recognition service: {e}")
            return None
    
    def start_continuous_listening(self, callback=None):
        """Start continuous voice command listening"""
        self.listening = True
        
        def listen_loop():
            while self.listening:
                try:
                    command = self.listen_once(timeout=1)
                    if command:
                        if self.wake_word in command:
                            # Wake word detected
                            self.speak("Yes, I'm listening.")
                            
                            # Listen for actual command
                            actual_command = self.listen_once(timeout=10)
                            if actual_command:
                                if callback:
                                    callback(actual_command)
                                else:
                                    self.process_voice_command(actual_command)
                        elif self.commands_enabled:
                            # Direct command without wake word
                            if callback:
                                callback(command)
                            else:
                                self.process_voice_command(command)
                
                except Exception as e:
                    print(f"Error in listening loop: {e}")
                    time.sleep(1)
        
        # Start listening in separate thread
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()
        print("Started continuous listening...")
    
    def stop_listening(self):
        """Stop continuous listening"""
        self.listening = False
        print("Stopped listening.")
    
    def process_voice_command(self, command):
        """Process and execute voice commands using AI"""
        print(f"Processing command: {command}")
        
        # Use AI to understand the command
        understanding = self.ai_brain.understand_natural_command(command)
        
        if "error" in understanding:
            self.speak("I didn't understand that command. Could you please repeat?")
            return
        
        intent = understanding.get("intent", "")
        actions = understanding.get("actions", [])
        
        # Respond based on intent
        if "stop" in intent.lower() or "quit" in intent.lower():
            self.speak("Stopping voice control.")
            self.stop_listening()
            return {"action": "stop"}
        
        elif "screenshot" in intent.lower() or "capture" in intent.lower():
            self.speak("Taking a screenshot.")
            return {"action": "screenshot"}
        
        elif "type" in intent.lower() or "write" in intent.lower():
            # Extract text to type
            text_to_type = self._extract_text_from_command(command)
            if text_to_type:
                self.speak(f"Typing: {text_to_type}")
                return {"action": "type", "text": text_to_type}
            else:
                self.speak("What would you like me to type?")
                text_input = self.listen_once(timeout=10)
                if text_input:
                    return {"action": "type", "text": text_input}
        
        elif "click" in intent.lower():
            self.speak("Where would you like me to click?")
            return {"action": "click", "coordinates": "voice_guided"}
        
        elif "open" in intent.lower():
            app_name = self._extract_app_name(command)
            if app_name:
                self.speak(f"Opening {app_name}")
                return {"action": "open_app", "app_name": app_name}
            else:
                # Try to extract app name from the full command
                app_name = self._extract_app_name(command)
                if not app_name:
                    # Fallback - extract after "open"
                    words = command.split()
                    try:
                        open_index = [i for i, word in enumerate(words) if "open" in word.lower()][0]
                        if open_index + 1 < len(words):
                            app_name = words[open_index + 1]
                            self.speak(f"Opening {app_name}")
                            return {"action": "open_app", "app_name": app_name}
                    except:
                        pass
        
        elif "search" in intent.lower():
            search_term = self._extract_search_term(command)
            if search_term:
                self.speak(f"Searching for {search_term}")
                return {"action": "search", "term": search_term}
        
        else:
            # Handle common conversational commands
            if any(word in command.lower() for word in ["hello", "hi", "hey"]):
                self.speak("Hello! How can I help you?")
                return {"action": "greeting"}
            
            elif any(word in command.lower() for word in ["how are you", "how r u"]):
                self.speak("I'm doing great! Ready to help you with computer tasks.")
                return {"action": "status_check"}
            
            else:
                # Use AI to generate appropriate response
                try:
                    response = self.ai_brain.make_decision(
                        f"User said: {command}",
                        context="Voice command processing"
                    )
                    self.speak(response)
                    return {"action": "ai_response", "response": response}
                except Exception as e:
                    self.speak("I'm not sure how to help with that. Try commands like 'open notepad' or 'take screenshot'.")
                    return {"action": "help"}
    
    def _extract_text_from_command(self, command):
        """Extract text to type from voice command"""
        import re
        
        patterns = [
            r'type\s+"([^"]+)"',
            r"type\s+'([^']+)'",
            r'write\s+"([^"]+)"',
            r"write\s+'([^']+)'",
            r'type\s+(.+)',
            r'write\s+(.+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_app_name(self, command):
        """Extract application name from voice command"""
        import re
        
        patterns = [
            r'open\s+(.+?)(?:\s+application|\s+app|$)',
            r'start\s+(.+?)(?:\s+application|\s+app|$)',
            r'launch\s+(.+?)(?:\s+application|\s+app|$)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_search_term(self, command):
        """Extract search term from voice command"""
        import re
        
        patterns = [
            r'search\s+for\s+(.+)',
            r'find\s+(.+)',
            r'look\s+for\s+(.+)',
            r'search\s+(.+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def ask_question(self, question):
        """Ask a question and wait for voice response"""
        self.speak(question)
        response = self.listen_once(timeout=15)
        return response
    
    def confirm_action(self, action_description):
        """Ask for confirmation before performing action"""
        response = self.ask_question(f"Should I {action_description}? Say yes or no.")
        
        if response:
            if "yes" in response.lower() or "confirm" in response.lower() or "do it" in response.lower():
                return True
            elif "no" in response.lower() or "cancel" in response.lower() or "stop" in response.lower():
                return False
        
        return False
    
    def set_voice_properties(self, rate=150, volume=0.9, voice_id=None):
        """Configure voice properties"""
        self.tts_engine.setProperty('rate', rate)
        self.tts_engine.setProperty('volume', volume)
        
        if voice_id is not None:
            voices = self.tts_engine.getProperty('voices')
            if voice_id < len(voices):
                self.tts_engine.setProperty('voice', voices[voice_id].id)
    
    def list_available_voices(self):
        """List available TTS voices"""
        voices = self.tts_engine.getProperty('voices')
        voice_list = []
        
        for i, voice in enumerate(voices):
            voice_info = {
                'id': i,
                'name': voice.name,
                'language': getattr(voice, 'languages', ['Unknown'])[0]
            }
            voice_list.append(voice_info)
            print(f"{i}: {voice.name} ({voice_info['language']})")
        
        return voice_list
    
    def set_wake_word(self, wake_word):
        """Set custom wake word"""
        self.wake_word = wake_word.lower()
        print(f"Wake word set to: {self.wake_word}")
    
    def enable_commands(self, enabled=True):
        """Enable/disable direct commands (without wake word)"""
        self.commands_enabled = enabled
        status = "enabled" if enabled else "disabled"
        print(f"Direct commands {status}")
    
    def get_voice_status(self):
        """Get current voice controller status"""
        return {
            "listening": self.listening,
            "wake_word": self.wake_word,
            "commands_enabled": self.commands_enabled,
            "tts_rate": self.tts_engine.getProperty('rate'),
            "tts_volume": self.tts_engine.getProperty('volume')
        }
    
    def voice_guided_click(self, screen_controller):
        """Use voice to guide mouse clicking"""
        self.speak("I'll help you click. Say 'up', 'down', 'left', 'right' to move the cursor, then say 'click' when ready.")
        
        current_x, current_y = screen_controller.mouse.get_position()
        step_size = 50
        
        while True:
            command = self.listen_once(timeout=30)
            
            if not command:
                self.speak("I didn't hear anything. Say 'cancel' to stop.")
                continue
            
            if "up" in command:
                current_y -= step_size
                screen_controller.mouse.move_to(current_x, current_y)
                self.speak("Moved up")
            
            elif "down" in command:
                current_y += step_size
                screen_controller.mouse.move_to(current_x, current_y)
                self.speak("Moved down")
            
            elif "left" in command:
                current_x -= step_size
                screen_controller.mouse.move_to(current_x, current_y)
                self.speak("Moved left")
            
            elif "right" in command:
                current_x += step_size
                screen_controller.mouse.move_to(current_x, current_y)
                self.speak("Moved right")
            
            elif "click" in command:
                screen_controller.mouse.click()
                self.speak("Clicked!")
                break
            
            elif "cancel" in command or "stop" in command:
                self.speak("Cancelled.")
                break
            
            elif "smaller" in command or "precise" in command:
                step_size = 10
                self.speak("Switched to precise movement")
            
            elif "bigger" in command or "faster" in command:
                step_size = 100
                self.speak("Switched to large movements")
            
            else:
                self.speak("Say up, down, left, right to move, click to click, or cancel to stop.")