"""
Daily American Life - English Learning App
Kivy Android Version
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
from kivy.utils import platform
from kivy.logger import Logger

import json
import requests
import threading
import os
from datetime import datetime

# Import our custom speech module
from android_speech import create_tts, create_stt

# Request Android permissions if needed
if platform == 'android':
    from android.permissions import request_permissions, Permission


class SetupScreen(Screen):
    """Initial setup screen for level, topic, and voice selection"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'setup'
        
        # Main layout
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Title
        title = Label(
            text='🇺🇸 Daily American Life\n영어 듣기 연습 앱',
            text_size=(None, None),
            halign='center',
            font_size='20sp',
            size_hint_y=0.2
        )
        layout.add_widget(title)
        
        # Level selection
        level_layout = self.create_level_section()
        layout.add_widget(level_layout)
        
        # Topic selection
        topic_layout = self.create_topic_section()
        layout.add_widget(topic_layout)
        
        # Voice style selection
        voice_layout = self.create_voice_section()
        layout.add_widget(voice_layout)
        
        # Start button
        start_btn = Button(
            text='🚀 학습 시작하기',
            size_hint_y=0.15,
            font_size='18sp',
            background_color=(0.4, 0.5, 0.9, 1)
        )
        start_btn.bind(on_press=self.start_learning)
        layout.add_widget(start_btn)
        
        self.add_widget(layout)
        
        # Default values
        self.selected_level = 5
        self.selected_topic = 'daily-life'
        self.selected_voice = 'natural'
        self.selected_accent = 'us'
    
    def create_level_section(self):
        """Create level selection UI"""
        layout = BoxLayout(orientation='vertical', size_hint_y=0.25)
        
        label = Label(
            text='📊 영어 실력 레벨을 선택하세요 (1-10)',
            font_size='16sp',
            size_hint_y=0.3
        )
        layout.add_widget(label)
        
        # Level buttons grid
        grid = GridLayout(cols=5, spacing=5, size_hint_y=0.7)
        self.level_buttons = []
        
        levels = [
            (1, '입문'), (2, '기초'), (3, '초급'), (4, '초중급'), (5, '중급'),
            (6, '중상급'), (7, '상급'), (8, '고급'), (9, '전문가'), (10, '원어민')
        ]
        
        for level, desc in levels:
            btn = Button(
                text=f'{level}\n{desc}',
                font_size='12sp',
                background_color=(0.9, 0.9, 0.9, 1) if level != 5 else (0.4, 0.5, 0.9, 1)
            )
            btn.bind(on_press=lambda x, l=level: self.select_level(l))
            grid.add_widget(btn)
            self.level_buttons.append(btn)
        
        layout.add_widget(grid)
        return layout
    
    def create_topic_section(self):
        """Create topic selection UI"""
        layout = BoxLayout(orientation='vertical', size_hint_y=0.25)
        
        label = Label(
            text='📚 학습하고 싶은 주제를 선택하세요',
            font_size='16sp',
            size_hint_y=0.3
        )
        layout.add_widget(label)
        
        # Topic buttons grid
        grid = GridLayout(cols=2, spacing=5, size_hint_y=0.7)
        self.topic_buttons = []
        
        topics = [
            ('daily-life', '🏠 일상생활', '쇼핑, 카페, 병원, 은행'),
            ('business', '💼 비즈니스', '회의, 프레젠테이션'),
            ('travel', '✈️ 여행', '공항, 호텔, 관광지'),
            ('education', '🎓 교육', '학교, 도서관, 수업'),
            ('sports', '⚽ 스포츠', '운동, 경기, 피트니스'),
            ('culture', '🎭 문화', '영화, 음악, 전시회'),
            ('technology', '💻 기술', 'IT, 소셜미디어'),
            ('news', '📰 시사', '뉴스, 정치, 경제')
        ]
        
        for topic_id, title, desc in topics:
            btn = Button(
                text=f'{title}\n{desc}',
                font_size='11sp',
                background_color=(0.4, 0.5, 0.9, 1) if topic_id == 'daily-life' else (0.9, 0.9, 0.9, 1)
            )
            btn.bind(on_press=lambda x, t=topic_id: self.select_topic(t))
            grid.add_widget(btn)
            self.topic_buttons.append((btn, topic_id))
        
        layout.add_widget(grid)
        return layout
    
    def create_voice_section(self):
        """Create voice selection UI"""
        layout = BoxLayout(orientation='vertical', size_hint_y=0.25)
        
        label = Label(
            text='🎙️ 영어 음성 스타일을 선택하세요',
            font_size='16sp',
            size_hint_y=0.4
        )
        layout.add_widget(label)
        
        # Voice buttons
        grid = GridLayout(cols=2, spacing=5, size_hint_y=0.6)
        self.voice_buttons = []
        
        voices = [
            ('natural', '🎭 자연스러운 대화', '다양한 음성으로 현실감'),
            ('professional', '💼 비즈니스 스타일', '명확하고 차분한 음성'),
            ('friendly', '😊 친근한 스타일', '밝고 따뜻한 음성'),
            ('clear', '📢 또렷한 발음', '학습용 명확한 발음')
        ]
        
        for voice_id, title, desc in voices:
            btn = Button(
                text=f'{title}\n{desc}',
                font_size='11sp',
                background_color=(1, 0.4, 0.4, 1) if voice_id == 'natural' else (0.9, 0.9, 0.9, 1)
            )
            btn.bind(on_press=lambda x, v=voice_id: self.select_voice(v))
            grid.add_widget(btn)
            self.voice_buttons.append((btn, voice_id))
        
        layout.add_widget(grid)
        return layout
    
    def select_level(self, level):
        """Handle level selection"""
        self.selected_level = level
        for i, btn in enumerate(self.level_buttons):
            if i + 1 == level:
                btn.background_color = (0.4, 0.5, 0.9, 1)
            else:
                btn.background_color = (0.9, 0.9, 0.9, 1)
    
    def select_topic(self, topic):
        """Handle topic selection"""
        self.selected_topic = topic
        for btn, topic_id in self.topic_buttons:
            if topic_id == topic:
                btn.background_color = (0.4, 0.5, 0.9, 1)
            else:
                btn.background_color = (0.9, 0.9, 0.9, 1)
    
    def select_voice(self, voice):
        """Handle voice selection"""
        self.selected_voice = voice
        for btn, voice_id in self.voice_buttons:
            if voice_id == voice:
                btn.background_color = (1, 0.4, 0.4, 1)
            else:
                btn.background_color = (0.9, 0.9, 0.9, 1)
    
    def start_learning(self, instance):
        """Start the learning session"""
        app = App.get_running_app()
        
        # Pass settings to main screen
        main_screen = app.root.get_screen('main')
        main_screen.setup_learning(
            level=self.selected_level,
            topic=self.selected_topic,
            voice=self.selected_voice,
            accent=self.selected_accent
        )
        
        # Switch to main screen
        app.root.current = 'main'


