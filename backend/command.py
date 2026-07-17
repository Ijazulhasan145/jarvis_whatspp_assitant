import time
import pyttsx3
import speech_recognition as sr
import eel

def speak(text):
    text = str(text)
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    # print(voices)
    if voices:
        voice_index = 2 if len(voices) > 2 else 0
        engine.setProperty('voice', voices[voice_index].id)
    eel.DisplayMessage(text)
    engine.say(text)
    engine.runAndWait()
    engine.setProperty('rate', 174)
    eel.receiverText(text)

# Expose the Python function to JavaScript

def takecommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("I'm listening...")
        eel.DisplayMessage("I'm listening...")
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source, 10, 8)

    try:
        print("Recognizing...")
        eel.DisplayMessage("Recognizing...")
        query = r.recognize_google(audio, language='en-US')
        print(f"User said: {query}\n")
        eel.DisplayMessage(query)
        
        
        speak(query)
    except Exception as e:
        print(f"Error: {str(e)}\n")
        return None

    return query.lower()



@eel.expose
def takeAllCommands(message=None):
    if message is None:
        query = takecommand()  # If no message is passed, listen for voice input
        if not query:
            return  # Exit if no query is received
        print(query)
        eel.senderText(query)
    else:
        query = message  # If there's a message, use it
        print(f"Message received: {query}")
        eel.senderText(query)
    
    try:
        if query:
            # Check if this is a WhatsApp message command
            contact_name = None
            message_body = None
            
            from backend.feature import parse_whatsapp_query, find_contact_in_query, whatsApp, whatsapp_search_send
            contact_name, message_body = parse_whatsapp_query(query)
            
            if contact_name is not None:
                # If message body is empty, ask for it
                if not message_body:
                    speak(f"What message do you want to send to {contact_name}?")
                    message_body = takecommand()
                
                if message_body:
                    db_contact, db_phone, db_matched = find_contact_in_query(contact_name)
                    if db_contact and db_phone:
                        whatsApp(db_phone, message_body, 'message', db_contact)
                    else:
                        whatsapp_search_send(contact_name, message_body)
                else:
                    speak("Message was empty. Action cancelled.")
            
            # Check if this is a call or video call command
            elif any(w in query.lower() for w in ["call", "video call"]) and "calculator" not in query.lower():
                flag = "video call" if "video call" in query.lower() else "call"
                db_contact, db_phone, db_matched = find_contact_in_query(query)
                
                if db_contact and db_phone:
                    whatsApp(db_phone, "", flag, db_contact)
                else:
                    from backend.feature import parse_call_query, whatsapp_search_and_action
                    name = parse_call_query(query)
                    
                    if not name or name.lower() in ["whatsapp", "call", "video"]:
                        speak("Whom do you want to contact?")
                        recipient = takecommand()
                        if recipient:
                            db_contact, db_phone, db_matched = find_contact_in_query(recipient)
                            if db_contact and db_phone:
                                whatsApp(db_phone, "", flag, db_contact)
                            else:
                                whatsapp_search_and_action(recipient, flag)
                        else:
                            speak("Action cancelled.")
                    else:
                        whatsapp_search_and_action(name, flag)
            
            # 2. Shutdown / Restart PC
            elif any(word in query for word in ["shutdown", "shut down", "restart pc", "restart computer"]):
                from backend.feature import manage_system_power
                manage_system_power(query)
                
            # 3. Close Applications
            elif "close" in query:
                from backend.feature import closeCommand
                closeCommand(query)
                
            # 4. Browser Tab Controls
            elif any(word in query for word in ["new tab", "close tab", "next tab", "previous tab"]):
                from backend.feature import control_browser_tabs
                control_browser_tabs(query)
                
            # 5. Volume Management
            elif "volume" in query or "mute" in query or "unmute" in query:
                from backend.feature import manage_volume
                manage_volume(query)
                
            # 6. Brightness Management
            elif "brightness" in query:
                from backend.feature import manage_brightness
                manage_brightness(query)
                
            # 7. File Reading/Writing/Deletion
            elif any(word in query for word in ["create file", "write file", "write to file", "read file", "open file", "delete file", "remove file"]):
                from backend.feature import manage_files
                manage_files(query)
                
            # 8. Mouse & Keyboard Control
            elif any(word in query for word in ["move mouse", "click mouse", "double click", "right click", "type ", "press "]):
                from backend.feature import control_mouse_keyboard
                control_mouse_keyboard(query)
                
            # 9. Search Files
            elif "search" in query and ("file" in query or "folder" in query or "downloads" in query or "desktop" in query or "documents" in query):
                from backend.feature import search_local_files
                search_local_files(query)
                
            # 10. Play Local Music
            elif "play music" in query or "play local music" in query or "play offline music" in query or "play offline song" in query:
                from backend.feature import play_local_music
                play_local_music()
                
            # 11. Execute Terminal Command
            elif any(phrase in query for phrase in ["run terminal command", "execute command", "run command"]):
                from backend.feature import execute_terminal_command
                execute_terminal_command(query)
                
            # 11b. Browser search integration for Chrome/Google
            elif any(word in query.lower() for word in ["chrome", "google chrome"]):
                from backend.feature import google_chrome_search
                google_chrome_search(query)
                
            # 12. Check for general open commands
            elif "open" in query:
                from backend.feature import openCommand
                openCommand(query)
                
            # 13. Play YouTube videos
            elif "on youtube" in query:
                from backend.feature import PlayYoutube
                PlayYoutube(query)
                
            # 14. Fallback to ChatBot
            else:
                from backend.feature import chatBot
                chatBot(query)
        else:
            speak("No command was given.")
    except Exception as e:
        print(f"An error occurred: {e}")
        speak("Sorry, something went wrong.")
    
    eel.ShowHood()
