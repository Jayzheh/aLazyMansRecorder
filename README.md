i# aLazyMansRecorder

A dead-simple, lightweight terminal utility to record your microphone, transcribing the audio using Groq's blazing-fast Whisper API, and instantly spitting out a formatted dialogue script and AI summary text file directly to your Desktop. It can make and does make mistakes ... but hey free and works. 

## Features
-  Run one command, record, hit `Ctrl+C`, and you're done. For now in fr and en
-  Uses Groq's ultra-fast API endpoints for both Whisper (`whisper-large-v3`) and Llama 3.1 (`llama-3.1-8b-instant`).

## 💻 Compatibility
- Works with Python environments, though you may need to tweak the file saving path (`os.path.expanduser("~/Desktop")`) depending on your exact OS directory structure.

## 📋 Prerequisites
- Python 3.11+ (Tested and verified on Python 3.13)
- A free API Key from the [Groq Console](https://console.groq.com/)
- System-level audio dependencies (on macOS, this usually works natively; Linux users may require `sudo apt-get install portaudio19-dev`).

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/aLazyMansRecorder.git](https://github.com/yourusername/aLazyMansRecorder.git)
   cd aLazyMansRecorder
