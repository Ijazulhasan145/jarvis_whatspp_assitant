# Jarvis - AI Desktop & WhatsApp Assistant

Jarvis is a powerful, voice-activated AI desktop assistant built with Python and web technologies. It is designed to automate your daily tasks, manage your desktop environment, and streamline communication via WhatsApp—all through natural language commands and face authentication.

## 🌟 Features

### 🔐 Security & Authentication
- **Face Authentication**: Secure access to the assistant using facial recognition (OpenCV). Jarvis only unlocks for recognized users.

### 🤖 Core Assistant Capabilities
- **Voice Commands**: Listen and respond to natural language commands.
- **Conversational AI**: Uses HuggingChat for conversational fallback, allowing you to chat naturally with Jarvis.
- **Wake Word Detection**: Hotword detection (e.g., "Jarvis", "Alexa") to wake the assistant up.

### 📱 Communication Automation
- **WhatsApp Automation**: Send messages and initiate voice/video calls via WhatsApp Desktop using contacts stored in a local SQLite database.
- Natural language parsing for contacts and messages in English, Hindi, and Urdu.

### 💻 System & Desktop Management
- **App & Web Control**: Open or close system applications (Notepad, Chrome, etc.) and websites.
- **Hardware Control**: Adjust system volume, change screen brightness, and manage power (shutdown/restart).
- **Mouse & Keyboard Automation**: Control mouse movements, clicks, and simulate keystrokes.
- **File Management**: Create, read, and delete files in a dedicated Jarvis Workspace.
- **Local File Search**: Search for files across your Desktop, Downloads, and Documents.

### 🎵 Media
- **YouTube Playback**: Search and play videos directly on YouTube.

## 🛠️ Technology Stack

- **Backend**: Python 3
- **Frontend**: HTML, CSS, JavaScript (integrated using [Eel](https://github.com/python-eel/Eel))
- **Database**: SQLite (`jarvis.db` for storing commands, contacts, etc.)
- **AI/ML**: OpenCV (Haarcascades) for Face Recognition, HuggingChat for conversational AI
- **Automation**: `pyautogui`, `pywhatkit`, `subprocess`, system commands
- **Audio**: `pyaudio`, `pygame`, `pvporcupine` (for hotword detection)

## 🚀 Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Ijazulhasan145/jarvis_whatspp_assitant.git
   cd jarvis_whatspp_assitant
   ```

2. **Create and activate a virtual environment (optional but recommended):**
   ```bash
   python -m venv envJarvis
   # Windows
   envJarvis\Scripts\activate
   ```

3. **Install dependencies:**
   *(Ensure you have all the required libraries installed. You can install them via pip. E.g., `eel`, `opencv-python`, `pyautogui`, `pywhatkit`, `pygame`, `hugchat`, `pvporcupine`, etc.)*

4. **Run the Application:**
   ```bash
   python main.py
   ```

## 📂 Project Structure

- `main.py` & `run.py`: Entry points for the application.
- `backend/`: Contains all Python logic (commands, features, database interactions, facial authentication).
  - `auth/`: Face recognition logic and models.
  - `db.py`: Database initialization and schema.
  - `feature.py`: Core functionality like WhatsApp automation, system controls, etc.
  - `command.py`: Voice recognition and text-to-speech output.
- `frontend/`: Eel GUI assets including HTML, CSS, JS, and sound files.
- `jarvis.db`: SQLite database for contacts and custom commands.

## 🤝 Contribution
Contributions, issues, and feature requests are welcome!

## 📝 License
This project is open-source and available under the MIT License.