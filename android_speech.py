"""
Android Speech Recognition and Text-to-Speech Module
"""

from kivy.utils import platform
from kivy.logger import Logger

if platform == 'android':
    from jnius import autoclass, PythonJavaClass, java_method
    try:
        from android.runnable import run_on_ui_thread
    except ImportError:
        # Fallback for desktop testing
        def run_on_ui_thread(func):
            return func
    
    # Java classes
    TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
    Locale = autoclass('java.util.Locale')
    SpeechRecognizer = autoclass('android.speech.SpeechRecognizer')
    RecognizerIntent = autoclass('android.speech.RecognizerIntent')
    Intent = autoclass('android.content.Intent')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Bundle = autoclass('android.os.Bundle')
else:
    # Desktop fallback decorator
    def run_on_ui_thread(func):
        return func


class AndroidTTS:
    """Android Text-to-Speech wrapper"""
    
    def __init__(self):
        self.tts = None
        self.is_initialized = False
        
        if platform == 'android':
            self.initialize()
    
    @run_on_ui_thread
    def initialize(self):
        """Initialize Android TTS"""
        try:
            activity = PythonActivity.mActivity
            self.tts = TextToSpeech(activity, TTSInitListener())
            Logger.info("AndroidTTS: TTS initialized")
        except Exception as e:
            Logger.error(f"AndroidTTS: Failed to initialize: {e}")
    
    def speak(self, text, language='en'):
        """Speak text using Android TTS"""
        if not self.tts:
            Logger.warning("AndroidTTS: TTS not initialized")
            return
        
        try:
            # Set language
            if language == 'en':
                locale = Locale.US
            elif language == 'ko':
                locale = Locale.KOREA
            else:
                locale = Locale.US
            
            result = self.tts.setLanguage(locale)
            
            if result == TextToSpeech.LANG_MISSING_DATA or result == TextToSpeech.LANG_NOT_SUPPORTED:
                Logger.warning(f"AndroidTTS: Language {language} not supported")
                return
            
            # Speak text
            self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, None, None)
            Logger.info(f"AndroidTTS: Speaking: {text[:30]}...")
            
        except Exception as e:
            Logger.error(f"AndroidTTS: Failed to speak: {e}")
    
    def stop(self):
        """Stop TTS"""
        if self.tts:
            self.tts.stop()
    
    def shutdown(self):
        """Shutdown TTS"""
        if self.tts:
            self.tts.shutdown()
            self.tts = None


class TTSInitListener(PythonJavaClass):
    """TTS initialization listener"""
    __javainterfaces__ = ['android/speech/tts/TextToSpeech$OnInitListener']
    
    @java_method('(I)V')
    def onInit(self, status):
        if status == TextToSpeech.SUCCESS:
            Logger.info("AndroidTTS: TTS initialization successful")
        else:
            Logger.error("AndroidTTS: TTS initialization failed")


class AndroidSTT:
    """Android Speech Recognition wrapper"""
    
    def __init__(self, callback=None):
        self.speech_recognizer = None
        self.callback = callback
        self.is_listening = False
        
        if platform == 'android':
            self.initialize()
    
    def initialize(self):
        """Initialize Android Speech Recognizer"""
        try:
            activity = PythonActivity.mActivity
            self.speech_recognizer = SpeechRecognizer.createSpeechRecognizer(activity)
            
            if self.speech_recognizer:
                listener = SpeechRecognitionListener(self.callback)
                self.speech_recognizer.setRecognitionListener(listener)
                Logger.info("AndroidSTT: Speech recognizer initialized")
            else:
                Logger.error("AndroidSTT: Failed to create speech recognizer")
                
        except Exception as e:
            Logger.error(f"AndroidSTT: Failed to initialize: {e}")
    
    def start_listening(self, language='en-US'):
        """Start speech recognition"""
        if not self.speech_recognizer or self.is_listening:
            return
        
        try:
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, 
                          RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, language)
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            
            self.speech_recognizer.startListening(intent)
            self.is_listening = True
            Logger.info("AndroidSTT: Started listening")
            
        except Exception as e:
            Logger.error(f"AndroidSTT: Failed to start listening: {e}")
            self.is_listening = False
    
    def stop_listening(self):
        """Stop speech recognition"""
        if self.speech_recognizer and self.is_listening:
            self.speech_recognizer.stopListening()
            self.is_listening = False
            Logger.info("AndroidSTT: Stopped listening")
    
    def destroy(self):
        """Destroy speech recognizer"""
        if self.speech_recognizer:
            self.speech_recognizer.destroy()
            self.speech_recognizer = None


