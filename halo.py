"""
H.A.L.O - Highly Advanced Language Operator
Intelligent AI Assistant powered by Google Gemini (FREE!)
"""

import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import os
import json
import google.generativeai as genai
from mtranslate import translate
from colorama import Fore, Style, init

init(autoreset=True)

class HALO:
    def __init__(self):
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = False
        self.recognizer.energy_threshold = 4000
        self.recognizer.pause_threshold = 0.5
        self.recognizer.non_speaking_duration = 0.3
        
        # Initialize text-to-speech
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 175)
        self.engine.setProperty('volume', 0.9)
        
        # Language settings
        self.current_language = "en"
        self.listening_language = "en"
        self.auto_detect = False
        
        self.available_languages = {
            "en": {"name": "English", "code": "en-US"},
            "de": {"name": "German", "code": "de-DE"}
        }
        
        # Set up voices
        self.setup_voices()
        
        # User preferences
        self.user_name = "Sir"
        self.preferences_file = "halo_preferences.json"
        self.load_preferences()
        
        # Conversation context for intelligent responses
        self.conversation_context = []
        self.max_context_length = 10
        
        # Google Gemini setup (FREE!)
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.use_ai = False
        
        if self.gemini_api_key:
            try:
                genai.configure(api_key=self.gemini_api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                self.use_ai = True
                print(f"{Fore.GREEN}✅ Gemini AI initialized successfully!")
            except Exception as e:
                print(f"{Fore.RED}❌ Gemini initialization failed: {e}")
                self.use_ai = False
        
        # Running state
        self.running = True
        
    def setup_voices(self):
        """Set up voices for different languages"""
        voices = self.engine.getProperty('voices')
        self.voices = {}
        
        for voice in voices:
            if 'english' in voice.name.lower():
                self.voices['en'] = voice.id
            elif 'german' in voice.name.lower() or 'deutsch' in voice.name.lower():
                self.voices['de'] = voice.id
        
        if 'en' not in self.voices:
            self.voices['en'] = voices[0].id if len(voices) > 0 else None
        if 'de' not in self.voices:
            self.voices['de'] = voices[1].id if len(voices) > 1 else voices[0].id
    
    def speak(self, text, language=None, color=Fore.CYAN):
        """Convert text to speech"""
        if language is None:
            language = self.current_language
        
        if language in self.voices:
            self.engine.setProperty('voice', self.voices[language])
        
        lang_flag = "🇩🇪" if language == "de" else "🇺🇸"
        ai_indicator = "🧠 GEMINI" if self.use_ai else "📋 BASIC"
        print(f"{color}H.A.L.O {lang_flag} [{ai_indicator}]: {text}")
        
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen(self, timeout=10):
        """Listen for voice input"""
        with sr.Microphone() as source:
            if self.auto_detect:
                print(f"{Fore.YELLOW}🎤 Listening... (AUTO-DETECT)")
            else:
                lang_name = self.available_languages[self.listening_language]['name']
                lang_flag = "🇩🇪" if self.listening_language == "de" else "🇺🇸"
                print(f"{Fore.YELLOW}🎤 Listening for {lang_flag} {lang_name}...")
            
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            try:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
                print(f"{Fore.CYAN}🔄 Processing...")
                
                if not self.auto_detect:
                    language_code = self.available_languages[self.listening_language]['code']
                    try:
                        text = self.recognizer.recognize_google(audio, language=language_code)
                        return text, self.listening_language
                    except:
                        try:
                            text = self.recognizer.recognize_google(audio, language="en-US")
                            if any(word in text.lower() for word in ['german mode', 'english mode', 'auto mode']):
                                return text, "en"
                            return None, None
                        except:
                            return None, None
                else:
                    # Try both languages in auto mode
                    try:
                        text = self.recognizer.recognize_google(audio, language="en-US")
                        return text, "en"
                    except:
                        pass
                    
                    try:
                        text = self.recognizer.recognize_google(audio, language="de-DE")
                        return text, "de"
                    except:
                        pass
                    
                    return None, None
            
            except sr.WaitTimeoutError:
                return None, None
            except sr.UnknownValueError:
                print(f"{Fore.RED}❌ Could not understand audio")
                return None, None
            except sr.RequestError as e:
                print(f"{Fore.RED}❌ API error: {e}")
                return None, None
    
    def ask_gemini(self, user_message, language="en"):
        """Ask Google Gemini for intelligent response"""
        if not self.use_ai:
            return None
        
        try:
            # Build context-aware prompt
            system_context = f"""You are H.A.L.O (Highly Advanced Language Operator), a helpful AI assistant.

Personality: Friendly and helpful
User's name: {self.user_name}
User is learning: {language}
Current language: {"German" if language == "de" else "English"}

Guidelines:
- Keep responses concise (2-4 sentences max for simple questions)
- Respond in {language.upper()} language
- If user is learning German, gently correct mistakes
- Be conversational and natural
- Remember you're a voice assistant

User question: {user_message}"""

            # Generate response
            print(f"{Fore.CYAN}🧠 Gemini thinking...")
            response = self.model.generate_content(system_context)
            
            return response.text
            
        except Exception as e:
            print(f"{Fore.RED}❌ Gemini error: {e}")
            return None
    
    def get_quick_info(self, query_type):
        """Get quick information without AI"""
        if query_type == "time":
            return datetime.datetime.now().strftime("%H:%M")
        elif query_type == "date":
            return datetime.datetime.now().strftime("%B %d, %Y")
        elif query_type == "day":
            return datetime.datetime.now().strftime("%A")
        return None
    
    def handle_basic_command(self, command, language):
        """Handle basic system commands (non-AI)"""
        command_lower = command.lower()
        
        # Mode switching
        if 'german mode' in command_lower or 'deutsch modus' in command_lower:
            self.auto_detect = False
            self.listening_language = "de"
            self.current_language = "de"
            self.save_preferences()
            self.speak("Deutsch-Modus aktiviert! Sprechen Sie jetzt auf Deutsch.", "de", Fore.GREEN)
            return True
        
        elif 'english mode' in command_lower or 'englisch modus' in command_lower:
            self.auto_detect = False
            self.listening_language = "en"
            self.current_language = "en"
            self.save_preferences()
            self.speak("English mode activated! You can now speak in English.", "en", Fore.GREEN)
            return True
        
        elif 'auto mode' in command_lower:
            self.auto_detect = True
            self.save_preferences()
            responses = {
                "en": "Auto-detect mode enabled!",
                "de": "Auto-Erkennungsmodus aktiviert!"
            }
            self.speak(responses[language], language, Fore.GREEN)
            return True
        
        # Quick commands
        if 'what time' in command_lower or 'wie spät' in command_lower:
            time_str = self.get_quick_info("time")
            responses = {
                "en": f"The time is {time_str}",
                "de": f"Es ist {time_str} Uhr"
            }
            self.speak(responses[language], language)
            return True
        
        if 'what date' in command_lower or 'welches datum' in command_lower:
            date_str = self.get_quick_info("date")
            responses = {
                "en": f"Today is {date_str}",
                "de": f"Heute ist der {date_str}"
            }
            self.speak(responses[language], language)
            return True
        
        # Open websites
        if 'open youtube' in command_lower or 'öffne youtube' in command_lower:
            webbrowser.open("https://www.youtube.com")
            responses = {
                "en": "Opening YouTube",
                "de": "Öffne YouTube"
            }
            self.speak(responses[language], language)
            return True
        
        if 'open google' in command_lower or 'öffne google' in command_lower:
            webbrowser.open("https://www.google.com")
            responses = {
                "en": "Opening Google",
                "de": "Öffne Google"
            }
            self.speak(responses[language], language)
            return True
        
        # Search
        if any(word in command_lower for word in ['search for', 'google', 'suche nach']):
            search_term = command_lower
            for word in ['search for', 'google', 'suche nach', 'search', 'suche']:
                search_term = search_term.replace(word, '')
            search_term = search_term.strip()
            
            if search_term:
                webbrowser.open(f"https://www.google.com/search?q={search_term}")
                responses = {
                    "en": f"Searching for {search_term}",
                    "de": f"Suche nach {search_term}"
                }
                self.speak(responses[language], language)
                return True
        
        # Exit
        if any(word in command_lower for word in ['stop', 'exit', 'quit', 'shutdown', 'beenden']):
            responses = {
                "en": f"Goodbye, {self.user_name}. See you next time!",
                "de": f"Auf Wiedersehen, {self.user_name}. Bis zum nächsten Mal!"
            }
            self.speak(responses[language], language, Fore.RED)
            self.save_preferences()
            self.running = False
            return True
        
        return False
    
    def process_command(self, command, language):
        """Main command processor with AI intelligence"""
        # Update language
        if not self.auto_detect:
            self.current_language = self.listening_language
        else:
            self.current_language = language
        
        # Try basic commands first (fast response)
        if self.handle_basic_command(command, language):
            return
        
        # Use AI for everything else
        if self.use_ai:
            ai_response = self.ask_gemini(command, language)
            
            if ai_response:
                # Store context
                self.conversation_context.append({
                    "user": command,
                    "assistant": ai_response,
                    "language": language,
                    "timestamp": datetime.datetime.now().isoformat()
                })
                
                # Limit context size
                if len(self.conversation_context) > self.max_context_length:
                    self.conversation_context = self.conversation_context[-self.max_context_length:]
                
                self.speak(ai_response, language)
                return
        
        # Fallback if no AI
        responses = {
            "en": "I can help with basic commands like: time, date, open YouTube, search Google. For full intelligence, set up Gemini API key.",
            "de": "Ich kann mit Basisbefehlen helfen wie: Zeit, Datum, YouTube öffnen, Google suchen. Für volle Intelligenz, richten Sie den Gemini API-Schlüssel ein."
        }
        self.speak(responses[language], language)
    
    def save_preferences(self):
        """Save preferences"""
        prefs = {
            "user_name": self.user_name,
            "current_language": self.current_language,
            "listening_language": self.listening_language,
            "auto_detect": self.auto_detect,
            "conversation_context": self.conversation_context[-20:]
        }
        with open(self.preferences_file, 'w') as f:
            json.dump(prefs, f, indent=2)
    
    def load_preferences(self):
        """Load preferences"""
        if os.path.exists(self.preferences_file):
            try:
                with open(self.preferences_file, 'r') as f:
                    prefs = json.load(f)
                    self.user_name = prefs.get("user_name", "Sir")
                    self.current_language = prefs.get("current_language", "en")
                    self.listening_language = prefs.get("listening_language", "en")
                    self.auto_detect = prefs.get("auto_detect", False)
                    self.conversation_context = prefs.get("conversation_context", [])
            except:
                pass
    
    def run(self):
        """Main loop"""
        # Check for API key
        if not self.gemini_api_key:
            print(f"{Fore.YELLOW}")
            print("=" * 70)
            print("⚠️  WARNING: Gemini API key not found!")
            print("=" * 70)
            print("H.A.L.O will work in BASIC mode (preset commands only).")
            print()
            print("To enable AI intelligence:")
            print("1. Get FREE API key from: https://aistudio.google.com/app/apikey")
            print("2. Set environment variable: export GEMINI_API_KEY='your-key'")
            print("3. Or add to ~/.bashrc for permanent setup")
            print()
            print("Without AI, H.A.L.O can only do basic commands.")
            print("=" * 70)
            print(Style.RESET_ALL)
        
        # Startup
        startup = {
            "en": f"H.A.L.O online. Welcome {self.user_name}. {'Gemini AI active.' if self.use_ai else 'Running in basic mode.'} How can I help you today?",
            "de": f"H.A.L.O online. Willkommen {self.user_name}. {'Gemini KI aktiv.' if self.use_ai else 'Im Basismodus.'} Wie kann ich Ihnen heute helfen?"
        }
        self.speak(startup[self.current_language], self.current_language, Fore.GREEN)
        
        # Main loop
        while self.running:
            print(f"\n{Fore.MAGENTA}{'='*70}")
            mode_text = "AUTO" if self.auto_detect else f"{self.listening_language.upper()}"
            ai_text = "🧠 GEMINI AI" if self.use_ai else "📋 BASIC MODE"
            print(f"{Fore.CYAN}🎙️  Mode: {mode_text} | {ai_text}")
            
            text, detected_language = self.listen(timeout=15)
            
            if text and detected_language:
                lang_flag = "🇩🇪" if detected_language == "de" else "🇺🇸"
                print(f"{Fore.GREEN}👤 You {lang_flag}: {text}")
                
                self.process_command(text, detected_language)
        
        print(f"{Fore.RED}🔴 H.A.L.O shutting down...")


def main():
    """Initialize and run H.A.L.O"""
    print(f"{Fore.CYAN}")
    print("=" * 70)
    print("  _   _     ___     _       ___  ")
    print(" | | | |   / _ \\   | |     / _ \\ ")
    print(" | |_| |  / /_\\ \\  | |    | | | |")
    print(" |  _  |  |  _  |  | |    | | | |")
    print(" | | | |  | | | |  | |___ | |_| |")
    print(" |_| |_|  |_| |_|  |_____| \\___/ ")
    print()
    print(" Highly Advanced Language Operator")
    print(" 🧠 Powered by Google Gemini AI (FREE!)")
    print("=" * 70)
    print(Style.RESET_ALL)
    
    try:
        halo = HALO()
        halo.run()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️  Interrupted by user")
    except Exception as e:
        print(f"{Fore.RED}❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()