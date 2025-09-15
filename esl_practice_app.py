import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.slider import Slider
from kivy.clock import Clock
import json
import os
import random
from datetime import datetime

# Try to import TTS libraries
try:
    import pyttsx3
    DESKTOP_TTS_AVAILABLE = True
except ImportError:
    DESKTOP_TTS_AVAILABLE = False

try:
    from plyer import tts
    ANDROID_TTS_AVAILABLE = True
except ImportError:
    ANDROID_TTS_AVAILABLE = False

class TTSManager:
    """Cross-platform Text-to-Speech manager"""
    def __init__(self):
        self.desktop_engine = None
        self.speed = 120
        self.is_android = self.detect_android()
        self.use_espeak = False
        
        if not self.is_android:
            # Try pyttsx3 first
            if DESKTOP_TTS_AVAILABLE:
                try:
                    self.desktop_engine = pyttsx3.init()
                    self.desktop_engine.setProperty('rate', self.speed)
                    print("pyttsx3 TTS initialized successfully")
                except Exception as e:
                    print(f"pyttsx3 failed: {e}, trying espeak...")
                    self.desktop_engine = None
                    self.use_espeak = True
            else:
                # Fall back to espeak if pyttsx3 not available
                self.use_espeak = True
                print("Using espeak TTS fallback")
    
    def detect_android(self):
        """Detect if running on Android"""
        try:
            from jnius import autoclass
            return True
        except ImportError:
            return False
    
    def speak(self, text):
        """Speak text using appropriate TTS engine"""
        try:
            if self.is_android and ANDROID_TTS_AVAILABLE:
                # Use Android TTS
                tts.speak(text)
            elif self.desktop_engine:
                # Use desktop TTS (pyttsx3)
                self.desktop_engine.say(text)
                self.desktop_engine.runAndWait()
            elif self.use_espeak:
                # Use espeak as fallback
                import subprocess
                speed_param = max(80, min(200, self.speed))  # Clamp speed
                cmd = ['espeak', text, '-s', str(speed_param)]
                subprocess.run(cmd, capture_output=True)
                print(f"Spoke with espeak: {text}")
            else:
                print(f"TTS not available. Would speak: {text}")
        except Exception as e:
            print(f"TTS error: {e}")
            # Try espeak as last resort
            try:
                import subprocess
                subprocess.run(['espeak', text, '-s', '120'], capture_output=True)
                print(f"Emergency espeak: {text}")
            except:
                print(f"All TTS methods failed for: {text}")
    
    def set_speed(self, speed):
        """Set speech speed"""
        self.speed = speed
        if self.desktop_engine:
            try:
                self.desktop_engine.setProperty('rate', speed)
            except:
                pass
    
    def set_volume(self, volume):
        """Set speech volume (0.0 to 1.0)"""
        if self.desktop_engine:
            try:
                self.desktop_engine.setProperty('volume', volume)
            except:
                pass

