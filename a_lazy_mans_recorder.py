import os
import time
import numpy as np
import sounddevice as sd
from scipy.io import wavfile
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

# Initialize the Groq client (using OpenAI's SDK pointed to Groq's endpoint)
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ.get("GROQ_API_KEY")
)

def display_welcome_menu():
    """Prints a clean terminal dashboard table explaining the app usage."""
    table = """
┌───────────────────────────────────────────────────────────────────────────┐
│                              aLazyMansRecorder                            │
├───────────────────────┬───────────────────────────────────────────────────┤
│ COMMAND / ACTION      │ WHAT IT DOES                                      │
├───────────────────────┼───────────────────────────────────────────────────┤
│ 1. Choose 'en' / 'fr' │ Sets the transcription language model context.    │
│ 2. Let it run         │ Records your microphone audio seamlessly.         │
│ 3. Press Ctrl + C     │ Stops recording, saves, transcribes, & summarizes.│
├───────────────────────┴───────────────────────────────────────────────────┤
│ Output: Creates a timestamped .txt file with full Transcript + AI Summary │
└───────────────────────────────────────────────────────────────────────────┘
    """
    print(table)

def record_audio(filename="meeting_temp.wav", sample_rate=16000):
    print("\n🔴 RECORDING STARTED...")
    print(" Press Ctrl+C to STOP recording when the meeting ends.")

    audio_data = []

    # Callback to continuously stream mic audio into our list
    def callback(indata, frames, time, status):
        if status:
            print(status, flush=True)
        audio_data.append(indata.copy())

    # Start the mic audio stream
    try:
        with sd.InputStream(samplerate=sample_rate, channels=1, callback=callback):
            while True:
                time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n⏹️ Recording stopped. Processing audio...")

    # Merge blocks and save to a temporary WAV file
    audio_np = np.concatenate(audio_data, axis=0)
    wavfile.write(filename, sample_rate, audio_np)
    return filename

def get_language_choice():
    while True:
        choice = input("🌍 Choose language / Choisissez la langue (en / fr): ").strip().lower()
        if choice in ['en', 'fr']:
            return choice
        print("❌ Invalid choice. Please enter 'en' or 'fr'.")

def main():
    if not os.environ.get("GROQ_API_KEY"):
        print("\n❌ Error: GROQ_API_KEY is not set.")
        print("Please create a '.env' file in this folder and add: GROQ_API_KEY=your_key_here")
        return

    # Display the tutorial table before picking language
    display_welcome_menu()

    lang = get_language_choice()
    audio_file_path = record_audio()

    print(f"🤖 Transcribing audio via Groq Whisper ({lang.upper()})...")

    try:
        # 1. Send the temporary WAV file to Groq Whisper for transcription
        with open(audio_file_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-large-v3",
                language=lang,
                response_format="text"
            )

        print("📝 Transcription complete! Formatting speakers and generating summary...")

        # 2. Direct Llama to distinguish speakers contextually and produce the summary
        system_instruction = (
            "You are an expert transcription editor. Your job is twofold:\n"
            "1. Read the raw text and split it into a highly readable dialogue format using logical speaker tags "
            "like [Locuteur 1], [Locuteur 2] (or [Conjoint(e)] / [Partenaire] based on context clues like 'mon cœur'). "
            "Fix any spacing or missing punctuation to make it look like a professional script.\n"
            "2. Below that, provide a clean, bulleted summary of the highlights and action items.\n\n"
            f"Please write the entire response in the language matching this option: '{lang}'."
        )

        # 3. Generate structured text via Llama 3.1
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": f"Here is the raw text to format and summarize:\n\n{transcription}"}
            ]
        )
        ai_response = completion.choices[0].message.content

        # 4. Save the formatted output directly to the Desktop
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        filename_only = f"meeting_notes_{timestamp}.txt"
        desktop_path = os.path.expanduser("~/Desktop")
        output_filename = os.path.join(desktop_path, filename_only)

        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(ai_response)

        print(f"\n🎉 Done! Clear script and summary saved to your Desktop: {filename_only}")

    except Exception as e:
        print(f"\n❌ An error occurred: {e}")

    finally:
        # Clean up the temporary audio file so it doesn't waste disk space
        if os.path.exists(audio_file_path):
            os.remove(audio_file_path)

if __name__ == "__main__":
    main()
