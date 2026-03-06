import os
from openai import OpenAI
import uuid
import time
from dotenv import load_dotenv

load_dotenv()
# Set up the OpenAI client with the provided key
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Map our 3 script speakers to 3 distinct OpenAI TTS voices
SPEAKER_VOICE_MAP = {
    "Narrator": "onyx",   # Deep, authoritative
    "Voice A": "nova",    # Female, expressive
    "Voice B": "echo"     # Male, balanced
}

# The directory to temporarily store audio chunks before combining them
TEMP_AUDIO_DIR = "/tmp/episodic_podcast_audio"

def synthesize_podcast(script_lines: list) -> str:
    """
    Takes a JSON array of script lines [{"speaker": "...", "text": "..."}, ...],
    generates individual TTS audio files, concatenates their raw MP3 bytes directly, 
    and returns the path to the final mp3 file.
    """
    os.makedirs(TEMP_AUDIO_DIR, exist_ok=True)
    
    # Base unique ID for this podcast generation to avoid collisions
    podcast_id = str(uuid.uuid4())[:8]
    chunk_paths = []
    
    print(f"Starting audio synthesis for {len(script_lines)} lines...")
    
    for i, line in enumerate(script_lines):
        speaker = line.get("speaker", "Narrator")
        text = line.get("text", "")
        
        # Fallback to Narrator if the LLM hallucinated a speaker name
        voice = SPEAKER_VOICE_MAP.get(speaker, "onyx")
        
        chunk_filename = f"{TEMP_AUDIO_DIR}/{podcast_id}_chunk_{i:03d}.mp3"
        
        try:
            # Call OpenAI TTS
            response = client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text
            )
            response.stream_to_file(chunk_filename)
            chunk_paths.append(chunk_filename)
            print(f"Synthesized line {i+1}/{len(script_lines)} ({voice}): {text[:30]}...")
            
        except Exception as e:
            print(f"Error synthesizing line {i}: {e}")
            # If a chunk fails, we just skip it so the whole podcast doesn't crash
            pass
            
    # Combine chunks sequentially by appending MP3 bytes
    print("Concatenating raw audio chunks...")
    final_output_path = f"{TEMP_AUDIO_DIR}/final_podcast_{podcast_id}.mp3"
    
    with open(final_output_path, 'wb') as outfile:
        for path in chunk_paths:
            if os.path.exists(path):
                with open(path, 'rb') as infile:
                    outfile.write(infile.read())
                # Clean up the temp chunk
                os.remove(path)
            
    print(f"Podcast compilation complete: {final_output_path}")
    
    return final_output_path