class ProgressTracker:
    """Track learning progress and statistics"""
    def __init__(self):
        self.progress_file = "progress.json"
        self.stats = self.load_progress()
    
    def load_progress(self):
        """Load progress from file"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            "sessions": [],
            "word_stats": {},  # word -> {"attempts": int, "correct": int}
            "daily_stats": {}  # date -> {"words_practiced": int, "accuracy": float}
        }
    
    def save_progress(self):
        """Save progress to file"""
        try:
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def record_attempt(self, word, correct):
        """Record a spelling attempt"""
        word = word.lower()
        if word not in self.stats["word_stats"]:
            self.stats["word_stats"][word] = {"attempts": 0, "correct": 0}
        
        self.stats["word_stats"][word]["attempts"] += 1
        if correct:
            self.stats["word_stats"][word]["correct"] += 1
        
        # Update daily stats
        today = datetime.now().strftime("%Y-%m-%d")
        if today not in self.stats["daily_stats"]:
            self.stats["daily_stats"][today] = {"words_practiced": 0, "total_attempts": 0, "correct_attempts": 0}
        
        self.stats["daily_stats"][today]["words_practiced"] += 1
        self.stats["daily_stats"][today]["total_attempts"] += 1
        if correct:
            self.stats["daily_stats"][today]["correct_attempts"] += 1
        
        self.save_progress()
    
    def get_word_accuracy(self, word):
        """Get accuracy for a specific word"""
        word = word.lower()
        if word not in self.stats["word_stats"]:
            return 0
        stats = self.stats["word_stats"][word]
        if stats["attempts"] == 0:
            return 0
        return (stats["correct"] / stats["attempts"]) * 100
    
    def get_overall_accuracy(self):
        """Get overall accuracy percentage"""
        total_attempts = sum(stats["attempts"] for stats in self.stats["word_stats"].values())
        total_correct = sum(stats["correct"] for stats in self.stats["word_stats"].values())
        if total_attempts == 0:
            return 0
        return (total_correct / total_attempts) * 100
    
    def get_difficult_words(self, limit=5):
        """Get words with lowest accuracy"""
        word_accuracies = []
        for word, stats in self.stats["word_stats"].items():
            if stats["attempts"] >= 2:  # Only consider words attempted at least twice
                accuracy = (stats["correct"] / stats["attempts"]) * 100
                word_accuracies.append((word, accuracy, stats["attempts"]))
        
        word_accuracies.sort(key=lambda x: x[1])  # Sort by accuracy
        return word_accuracies[:limit]

class WordListManager:
    """Manages word lists with persistent storage"""
    def __init__(self):
        self.data_file = "word_lists.json"
        self.word_lists = self.load_word_lists()
    
    def load_word_lists(self):
        """Load word lists from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        # Default word lists if file doesn't exist
        return {
            "Basic Words": ["apple", "banana", "elephant", "giraffe", "umbrella"],
            "Colors": ["red", "blue", "green", "yellow", "purple", "orange"],
            "Family": ["mother", "father", "sister", "brother", "grandmother", "grandfather"]
        }
    
    def save_word_lists(self):
        """Save word lists to file"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.word_lists, f, indent=2, ensure_ascii=False)
            return True
        except:
            return False
    
    def add_word_list(self, name, words):
        """Add a new word list"""
        self.word_lists[name] = words
        return self.save_word_lists()
    
    def delete_word_list(self, name):
        """Delete a word list"""
        if name in self.word_lists:
            del self.word_lists[name]
            return self.save_word_lists()
        return False
    
    def get_word_lists(self):
        """Get all word list names"""
        return list(self.word_lists.keys())
    
    def get_words(self, list_name):
        """Get words from a specific list"""
        return self.word_lists.get(list_name, [])

class ManageWordsScreen(Screen):
    """Screen for managing word lists"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.word_manager = WordListManager()
        self.build_ui()
    
    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        
        # Title
        title = Label(text='Manage Word Lists', font_size=36, size_hint_y=None, height=60)
        main_layout.add_widget(title)
        
        # Word lists display
        self.lists_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        self.lists_layout.bind(minimum_height=self.lists_layout.setter('height'))
        
        scroll = ScrollView()
        scroll.add_widget(self.lists_layout)
        main_layout.add_widget(scroll)
        
        # Add new list section
        add_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        self.new_list_name = TextInput(
            hint_text='New list name...', 
            font_size=20,
            focus=True,  # Auto-focus to trigger keyboard
            input_type='text',  # Specify text input type for Android
            keyboard_suggestions=True  # Enable word suggestions
        )
        add_layout.add_widget(self.new_list_name)
        
        add_btn = Button(text='Add List', font_size=20, size_hint_x=None, width=150)
        add_btn.bind(on_press=self.add_new_list)
        add_layout.add_widget(add_btn)
        
        main_layout.add_widget(add_layout)
        
        # Back button
        back_btn = Button(text='🔙 Back to Practice', font_size=24, size_hint_y=None, height=60)
        back_btn.bind(on_press=self.go_back)
        main_layout.add_widget(back_btn)
        
        self.add_widget(main_layout)
        self.refresh_lists()
    
    def refresh_lists(self):
        """Refresh the display of word lists"""
        self.lists_layout.clear_widgets()
        
        for list_name in self.word_manager.get_word_lists():
            list_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=10)
            
            # List name and word count
            words = self.word_manager.get_words(list_name)
            list_label = Label(
                text=f'{list_name} ({len(words)} words)', 
                font_size=20, 
                text_size=(None, None)
            )
            list_layout.add_widget(list_label)
            
            # Edit button
            edit_btn = Button(text='✏️ Edit', font_size=18, size_hint_x=None, width=100)
            edit_btn.bind(on_press=lambda x, name=list_name: self.edit_list(name))
            list_layout.add_widget(edit_btn)
            
            # Delete button (only for custom lists)
            if list_name not in ["Basic Words", "Colors", "Family"]:
                delete_btn = Button(text='🗑️ Delete', font_size=18, size_hint_x=None, width=100)
                delete_btn.bind(on_press=lambda x, name=list_name: self.delete_list(name))
                list_layout.add_widget(delete_btn)
            
            self.lists_layout.add_widget(list_layout)
    
    def add_new_list(self, instance):
        """Add a new empty word list"""
        name = self.new_list_name.text.strip()
        if name and name not in self.word_manager.get_word_lists():
            self.word_manager.add_word_list(name, [])
            self.new_list_name.text = ''
            self.refresh_lists()
            self.edit_list(name)
    
    def edit_list(self, list_name):
        """Open popup to edit word list"""
        popup_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = Label(text=f'Edit: {list_name}', font_size=24, size_hint_y=None, height=40)
        popup_layout.add_widget(title)
        
        # Words text area
        current_words = self.word_manager.get_words(list_name)
        words_text = TextInput(
            text='\n'.join(current_words),
            multiline=True,
            hint_text='Enter words, one per line...',
            font_size=18,
            focus=True,  # Auto-focus to trigger keyboard
            input_type='text',  # Specify text input type for Android
            keyboard_suggestions=True,  # Enable word suggestions
            auto_indent=True  # Better multiline editing
        )
        popup_layout.add_widget(words_text)
        
        # Instructions
        instructions = Label(
            text='Enter one word per line. Words will be saved automatically.',
            font_size=14,
            size_hint_y=None,
            height=30
        )
        popup_layout.add_widget(instructions)
        
        # Buttons
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        save_btn = Button(text='💾 Save', font_size=20)
        cancel_btn = Button(text='❌ Cancel', font_size=20)
        
        btn_layout.add_widget(save_btn)
        btn_layout.add_widget(cancel_btn)
        popup_layout.add_widget(btn_layout)
        
        popup = Popup(title='Edit Word List', content=popup_layout, size_hint=(0.9, 0.8))
        
        def save_words(instance):
            words = [word.strip().lower() for word in words_text.text.split('\n') if word.strip()]
            self.word_manager.add_word_list(list_name, words)
            self.refresh_lists()
            popup.dismiss()
        
        save_btn.bind(on_press=save_words)
        cancel_btn.bind(on_press=popup.dismiss)
        
        popup.open()
    
    def delete_list(self, list_name):
        """Delete a word list with confirmation"""
        popup_layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        msg = Label(text=f'Delete "{list_name}"?\nThis cannot be undone.', font_size=20)
        popup_layout.add_widget(msg)
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=20)
        yes_btn = Button(text='✅ Yes, Delete', font_size=18)
        no_btn = Button(text='❌ Cancel', font_size=18)
        
        btn_layout.add_widget(yes_btn)
        btn_layout.add_widget(no_btn)
        popup_layout.add_widget(btn_layout)
        
        popup = Popup(title='Confirm Delete', content=popup_layout, size_hint=(0.7, 0.4))
        
        def confirm_delete(instance):
            self.word_manager.delete_word_list(list_name)
            self.refresh_lists()
            popup.dismiss()
        
        yes_btn.bind(on_press=confirm_delete)
        no_btn.bind(on_press=popup.dismiss)
        
        popup.open()
    
    def go_back(self, instance):
        """Return to practice screen"""
        self.manager.current = 'practice'

