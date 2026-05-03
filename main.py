import time
from audio_manager import initialize_tts, speak, listen_and_transcribe
from agent import start_chat, get_agent_response

def main():
    print("Initializing components...")
    
    chat_session = start_chat()
    
    print("JARVIS is now online.")
    speak("I am online and ready.")
    
    current_statement = ""
    
    while True:
        try:
            print("\nWaiting for new command...")
            user_text = listen_and_transcribe()
            
            # If nothing was transcribed, keep listening
            if not user_text or user_text.strip() == "":
                continue
                
            cmd = user_text.lower().strip()
            
            # Allow the user to quit
            if cmd in ["quit", "exit", "shut down", "sleep", "goodbye", "turn off"]:
                speak("Powering down. Goodbye, sir.")
                break
                
            # Send payload directly after user finishes speaking naturally
            print(f"\nSending Payload: {user_text}")
            response_text = get_agent_response(chat_session, user_text)
            
            if response_text:
                speak(response_text)
                
        except KeyboardInterrupt:
            print("\nForce quitting...")
            speak("Goodbye.")
            break
        except Exception as e:
            print(f"Main loop error: {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()