class MainScreen(Screen):
    """Main learning screen"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'main'
        
        # Initialize variables
        self.current_dialogue = None
        self.level = 5
        self.topic = 'daily-life'
        self.voice_style = 'natural'
        self.accent = 'us'
        
        # OpenAI API Key from environment variable
        self.api_key = os.getenv('OPENAI_API_KEY', '')
        
        self.create_ui()
        self.setup_tts_stt()
        
    def create_ui(self):
        """Create the main UI layout"""
        # Main scroll view
        scroll = ScrollView()
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10, size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))
        
        # Header
        header = self.create_header()
        layout.add_widget(header)
        
        # Topic display
        self.topic_label = Label(
            text='주제가 여기에 나타납니다',
            font_size='18sp',
            text_size=(None, None),
            halign='center',
            size_hint_y=None,
            height='60dp'
        )
        layout.add_widget(self.topic_label)
        
        # Dialogue section
        dialogue_section = self.create_dialogue_section()
        layout.add_widget(dialogue_section)
        
        # Key point section
        key_point_section = self.create_key_point_section()
        layout.add_widget(key_point_section)
        
        # Practice section
        practice_section = self.create_practice_section()
        layout.add_widget(practice_section)
        
        # Next dialogue button
        next_btn = Button(
            text='➡️ 다음 대화로 이동',
            size_hint_y=None,
            height='60dp',
            font_size='16sp',
            background_color=(0.1, 0.6, 1, 1)
        )
        next_btn.bind(on_press=self.generate_new_dialogue)
        layout.add_widget(next_btn)
        
        # Feedback section (initially hidden)
        self.feedback_section = self.create_feedback_section()
        layout.add_widget(self.feedback_section)
        
        scroll.add_widget(layout)
        self.add_widget(scroll)
        
        # Loading popup
        self.loading_popup = None
        
    def create_header(self):
        """Create header with title and progress button"""
        layout = BoxLayout(orientation='horizontal', size_hint_y=None, height='80dp')
        
        title_layout = BoxLayout(orientation='vertical')
        title = Label(
            text='🇺🇸 Daily American Life',
            font_size='20sp',
            bold=True
        )
        subtitle = Label(
            text='영어 듣기 연습 앱',
            font_size='14sp'
        )
        title_layout.add_widget(title)
        title_layout.add_widget(subtitle)
        
        progress_btn = Button(
            text='진도 보기',
            size_hint_x=0.3,
            background_color=(0.4, 0.4, 0.4, 1)
        )
        progress_btn.bind(on_press=self.show_progress)
        
        layout.add_widget(title_layout)
        layout.add_widget(progress_btn)
        
        return layout
    
    def create_dialogue_section(self):
        """Create dialogue display section"""
        layout = BoxLayout(orientation='vertical', size_hint_y=None, height='300dp', spacing=10)
        
        # English dialogue
        english_layout = BoxLayout(orientation='vertical', size_hint_y=0.5)
        english_title = Label(text='🎧 영어 대화', font_size='16sp', size_hint_y=0.2)
        
        self.english_text = Label(
            text='영어 대화가 여기에 나타납니다',
            text_size=(None, None),
            halign='left',
            valign='top',
            font_size='14sp'
        )
        
        english_btn = Button(
            text='🔊 영어 듣기',
            size_hint_y=0.2,
            background_color=(0.3, 0.7, 0.3, 1)
        )
        english_btn.bind(on_press=self.play_english)
        
        english_layout.add_widget(english_title)
        english_layout.add_widget(self.english_text)
        english_layout.add_widget(english_btn)
        
        # Korean translation
        korean_layout = BoxLayout(orientation='vertical', size_hint_y=0.5)
        korean_title = Label(text='🌐 한국어 번역', font_size='16sp', size_hint_y=0.2)
        
        self.korean_text = Label(
            text='한국어 번역이 여기에 나타납니다',
            text_size=(None, None),
            halign='left',
            valign='top',
            font_size='14sp'
        )
        
        korean_btn = Button(
            text='🔊 한국어 듣기',
            size_hint_y=0.2,
            background_color=(1, 0.6, 0.2, 1)
        )
        korean_btn.bind(on_press=self.play_korean)
        
        korean_layout.add_widget(korean_title)
        korean_layout.add_widget(self.korean_text)
        korean_layout.add_widget(korean_btn)
        
        layout.add_widget(english_layout)
        layout.add_widget(korean_layout)
        
        return layout
    
    def create_key_point_section(self):
        """Create key point display section"""
        layout = BoxLayout(orientation='vertical', size_hint_y=None, height='100dp')
        
        title = Label(
            text='💡 핵심 포인트',
            font_size='16sp',
            size_hint_y=0.3
        )
        
        self.key_point_text = Label(
            text='핵심 포인트가 여기에 나타납니다',
            text_size=(None, None),
            halign='left',
            valign='top',
            font_size='14sp'
        )
        
        layout.add_widget(title)
        layout.add_widget(self.key_point_text)
        
        return layout
    
    def create_practice_section(self):
        """Create pronunciation practice section"""
        layout = BoxLayout(orientation='vertical', size_hint_y=None, height='200dp', spacing=5)
        
        title = Label(
            text='🎤 발음 연습',
            font_size='16sp',
            size_hint_y=0.2
        )
        
        self.key_sentence_label = Label(
            text='연습할 문장이 여기에 나타납니다',
            text_size=(None, None),
            halign='center',
            font_size='16sp',
            bold=True,
            size_hint_y=0.3
        )
        
        button_layout = BoxLayout(orientation='horizontal', size_hint_y=0.3, spacing=10)
        
        self.record_btn = Button(
            text='🎙️ 말하기 시작',
            background_color=(0.9, 0.1, 0.1, 1)
        )
        self.record_btn.bind(on_press=self.start_recording)
        
        listen_btn = Button(
            text='🔊 문장 듣기',
            background_color=(0.3, 0.7, 0.3, 1)
        )
        listen_btn.bind(on_press=self.play_key_sentence)
        
        button_layout.add_widget(self.record_btn)
        button_layout.add_widget(listen_btn)
        
        self.listening_status = Label(
            text='',
            font_size='14sp',
            size_hint_y=0.2
        )
        
        layout.add_widget(title)
        layout.add_widget(self.key_sentence_label)
        layout.add_widget(button_layout)
        layout.add_widget(self.listening_status)
        
        return layout
    
    def create_feedback_section(self):
        """Create feedback display section"""
        layout = BoxLayout(orientation='vertical', size_hint_y=None, height='0dp', spacing=10)
        
        # Score display
        self.score_label = Label(
            text='0/100',
            font_size='30sp',
            bold=True
        )
        
        # Feedback content
        feedback_layout = BoxLayout(orientation='horizontal', spacing=10)
        
        strengths_layout = BoxLayout(orientation='vertical')
        strengths_title = Label(text='✅ 잘한 점', font_size='14sp', size_hint_y=0.2)
        self.strengths_text = Label(
            text='',
            text_size=(None, None),
            halign='left',
            valign='top',
            font_size='12sp'
        )
        strengths_layout.add_widget(strengths_title)
        strengths_layout.add_widget(self.strengths_text)
        
        improvements_layout = BoxLayout(orientation='vertical')
        improvements_title = Label(text='📈 개선할 점', font_size='14sp', size_hint_y=0.2)
        self.improvements_text = Label(
            text='',
            text_size=(None, None),
            halign='left',
            valign='top',
            font_size='12sp'
        )
        improvements_layout.add_widget(improvements_title)
        improvements_layout.add_widget(self.improvements_text)
        
        feedback_layout.add_widget(strengths_layout)
        feedback_layout.add_widget(improvements_layout)
        
        # Action buttons
        action_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height='50dp', spacing=10)
        
        repeat_btn = Button(
            text='🔄 다시 하기',
            background_color=(0.7, 0.7, 0.7, 1)
        )
        repeat_btn.bind(on_press=self.repeat_dialogue)
        
        next_btn = Button(
            text='➡️ 다음 대화',
            background_color=(0.1, 0.6, 1, 1)
        )
        next_btn.bind(on_press=self.generate_new_dialogue)
        
        action_layout.add_widget(repeat_btn)
        action_layout.add_widget(next_btn)
        
        layout.add_widget(self.score_label)
        layout.add_widget(feedback_layout)
        layout.add_widget(action_layout)
        
        return layout
    
    def setup_learning(self, level, topic, voice, accent):
        """Setup learning parameters"""
        self.level = level
        self.topic = topic
        self.voice_style = voice
        self.accent = accent
        
        # Generate first dialogue
        Clock.schedule_once(lambda dt: self.generate_new_dialogue(None), 1)
    
    def setup_tts_stt(self):
        """Setup Text-to-Speech and Speech-to-Text"""
        if platform == 'android':
            # Request permissions
            request_permissions([
                Permission.RECORD_AUDIO,
                Permission.INTERNET
            ])
        
        # Create TTS and STT instances using factory functions
        self.tts_engine = create_tts()
        self.stt_engine = create_stt(callback=self._on_speech_result)
        
        Logger.info("TTS/STT setup completed")
    
    def generate_new_dialogue(self, instance):
        """Generate new dialogue using OpenAI API"""
        self.show_loading("새로운 대화를 생성 중...")
        
        # Run API call in thread to avoid blocking UI
        threading.Thread(target=self._generate_dialogue_thread, daemon=True).start()
    
    def _generate_dialogue_thread(self):
        """Thread function for dialogue generation"""
        try:
            dialogue = self.call_openai_api()
            Clock.schedule_once(lambda dt: self._display_new_dialogue(dialogue), 0)
        except Exception as e:
            Logger.error(f"Dialogue generation failed: {e}")
            Clock.schedule_once(lambda dt: self._display_fallback_dialogue(), 0)
    
    def call_openai_api(self):
        """Call OpenAI API to generate dialogue"""
        if not self.api_key:
            Logger.warning("OpenAI API key not found in environment variables")
            return None
            
        prompt = self.create_dialogue_prompt()
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        data = {
            'model': 'gpt-4',
            'messages': [{
                'role': 'user',
                'content': prompt
            }],
            'max_tokens': 1000,
            'temperature': 0.7
        }
        
        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # Parse JSON response
            try:
                # Remove code blocks if present
                clean_content = content.replace('```json\n', '').replace('\n```', '').strip()
                return json.loads(clean_content)
            except json.JSONDecodeError as e:
                Logger.error(f"JSON parsing failed: {e}")
                return None
        else:
            Logger.error(f"OpenAI API call failed: {response.status_code}")
            return None
    
    def create_dialogue_prompt(self):
        """Create prompt for OpenAI API"""
        topic_descriptions = {
            'daily-life': '일상생활 (쇼핑, 카페, 병원, 은행 등)',
            'business': '비즈니스 (회의, 프레젠테이션, 네트워킹)',
            'travel': '여행 (공항, 호텔, 관광지, 교통)',
            'education': '교육 (학교, 도서관, 수업, 시험)',
            'sports': '스포츠 (운동, 경기, 피트니스)',
            'culture': '문화 (영화, 음악, 전시회, 공연)',
            'technology': '기술 (IT, 소셜미디어, 앱 사용)',
            'news': '시사 (뉴스, 정치, 경제, 사회)'
        }
        
        topic_desc = topic_descriptions.get(self.topic, '일상생활')
        
        return f"""Create a realistic English dialogue for American daily life situations.