class PracticeScreen(Screen):
    """Main practice screen"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.word_manager = WordListManager()
        self.tts_manager = TTSManager()
        self.progress_tracker = ProgressTracker()
        
        self.current_list = "Basic Words"
        self.words = self.word_manager.get_words(self.current_list)
        self.original_words = self.words.copy()  # Keep original order
        self.index = 0
        self.practice_mode = "listen"  # "listen" or "spell"
        
        # Auto-play settings
        self.auto_play_active = False
        self.auto_play_paused = False
        self.auto_play_interval = 3.0  # seconds between words
        self.auto_play_event = None
        
        # Volume settings
        self.volume = 1.0
        self.muted = False
        
        self.build_ui()
    
    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Title and word list selector
        header_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=10)
        
        title = Label(text='ESL Spelling Practice', font_size=28, size_hint_x=0.4)
        header_layout.add_widget(title)
        
        manage_btn = Button(text='⚙️ Manage', font_size=16, size_hint_x=0.2)
        manage_btn.bind(on_press=self.go_to_manage)
        header_layout.add_widget(manage_btn)
        
        stats_btn = Button(text='📊 Stats', font_size=16, size_hint_x=0.2)
        stats_btn.bind(on_press=self.show_stats)
        header_layout.add_widget(stats_btn)
        
        show_words_btn = Button(text='📝 Show All', font_size=16, size_hint_x=0.2)
        show_words_btn.bind(on_press=self.show_all_words)
        header_layout.add_widget(show_words_btn)
        
        main_layout.add_widget(header_layout)
        
        # Word list selector
        list_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        list_label = Label(text='Word List:', font_size=20, size_hint_x=None, width=120)
        list_layout.add_widget(list_label)
        
        # Create list selector buttons
        self.list_buttons_layout = BoxLayout(orientation='horizontal', spacing=5)
        list_layout.add_widget(self.list_buttons_layout)
        
        main_layout.add_widget(list_layout)
        
        # Mode selector
        mode_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        self.listen_btn = Button(text='🎧 Listen Mode', font_size=18)
        self.listen_btn.bind(on_press=lambda x: self.set_mode("listen"))
        mode_layout.add_widget(self.listen_btn)
        
        self.spell_btn = Button(text='✏️ Spelling Mode', font_size=18)
        self.spell_btn.bind(on_press=lambda x: self.set_mode("spell"))
        mode_layout.add_widget(self.spell_btn)
        
        main_layout.add_widget(mode_layout)
        
        # Auto-play controls
        autoplay_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        # Play/Pause button
        self.play_pause_btn = Button(text='▶️ Play', font_size=16, size_hint_x=0.15)
        self.play_pause_btn.bind(on_press=self.toggle_play_pause)
        autoplay_layout.add_widget(self.play_pause_btn)
        
        # Stop button
        self.stop_btn = Button(text='⏹️ Stop', font_size=16, size_hint_x=0.15)
        self.stop_btn.bind(on_press=self.stop_autoplay)
        autoplay_layout.add_widget(self.stop_btn)
        
        interval_label = Label(text='Interval:', font_size=16, size_hint_x=None, width=80)
        autoplay_layout.add_widget(interval_label)
        
        self.interval_slider = Slider(min=1, max=20, value=3, step=0.5, size_hint_x=0.4)
        self.interval_slider.bind(value=self.on_interval_change)
        autoplay_layout.add_widget(self.interval_slider)
        
        self.interval_label = Label(text='3.0s', font_size=16, size_hint_x=None, width=60)
        autoplay_layout.add_widget(self.interval_label)
        
        shuffle_btn = Button(text='🔀 Shuffle', font_size=16, size_hint_x=0.15)
        shuffle_btn.bind(on_press=self.shuffle_words)
        autoplay_layout.add_widget(shuffle_btn)
        
        main_layout.add_widget(autoplay_layout)
        
        # TTS Speed and Volume Control
        audio_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40, spacing=10)
        
        speed_label = Label(text='Speed:', font_size=16, size_hint_x=None, width=60)
        audio_layout.add_widget(speed_label)
        
        self.speed_slider = Slider(min=80, max=200, value=120, step=10, size_hint_x=0.25)
        self.speed_slider.bind(value=self.on_speed_change)
        audio_layout.add_widget(self.speed_slider)
        
        self.speed_value_label = Label(text='120', font_size=16, size_hint_x=None, width=40)
        audio_layout.add_widget(self.speed_value_label)
        
        volume_label = Label(text='Vol:', font_size=16, size_hint_x=None, width=40)
        audio_layout.add_widget(volume_label)
        
        self.volume_slider = Slider(min=0, max=1, value=1, step=0.1, size_hint_x=0.25)
        self.volume_slider.bind(value=self.on_volume_change)
        audio_layout.add_widget(self.volume_slider)
        
        self.mute_btn = Button(text='🔊', font_size=16, size_hint_x=None, width=60)
        self.mute_btn.bind(on_press=self.toggle_mute)
        audio_layout.add_widget(self.mute_btn)
        
        main_layout.add_widget(audio_layout)
        
        # Current word display
        self.word_label = Label(text='', font_size=48, size_hint_y=None, height=100)
        main_layout.add_widget(self.word_label)
        
        # Word accuracy display
        self.accuracy_label = Label(text='', font_size=16, size_hint_y=None, height=30, color=(0.8, 0.8, 0.8, 1))
        main_layout.add_widget(self.accuracy_label)
        
        # Spelling input (hidden initially)
        self.spelling_input = TextInput(
            hint_text='Type the spelling here...', 
            font_size=24, 
            size_hint_y=None, 
            height=60,
            multiline=False,
            input_type='text',  # Specify text input type for Android
            keyboard_suggestions=False  # Disable suggestions for spelling practice
        )
        self.spelling_input.bind(on_text_validate=self.check_spelling)
        main_layout.add_widget(self.spelling_input)
        
        # Feedback label
        self.feedback_label = Label(text='', font_size=24, size_hint_y=None, height=50)
        main_layout.add_widget(self.feedback_label)
        
        # Control buttons
        control_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=70, spacing=10)
        
        speak_button = Button(text="🔊 Speak", font_size=24)
        speak_button.bind(on_press=self.speak_word)
        control_layout.add_widget(speak_button)
        
        repeat_button = Button(text="🔄 Repeat", font_size=24)
        repeat_button.bind(on_press=self.speak_word)
        control_layout.add_widget(repeat_button)
        
        prev_button = Button(text="⬅️ Previous", font_size=24)
        prev_button.bind(on_press=self.prev_word)
        control_layout.add_widget(prev_button)
        
        next_button = Button(text="➡️ Next", font_size=24)
        next_button.bind(on_press=self.next_word)
        control_layout.add_widget(next_button)
        
        main_layout.add_widget(control_layout)
        
        # Progress info
        self.progress_label = Label(text='', font_size=16, size_hint_y=None, height=30)
        main_layout.add_widget(self.progress_label)
        
        self.add_widget(main_layout)
        
        # Initialize display
        self.refresh_word_lists()
        self.set_mode("listen")
        self.update_display()
    
    def on_interval_change(self, instance, value):
        """Handle auto-play interval change"""
        self.auto_play_interval = value
        self.interval_label.text = f'{value:.1f}s'
    
    def on_speed_change(self, instance, value):
        """Handle TTS speed change"""
        speed = int(value)
        self.speed_value_label.text = str(speed)
        self.tts_manager.set_speed(speed)
    
    def on_volume_change(self, instance, value):
        """Handle volume change"""
        self.volume = value
        if not self.muted:
            self.tts_manager.set_volume(value)
    
    def toggle_mute(self, instance):
        """Toggle mute/unmute"""
        self.muted = not self.muted
        if self.muted:
            self.mute_btn.text = '🔇'
            self.tts_manager.set_volume(0)
        else:
            self.mute_btn.text = '🔊'
            self.tts_manager.set_volume(self.volume)
    
    def shuffle_words(self, instance):
        """Shuffle the word list order"""
        if not self.words:
            return
        
        # Stop auto-play if running
        if self.auto_play_active:
            self.stop_autoplay()
        
        # Shuffle the words
        self.words = self.words.copy()
        random.shuffle(self.words)
        
        # Reset to first word
        self.index = 0
        self.update_display()
        
        # Show feedback
        self.feedback_label.text = '🔀 Word list shuffled!'
        self.feedback_label.color = (0, 0.8, 0.8, 1)  # Cyan
        Clock.schedule_once(lambda dt: setattr(self.feedback_label, 'text', ''), 2)
    
    def show_all_words(self, instance):
        """Show all words in current list for checking answers"""
        if not self.words:
            return
        
        popup_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Title
        title = Label(
            text=f'📝 All Words in "{self.current_list}"', 
            font_size=24, 
            size_hint_y=None, 
            height=50
        )
        popup_layout.add_widget(title)
        
        # Instructions
        instructions = Label(
            text='Use this list to check your spelling answers:',
            font_size=16,
            size_hint_y=None,
            height=30,
            color=(0.8, 0.8, 0.8, 1)
        )
        popup_layout.add_widget(instructions)
        
        # Words list
        words_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        words_layout.bind(minimum_height=words_layout.setter('height'))
        
        for i, word in enumerate(self.words, 1):
            word_label = Label(
                text=f'{i}. {word}',
                font_size=18,
                size_hint_y=None,
                height=40,
                halign='left',
                text_size=(None, None)
            )
            words_layout.add_widget(word_label)
        
        # Scroll view for words with enhanced scrollbar for mobile
        scroll = ScrollView(
            bar_width=20,  # Make scrollbar wider (default is 10)
            bar_color=(0.2, 0.6, 1, 0.8),  # Blue color with transparency
            bar_inactive_color=(0.5, 0.5, 0.5, 0.5),  # Gray when inactive
            scroll_type=['bars', 'content'],  # Show scrollbars
            bar_margin=5  # Add margin from edge
        )
        scroll.add_widget(words_layout)
        popup_layout.add_widget(scroll)
        
        # Buttons
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        restore_btn = Button(text='🔄 Restore Order', font_size=16)
        restore_btn.bind(on_press=lambda x: self.restore_word_order(popup))
        btn_layout.add_widget(restore_btn)
        
        close_btn = Button(text='✅ Close', font_size=16)
        btn_layout.add_widget(close_btn)
        
        popup_layout.add_widget(btn_layout)
        
        popup = Popup(
            title='Word List Reference', 
            content=popup_layout, 
            size_hint=(0.8, 0.8)
        )
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def restore_word_order(self, popup):
        """Restore original word order"""
        # Stop auto-play if running
        if self.auto_play_active:
            self.stop_autoplay()
        
        # Restore original order
        self.words = self.original_words.copy()
        self.index = 0
        self.update_display()
        
        # Show feedback
        self.feedback_label.text = '🔄 Original order restored!'
        self.feedback_label.color = (0, 0.8, 0, 1)  # Green
        Clock.schedule_once(lambda dt: setattr(self.feedback_label, 'text', ''), 2)
        
        popup.dismiss()
    
    def toggle_play_pause(self, instance):
        """Toggle between play and pause states"""
        if not self.auto_play_active and not self.auto_play_paused:
            # Start auto-play
            self.start_autoplay()
        elif self.auto_play_active and not self.auto_play_paused:
            # Pause auto-play
            self.pause_autoplay()
        elif self.auto_play_paused:
            # Resume auto-play
            self.resume_autoplay()
    
    def start_autoplay(self):
        """Start auto-play mode"""
        if not self.words:
            return
        
        self.auto_play_active = True
        self.auto_play_paused = False
        self.play_pause_btn.text = '⏸️ Pause'
        self.play_pause_btn.background_color = (0.8, 0.6, 0.2, 1)  # Orange
        self.stop_btn.background_color = (0.8, 0.2, 0.2, 1)  # Red
        
        # Set to first word if not resuming
        if self.index >= len(self.words):
            self.index = 0
        
        self.update_display()
        self.speak_word(None)
        
        # Schedule next word
        self.auto_play_event = Clock.schedule_interval(
            self.autoplay_next_word, 
            self.auto_play_interval
        )
        
        # Update feedback
        self.feedback_label.text = f'▶️ Auto-play started! ({len(self.words)} words)'
        self.feedback_label.color = (0, 0.8, 0, 1)  # Green
    
    def pause_autoplay(self):
        """Pause auto-play mode"""
        self.auto_play_paused = True
        self.play_pause_btn.text = '▶️ Resume'
        self.play_pause_btn.background_color = (0.2, 0.8, 0.2, 1)  # Green
        
        # Cancel scheduled events but keep active state
        if self.auto_play_event:
            self.auto_play_event.cancel()
            self.auto_play_event = None
        
        # Update feedback
        self.feedback_label.text = '⏸️ Auto-play paused'
        self.feedback_label.color = (0.8, 0.6, 0, 1)  # Orange
        Clock.schedule_once(lambda dt: setattr(self.feedback_label, 'text', ''), 2)
    
    def resume_autoplay(self):
        """Resume auto-play mode"""
        self.auto_play_paused = False
        self.play_pause_btn.text = '⏸️ Pause'
        self.play_pause_btn.background_color = (0.8, 0.6, 0.2, 1)  # Orange
        
        # Resume from current position
        self.speak_word(None)
        
        # Reschedule next word
        self.auto_play_event = Clock.schedule_interval(
            self.autoplay_next_word, 
            self.auto_play_interval
        )
        
        # Update feedback
        self.feedback_label.text = '▶️ Auto-play resumed'
        self.feedback_label.color = (0, 0.8, 0, 1)  # Green
        Clock.schedule_once(lambda dt: setattr(self.feedback_label, 'text', ''), 2)
    
    def stop_autoplay(self, instance=None):
        """Stop auto-play mode completely"""
        self.auto_play_active = False
        self.auto_play_paused = False
        self.play_pause_btn.text = '▶️ Play'
        self.play_pause_btn.background_color = (1, 1, 1, 1)  # Default
        self.stop_btn.background_color = (1, 1, 1, 1)  # Default
        
        # Cancel scheduled events
        if self.auto_play_event:
            self.auto_play_event.cancel()
            self.auto_play_event = None
        
        # Reset to beginning
        self.index = 0
        self.update_display()
        
        # Update feedback
        self.feedback_label.text = '⏹️ Auto-play stopped'
        self.feedback_label.color = (0.8, 0.8, 0, 1)  # Yellow
        Clock.schedule_once(lambda dt: setattr(self.feedback_label, 'text', ''), 2)
    
    def autoplay_next_word(self, dt):
        """Move to next word in auto-play mode"""
        if not self.auto_play_active or self.auto_play_paused or not self.words:
            return False  # Stop the scheduled event
        
        # Move to next word
        self.index = (self.index + 1) % len(self.words)
        
        # If we've completed the list, stop auto-play
        if self.index == 0:
            self.stop_autoplay()
            self.feedback_label.text = '🎉 Auto-play completed!'
            self.feedback_label.color = (0, 1, 0, 1)  # Bright green
            Clock.schedule_once(lambda dt: setattr(self.feedback_label, 'text', ''), 3)
            return False
        
        # Update display and speak
        self.update_display()
        self.speak_word(None)
        
        return True  # Continue the scheduled event
    
    def refresh_word_lists(self):
        """Refresh the word list selector buttons"""
        self.list_buttons_layout.clear_widgets()
        
        for list_name in self.word_manager.get_word_lists():
            btn = Button(text=list_name, font_size=14, size_hint_x=None, width=120)
            btn.bind(on_press=lambda x, name=list_name: self.select_word_list(name))
            self.list_buttons_layout.add_widget(btn)
    
    def select_word_list(self, list_name):
        """Select a word list for practice"""
        # Stop auto-play if running
        if self.auto_play_active:
            self.stop_autoplay()
        
        self.current_list = list_name
        self.words = self.word_manager.get_words(list_name)
        self.original_words = self.words.copy()  # Keep original order
        self.index = 0
        self.update_display()
    
    def set_mode(self, mode):
        """Set practice mode (listen or spell)"""
        self.practice_mode = mode
        
        if mode == "listen":
            self.listen_btn.background_color = (0.2, 0.8, 0.2, 1)  # Green
            self.spell_btn.background_color = (1, 1, 1, 1)  # Default
            self.word_label.opacity = 1
            self.spelling_input.opacity = 0
            self.spelling_input.disabled = True
        else:  # spell mode
            self.listen_btn.background_color = (1, 1, 1, 1)  # Default
            self.spell_btn.background_color = (0.2, 0.8, 0.2, 1)  # Green
            self.word_label.opacity = 0
            self.spelling_input.opacity = 1
            self.spelling_input.disabled = False
            # Focus the input to trigger Android keyboard
            Clock.schedule_once(lambda dt: setattr(self.spelling_input, 'focus', True), 0.1)
        
        self.feedback_label.text = ''
        self.update_display()
    
    def update_display(self):
        """Update the word display and progress"""
        if not self.words:
            self.word_label.text = 'No words in selected list'
            self.progress_label.text = ''
            self.accuracy_label.text = ''
            return
        
        current_word = self.words[self.index]
        
        if self.practice_mode == "listen":
            self.word_label.text = current_word
        else:
            self.word_label.text = '🎧 Listen and type the word'
        
        self.progress_label.text = f'Word {self.index + 1} of {len(self.words)} - List: {self.current_list}'
        
        # Show word accuracy
        accuracy = self.progress_tracker.get_word_accuracy(current_word)
        if accuracy > 0:
            self.accuracy_label.text = f'Your accuracy with "{current_word}": {accuracy:.1f}%'
        else:
            self.accuracy_label.text = f'First time practicing "{current_word}"'
        
        self.spelling_input.text = ''
        self.feedback_label.text = ''
    
    def speak_word(self, instance):
        """Speak the current word"""
        if not self.words:
            return
        
        word = self.words[self.index]
        self.tts_manager.speak(word)
    
    def check_spelling(self, instance):
        """Check the spelling input"""
        if self.practice_mode != "spell" or not self.words:
            return
        
        correct_word = self.words[self.index].lower()
        typed_word = self.spelling_input.text.lower().strip()
        
        is_correct = typed_word == correct_word
        
        # Record the attempt
        self.progress_tracker.record_attempt(correct_word, is_correct)
        
        if is_correct:
            self.feedback_label.text = '✅ Correct! Well done!'
            self.feedback_label.color = (0, 1, 0, 1)  # Green
            # Auto-advance after 2 seconds
            Clock.schedule_once(lambda dt: self.next_word(None), 2)
        else:
            self.feedback_label.text = f'❌ Try again. Correct spelling: {correct_word}'
            self.feedback_label.color = (1, 0, 0, 1)  # Red
            self.spelling_input.text = ''
        
        # Update accuracy display
        Clock.schedule_once(lambda dt: self.update_accuracy_display(), 0.1)
    
    def update_accuracy_display(self):
        """Update the accuracy display after recording an attempt"""
        if self.words:
            current_word = self.words[self.index]
            accuracy = self.progress_tracker.get_word_accuracy(current_word)
            self.accuracy_label.text = f'Your accuracy with "{current_word}": {accuracy:.1f}%'
    
    def prev_word(self, instance):
        """Move to previous word"""
        if not self.words:
            return
        
        # Stop auto-play if running
        if self.auto_play_active:
            self.stop_autoplay()
        
        self.index = (self.index - 1) % len(self.words)
        self.update_display()
    
    def next_word(self, instance):
        """Move to next word"""
        if not self.words:
            return
        
        # Stop auto-play if running and not called from autoplay
        if self.auto_play_active and instance is not None:
            self.stop_autoplay()
        
        self.index = (self.index + 1) % len(self.words)
        self.update_display()
    
    def show_stats(self, instance):
        """Show progress statistics"""
        popup_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Title
        title = Label(text='📊 Your Progress', font_size=28, size_hint_y=None, height=50)
        popup_layout.add_widget(title)
        
        # Overall accuracy
        overall_accuracy = self.progress_tracker.get_overall_accuracy()
        accuracy_label = Label(
            text=f'Overall Accuracy: {overall_accuracy:.1f}%',
            font_size=20,
            size_hint_y=None,
            height=40
        )
        popup_layout.add_widget(accuracy_label)
        
        # Difficult words
        difficult_words = self.progress_tracker.get_difficult_words()
        if difficult_words:
            diff_title = Label(text='Words to Practice More:', font_size=18, size_hint_y=None, height=40)
            popup_layout.add_widget(diff_title)
            
            for word, accuracy, attempts in difficult_words:
                word_info = Label(
                    text=f'• {word}: {accuracy:.1f}% ({attempts} attempts)',
                    font_size=16,
                    size_hint_y=None,
                    height=30
                )
                popup_layout.add_widget(word_info)
        
        # Close button
        close_btn = Button(text='Close', font_size=20, size_hint_y=None, height=50)
        popup_layout.add_widget(close_btn)
        
        popup = Popup(title='Progress Statistics', content=popup_layout, size_hint=(0.8, 0.7))
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def go_to_manage(self, instance):
        """Go to word management screen"""
        self.manager.current = 'manage'

class VocabularyApp(App):
    def build(self):
        # Create screen manager
        sm = ScreenManager()
        
        # Add screens
        practice_screen = PracticeScreen(name='practice')
        manage_screen = ManageWordsScreen(name='manage')
        
        sm.add_widget(practice_screen)
        sm.add_widget(manage_screen)
        
        return sm

if __name__ == "__main__":
    VocabularyApp().run()