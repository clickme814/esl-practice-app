# ESL Spelling Practice App

A comprehensive ESL (English as Second Language) spelling practice application built with Kivy for cross-platform deployment, especially Android mobile devices.

## Features

### 🎯 **Core Functionality**
- **Custom Word Lists**: Add, edit, and delete word lists tailored to your learning needs
- **Two Practice Modes**:
  - **Listen Mode**: See the word and hear pronunciation
  - **Spelling Mode**: Listen to the word and type the correct spelling
- **Text-to-Speech**: Cross-platform TTS with adjustable speech speed and volume
- **Progress Tracking**: Track accuracy and identify difficult words
- **Persistent Data**: All word lists and progress saved automatically

### 🚀 **NEW Enhanced Features**
- **🎵 Advanced Auto-Play Mode**: 
  - **Extended Time Intervals**: Adjustable from 1 to 20 seconds between words
  - **Play/Pause Control**: Start, pause, and resume auto-play sessions
  - **Dedicated Stop Button**: Complete stop with reset to beginning
  - **Smart State Management**: Remembers position when pausing
- **📝 Show All Words**: Display complete word list for answer checking and reference
- **🔀 Shuffle Words**: Randomize word order for varied practice sessions
- **🔊 Volume Controls**: Adjustable volume slider and mute/unmute button
- **🔄 Restore Order**: Return shuffled words to original sequence
- **⏹️ Professional Controls**: Separate play/pause/stop buttons like media players

### 📱 **Mobile-Optimized**
- Touch-friendly interface with large buttons
- Android TTS integration with Google Voice
- Optimized for phone screens
- Offline functionality

### 📊 **Learning Features**
- Real-time spelling validation
- Individual word accuracy tracking
- Overall progress statistics  
- Identification of words needing more practice
- Automatic advancement on correct spelling
- Dictation-style practice with auto-play

## Installation & Setup

### For Desktop Testing
```bash
pip install kivy pyttsx3 plyer
python esl_practice_app.py
```

### For Android Deployment
1. Install requirements:
   ```bash
   pip install kivy buildozer pyttsx3 plyer cython
   ```

2. Run setup script:
   ```bash
   python setup_android.py
   ```

3. Build APK:
   ```bash
   buildozer android debug
   ```

## File Structure
```
ESLPracticeApp/
├── esl_practice_app.py     # Main application
├── buildozer.spec          # Android build configuration
├── setup_android.py        # Setup and build helper
├── word_lists.json         # Custom word lists (auto-created)
├── progress.json           # Learning progress (auto-created)
└── README.md              # This file
```

## Usage Guide

### 1. **Managing Word Lists**
- Click "⚙️ Manage Words" to add custom vocabulary
- Create themed lists (family, colors, animals, etc.)
- Edit existing lists by adding one word per line
- Delete custom lists (default lists are protected)

### 2. **Practice Modes**
- **Listen Mode**: Perfect for learning new words and pronunciation
- **Spelling Mode**: Test your spelling skills with audio cues

### 3. **Customizing Experience**
- Adjust speech speed with the slider (80-200 WPM)
- Navigate between words with Previous/Next buttons
- View personal statistics to track improvement

### 4. **Android Deployment**
- Use `setup_android.py` for automated setup
- APK file will be created in `bin/` directory
- Transfer to Android device or install via ADB

## Technical Details

### Dependencies
- **Kivy**: Cross-platform UI framework
- **pyttsx3**: Desktop text-to-speech
- **plyer**: Mobile platform features (Android TTS)
- **buildozer**: Android APK compilation

### Cross-Platform TTS
- Automatically detects platform (desktop/Android)
- Falls back gracefully if TTS unavailable
- Configurable speech rate and voice settings

### Data Persistence
- JSON-based storage for word lists and progress
- Automatic save on all changes
- Portable data files

## Customization for Your Mom

### Pre-Loading Word Lists
Before building the Android APK, you can:

1. Run the app on desktop
2. Use "Manage Words" to create her specific vocabulary lists
3. The `word_lists.json` file will be created with her custom words
4. This file gets included in the Android build automatically

### Suggested Word Categories
- **Daily Life**: kitchen, bathroom, bedroom, living room
- **Family**: mother, father, sister, brother, grandmother
- **Food**: breakfast, lunch, dinner, vegetables, fruits
- **Actions**: cooking, cleaning, reading, walking, shopping
- **Numbers**: one through twenty, days of week, months

## Building for Android

### Requirements
- Python 3.6+
- Java Development Kit (JDK)
- Android SDK (automatically downloaded by buildozer)
- Git

### Build Process
```bash
# First time setup
python setup_android.py

# Or manual build
buildozer android debug

# Deploy to connected device
buildozer android debug deploy run
```

### APK Output
The built APK will be in `bin/eslspelling-1.0-debug.apk`

## Troubleshooting

### TTS Issues
- Desktop: Ensure `pyttsx3` is installed and system TTS available
- Android: TTS should work automatically with Google TTS

### Build Issues
- Ensure all requirements from `setup_android.py` are met
- Check buildozer logs for specific error messages
- Try cleaning build: `buildozer android clean`

### Performance
- App optimized for smooth performance on older Android devices
- Large word lists (100+ words) work efficiently
- Progress tracking has minimal storage overhead

## Contributing

Feel free to enhance the app with:
- Additional language support
- More sophisticated TTS features
- Enhanced progress analytics
- Word difficulty algorithms
- Spaced repetition features

## License

This project is designed as a helpful tool for ESL learners and can be freely modified and distributed for educational purposes.