Topic: {topic_desc}
Difficulty Level: {self.level}/10
Target: 45-year-old Korean male preparing for US immigration

Requirements:
- Create a natural conversation between 2 people (A and B)
- 2-4 turns each, realistic American expressions
- Include cultural context that's helpful for immigrants
- Level {self.level} appropriate vocabulary and grammar:
  * Levels 1-3: Basic vocabulary, simple present/past, short sentences
  * Levels 4-6: Intermediate vocabulary, compound sentences, various tenses
  * Levels 7-8: Advanced vocabulary, complex sentences, idioms
  * Levels 9-10: Native-level expressions, cultural nuances, sophisticated language

Please provide your response in this exact JSON format:
{{
    "topic": "Brief topic description",
    "englishDialogue": "A: Hello! How can I help you today?\\nB: Hi, I'd like to...",
    "koreanTranslation": "A: 안녕하세요! 오늘 어떻게 도와드릴까요?\\nB: 안녕하세요, 저는...",
    "keyPoint": "Important cultural or linguistic point explained in Korean",
    "keySentence": "One important sentence from the dialogue for pronunciation practice"
}}

Make sure the dialogue is 2-4 turns and appropriate for level {self.level}/10."""
    
    def _display_new_dialogue(self, dialogue):
        """Display new dialogue on UI thread"""
        self.hide_loading()
        
        if dialogue:
            self.current_dialogue = dialogue
            self.display_dialogue(dialogue)
        else:
            self._display_fallback_dialogue()
    
    def _display_fallback_dialogue(self):
        """Display fallback dialogue"""
        self.hide_loading()
        
        fallback = {
            "topic": "Ordering Coffee",
            "englishDialogue": "A: Hi! What can I get for you today?\nB: I'd like a medium coffee, please.\nA: Would you like cream or sugar?\nB: Just cream, please.",
            "koreanTranslation": "A: 안녕하세요! 오늘 무엇을 드릴까요?\nB: 미디움 커피 하나 주세요.\nA: 크림이나 설탕 넣어드릴까요?\nB: 크림만 주세요.",
            "keyPoint": "미국에서 커피를 주문할 때는 크기(small, medium, large)를 먼저 말하는 것이 일반적입니다.",
            "keySentence": "I'd like a medium coffee, please."
        }
        
        self.current_dialogue = fallback
        self.display_dialogue(fallback)
    
    def display_dialogue(self, dialogue):
        """Display dialogue in UI"""
        self.topic_label.text = dialogue['topic']
        self.english_text.text = dialogue['englishDialogue']
        self.korean_text.text = dialogue['koreanTranslation']
        self.key_point_text.text = dialogue['keyPoint']
        self.key_sentence_label.text = dialogue['keySentence']
        
        # Reset feedback section
        self.feedback_section.height = '0dp'
        self.listening_status.text = ''
    
    def play_english(self, instance):
        """Play English dialogue"""
        if self.current_dialogue:
            text = self.current_dialogue['englishDialogue'].replace('A: ', '').replace('B: ', '. ')
            self.speak_text(text, 'en')
    
    def play_korean(self, instance):
        """Play Korean translation"""
        if self.current_dialogue:
            text = self.current_dialogue['koreanTranslation'].replace('A: ', '').replace('B: ', '. ')
            self.speak_text(text, 'ko')
    
    def play_key_sentence(self, instance):
        """Play key sentence"""
        if self.current_dialogue:
            self.speak_text(self.current_dialogue['keySentence'], 'en')
    
    def speak_text(self, text, language):
        """Speak text using TTS"""
        if not self.tts_engine or not text:
            return
            
        try:
            self.tts_engine.speak(text, language)
        except Exception as e:
            Logger.error(f"TTS failed: {e}")
    
    def start_recording(self, instance):
        """Start speech recognition"""
        if not self.current_dialogue or not self.stt_engine:
            return
            
        self.listening_status.text = '🎙️ 듣고 있어요... 지금 말해주세요!'
        self.record_btn.text = '⏹️ 중지'
        self.record_btn.disabled = True
        
        # Start listening
        self.stt_engine.start_listening('en-US')
        
        # Set timeout to stop listening after 10 seconds
        Clock.schedule_once(self._stop_recording_timeout, 10)
    
    def _stop_recording_timeout(self, dt):
        """Stop recording after timeout"""
        if self.stt_engine:
            self.stt_engine.stop_listening()
        
        self.listening_status.text = ''
        self.record_btn.text = '🎙️ 말하기 시작'
        self.record_btn.disabled = False
    
    def _on_speech_result(self, recognized_text):
        """Callback for speech recognition result"""
        Clock.schedule_once(lambda dt: self._process_speech_result(recognized_text), 0)
    
    def _process_speech_result(self, recognized_text):
        """Process speech recognition result"""
        self.listening_status.text = ''
        self.record_btn.text = '🎙️ 말하기 시작'
        self.record_btn.disabled = False
        
        if recognized_text:
            score = self.calculate_score(recognized_text)
            feedback = self.generate_feedback(recognized_text, score)
            self.display_feedback(feedback, score)
        else:
            self.listening_status.text = '음성을 인식할 수 없었습니다. 다시 시도해주세요.'
    
    def calculate_score(self, recognized_text):
        """Calculate pronunciation score"""
        if not self.current_dialogue:
            return 50
            
        key_sentence = self.current_dialogue['keySentence'].lower()
        recognized_text = recognized_text.lower()
        
        # Simple scoring based on word similarity
        key_words = key_sentence.split()
        recognized_words = recognized_text.split()
        
        matches = 0
        for word in key_words:
            if word in recognized_words:
                matches += 1
        
        if len(key_words) > 0:
            score = int((matches / len(key_words)) * 100)
            return min(max(score, 20), 100)  # Keep between 20-100
        
        return 50
    
    def generate_feedback(self, recognized_text, score):
        """Generate feedback based on score"""
        if score >= 90:
            strengths = "완벽한 발음입니다! 모든 단어가 명확하게 발음되었습니다."
            improvements = "이 수준을 유지하시면 됩니다. 다음 레벨에 도전해보세요!"
        elif score >= 70:
            strengths = "좋은 발음입니다! 대부분의 단어가 정확하게 발음되었습니다."
            improvements = "몇 개의 단어 발음을 더 연습하면 완벽해질 것 같습니다."
        elif score >= 50:
            strengths = "기본적인 발음이 좋습니다."
            improvements = "단어의 강세와 연결음을 더 연습해보세요."
        else:
            strengths = "발음 연습을 계속하고 계시는 것이 좋습니다."
            improvements = "천천히 각 단어를 명확하게 발음하는 연습을 해보세요."
        
        return {"strengths": strengths, "improvements": improvements}
    
    def display_feedback(self, feedback, score):
        """Display feedback in UI"""
        self.score_label.text = f"{score}/100"
        self.strengths_text.text = feedback["strengths"]
        self.improvements_text.text = feedback["improvements"]
        
        # Show feedback section
        self.feedback_section.height = '300dp'
    
    def repeat_dialogue(self, instance):
        """Repeat current dialogue"""
        if self.current_dialogue:
            self.display_dialogue(self.current_dialogue)
    
    def show_progress(self, instance):
        """Show progress popup"""
        content = BoxLayout(orientation='vertical', spacing=10)
        content.add_widget(Label(text='학습 진도', font_size='18sp', size_hint_y=0.2))
        content.add_widget(Label(text='총 학습 세션: 0', size_hint_y=0.2))
        content.add_widget(Label(text='평균 점수: 0%', size_hint_y=0.2))
        content.add_widget(Label(text=f'현재 레벨: {self.level}/10', size_hint_y=0.2))
        
        close_btn = Button(text='닫기', size_hint_y=0.2)
        content.add_widget(close_btn)
        
        popup = Popup(
            title='학습 진도',
            content=content,
            size_hint=(0.8, 0.6)
        )
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def show_loading(self, message):
        """Show loading popup"""
        content = BoxLayout(orientation='vertical', spacing=10)
        content.add_widget(Label(text=message, font_size='16sp'))
        
        self.loading_popup = Popup(
            title='로딩 중...',
            content=content,
            size_hint=(0.7, 0.3),
            auto_dismiss=False
        )
        self.loading_popup.open()
    
    def hide_loading(self):
        """Hide loading popup"""
        if self.loading_popup:
            self.loading_popup.dismiss()
            self.loading_popup = None


class EnglishLearningApp(App):
    """Main application class"""
    
    def build(self):
        # Create screen manager
        sm = ScreenManager()
        
        # Add screens
        setup_screen = SetupScreen()
        main_screen = MainScreen()
        
        sm.add_widget(setup_screen)
        sm.add_widget(main_screen)
        
        # Start with setup screen
        sm.current = 'setup'
        
        return sm


if __name__ == '__main__':
    EnglishLearningApp().run()