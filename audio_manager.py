import speech_recognition as sr
import asyncio
import os
import uuid
import glob

# Hide the pygame welcome prompt
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import edge_tts

# Initialize pygame's audio mixer
pygame.mixer.init()

# Clear out old temp files from previous crashing sessions
for old_file in glob.glob("jarvis_speech_*.mp3"):
    try:
        os.remove(old_file)
    except:
        pass

def initialize_tts():
    return None

import re

def speak(text: str, engine=None):
    print(f"JARVIS: {text}")
    
    # Actively sweep old chunks from the previous conversation turn to prevent disk clutter!
    # By doing it here, we ensure Pygame has completely yielded its driver file lock.
    for old_file in glob.glob("jarvis_speech_*.mp3"):
        try: os.remove(old_file)
        except Exception: pass
        
    clean_text = text.replace('"', '').replace("'", "").replace("\n", " ").replace("\r", " ")
    
    # Split text into sentences to bypass Edge-TTS payload length limitations and timeouts
    sentences = [s.strip() for s in re.split(r'(?<=[.!?]) +', clean_text) if s.strip()]
    if not sentences:
        sentences = [clean_text]
    
    async def _generate(sentence, index):
        for _ in range(3):
            try:
                communicate = edge_tts.Communicate(sentence, "en-GB-RyanNeural")
                temp_file = f"jarvis_speech_{uuid.uuid4().hex}_{index}.mp3"
                await communicate.save(temp_file)
                return temp_file
            except Exception:
                await asyncio.sleep(0.5)
        return None

    async def _process_all():
        # Pre-generate sequentially to completely avoid hammering the Edge API with concurrent rate limits
        generated_files = []
        for i, s in enumerate(sentences):
            file = await _generate(s, i)
            generated_files.append(file)
        
        # Play them sequentially with zero gap
        for temp_file in generated_files:
            if not temp_file:
                print("JARVIS TTS Error: A chunk dropped from the network.")
                continue
                
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(20)
                
            pygame.mixer.music.unload()
            try:
                os.remove(temp_file)
            except Exception:
                pass

    try:
        asyncio.run(_process_all())
    except Exception as e:
        print(f"Audio Error: {e}")

def listen_and_transcribe() -> str:
    recognizer = sr.Recognizer()
    # Adding a very generous 2.5 second pause threshold so it NEVER cuts you off mid-sentence
    recognizer.pause_threshold = 2.5
    
    with sr.Microphone() as source:
        print("\nListening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=30)
            print("Processing audio...")
            text = recognizer.recognize_google(audio)
            print(f"USER: {text}")
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return ""
        except Exception as e:
            print(f"Microphone error: {e}")
            return ""