class SpeechRecognitionListener(PythonJavaClass):
    """Speech recognition result listener"""
    __javainterfaces__ = ['android/speech/RecognitionListener']
    
    def __init__(self, callback=None):
        super().__init__()
        self.callback = callback
    
    @java_method('(I)V')
    def onReadyForSpeech(self, params):
        Logger.info("AndroidSTT: Ready for speech")
    
    @java_method('()V')
    def onBeginningOfSpeech(self):
        Logger.info("AndroidSTT: Beginning of speech")
    
    @java_method('(F)V') 
    def onRmsChanged(self, rmsdB):
        pass  # RMS changed
    
    @java_method('([B)V')
    def onBufferReceived(self, buffer):
        pass  # Buffer received
    
    @java_method('()V')
    def onEndOfSpeech(self):
        Logger.info("AndroidSTT: End of speech")
    
    @java_method('(I)V')
    def onError(self, error):
        error_messages = {
            1: "NETWORK_TIMEOUT",
            2: "NETWORK", 
            3: "AUDIO",
            4: "SERVER",
            5: "CLIENT",
            6: "SPEECH_TIMEOUT",
            7: "NO_MATCH",
            8: "RECOGNIZER_BUSY",
            9: "INSUFFICIENT_PERMISSIONS"
        }
        error_msg = error_messages.get(error, f"UNKNOWN_ERROR_{error}")
        Logger.error(f"AndroidSTT: Recognition error: {error_msg}")
        
        if self.callback:
            self.callback("")
    
    @java_method('(Landroid/os/Bundle;)V')
    def onResults(self, results):
        """Handle recognition results"""
        try:
            matches = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
            if matches and matches.size() > 0:
                recognized_text = matches.get(0)
                Logger.info(f"AndroidSTT: Recognized: {recognized_text}")
                
                if self.callback:
                    self.callback(recognized_text)
            else:
                Logger.warning("AndroidSTT: No recognition results")
                if self.callback:
                    self.callback("")
                    
        except Exception as e:
            Logger.error(f"AndroidSTT: Failed to process results: {e}")
            if self.callback:
                self.callback("")
    
    @java_method('(Landroid/os/Bundle;)V')
    def onPartialResults(self, partialResults):
        pass  # Partial results


# Desktop fallback classes
class DesktopTTS:
    """Desktop TTS fallback using pyttsx3"""
    
    def __init__(self):
        self.tts = None
        try:
            import pyttsx3
            self.tts = pyttsx3.init()
        except ImportError:
            Logger.warning("DesktopTTS: pyttsx3 not available")
    
    def speak(self, text, language='en'):
        """Speak text using desktop TTS"""
        if not self.tts:
            return
            
        try:
            # Set voice properties
            voices = self.tts.getProperty('voices')
            if language == 'en' and voices:
                # Try to find English voice
                for voice in voices:
                    if 'english' in voice.name.lower() or 'en' in voice.id.lower():
                        self.tts.setProperty('voice', voice.id)
                        break
            
            self.tts.say(text)
            self.tts.runAndWait()
            
        except Exception as e:
            Logger.error(f"DesktopTTS: Failed to speak: {e}")
    
    def stop(self):
        """Stop TTS"""
        if self.tts:
            self.tts.stop()


class DesktopSTT:
    """Desktop STT fallback using speech_recognition"""
    
    def __init__(self, callback=None):
        self.recognizer = None
        self.microphone = None
        self.callback = callback
        
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
        except ImportError:
            Logger.warning("DesktopSTT: speech_recognition not available")
    
    def start_listening(self, language='en-US'):
        """Start speech recognition"""
        if not self.recognizer or not self.microphone:
            return
        
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source, timeout=5)
            
            recognized_text = self.recognizer.recognize_google(audio, language=language)
            Logger.info(f"DesktopSTT: Recognized: {recognized_text}")
            
            if self.callback:
                self.callback(recognized_text)
                
        except Exception as e:
            Logger.error(f"DesktopSTT: Recognition failed: {e}")
            if self.callback:
                self.callback("")


# Factory functions
def create_tts():
    """Create appropriate TTS instance based on platform"""
    if platform == 'android':
        return AndroidTTS()
    else:
        return DesktopTTS()


def create_stt(callback=None):
    """Create appropriate STT instance based on platform"""
    if platform == 'android':
        return AndroidSTT(callback)
    else:
        return DesktopSTT(callback)