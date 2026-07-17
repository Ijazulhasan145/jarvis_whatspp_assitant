# import playsound
# import eel


# @eel.expose
# def playAssistantSound():
#     music_dir = "frontend\\assets\\audio\\start_sound.mp3"
#     playsound(music_dir)


from compileall import compile_path
import os
import re
from shlex import quote
import struct
import subprocess
import time
import webbrowser
import eel
from hugchat import hugchat 
import pvporcupine
import pyaudio
import pyautogui
import pywhatkit as kit
import pygame
from backend.command import speak
from backend.config import ASSISTANT_NAME
import sqlite3

from backend.helper import extract_yt_term, remove_words
# SQLite connection will be opened per function/thread invocation to avoid multi-thread ProgrammingError
# Initialize pygame mixer
pygame.mixer.init()

# Define the function to play sound
@eel.expose
def play_assistant_sound():
    sound_file = os.path.join("frontend", "assets", "audio", "start_sound.mp3")
    pygame.mixer.music.load(sound_file)
    pygame.mixer.music.play()
    
    
def openCommand(query):
    query = query.lower()
    query = query.replace(ASSISTANT_NAME, "")
    query = query.replace("open", "")
    
    app_name = query.strip()

    if app_name != "":
        try:
            with sqlite3.connect("jarvis.db") as conn:
                cursor = conn.cursor()
                
                # 1. Check system commands
                cursor.execute('SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()

                if len(results) == 0:
                    cursor.execute('SELECT name, path FROM sys_command')
                    all_sys = cursor.fetchall()
                    for name, path in all_sys:
                        if re.search(r'\b' + re.escape(name) + r'\b', app_name):
                            results = [(path,)]
                            app_name = name
                            break

                if len(results) != 0:
                    speak("Opening " + app_name)
                    os.startfile(results[0][0])
                    return

                # 2. Check web commands
                cursor.execute('SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()

                if len(results) == 0:
                    cursor.execute('SELECT name, url FROM web_command')
                    all_web = cursor.fetchall()
                    for name, url in all_web:
                        if re.search(r'\b' + re.escape(name) + r'\b', app_name):
                            results = [(url,)]
                            app_name = name
                            break

                if len(results) != 0:
                    speak("Opening " + app_name)
                    webbrowser.open(results[0][0])
                    return

            # 3. Fallback
            speak("Opening " + app_name)
            try:
                os.system('start ' + app_name)
            except:
                speak("not found")
        except Exception as e:
            print("Error in openCommand:", e)
            speak("some thing went wrong")


def PlayYoutube(query):
    search_term = extract_yt_term(query)
    speak("Playing "+search_term+" on YouTube")
    kit.playonyt(search_term)


def hotword():
    porcupine=None
    paud=None
    audio_stream=None
    try:
       
        # pre trained keywords    
        porcupine=pvporcupine.create(keywords=["jarvis","alexa"]) 
        paud=pyaudio.PyAudio()
        audio_stream=paud.open(rate=porcupine.sample_rate,channels=1,format=pyaudio.paInt16,input=True,frames_per_buffer=porcupine.frame_length)
        
        # loop for streaming
        while True:
            keyword=audio_stream.read(porcupine.frame_length)
            keyword=struct.unpack_from("h"*porcupine.frame_length,keyword)

            # processing keyword comes from mic 
            keyword_index=porcupine.process(keyword)

            # checking first keyword detetcted for not
            if keyword_index>=0:
                print("hotword detected")

                # pressing shorcut key win+j
                import pyautogui as autogui
                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")
                
    except:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()


def findContact(query):
    
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        with sqlite3.connect("jarvis.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT Phone FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
            results = cursor.fetchall()
        print(results[0][0])
        mobile_number_str = str(results[0][0])

        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except Exception as e:
        print("Error in findContact:", e)
        speak('not exist in contacts')
        return 0, 0
    
    
def whatsApp(Phone, message, flag, name):
    

    if flag == 'message':
        target_tab = 12
        jarvis_message = "message send successfully to "+name

    elif flag == 'call':
        target_tab = 7
        message = ''
        jarvis_message = "calling to "+name

    else:
        target_tab = 6
        message = ''
        jarvis_message = "staring video call with "+name


    # Encode the message for URL
    encoded_message = quote(message)
    print(encoded_message)
    # Construct the URL
    whatsapp_url = f"whatsapp://send?phone={Phone}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    subprocess.run(full_command, shell=True)
    time.sleep(5)
    subprocess.run(full_command, shell=True)
    
    pyautogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        pyautogui.hotkey('tab')

    pyautogui.hotkey('enter')
    speak(jarvis_message)


def chatBot(query):
    user_input = query.lower()
    
    # 1. Check for capabilities / what you can do
    capabilities_keywords = ["what can you do", "capabilities", "features", "perform karke batao", "kya kya kar sakte ho", "help", "tasks"]
    if any(k in user_input for k in capabilities_keywords):
        response = (
            "I can perform many desktop and system tasks for you. "
            "I can open and close applications like Chrome and Notepad. "
            "I can search Google Chrome, control your browser tabs, play music, and search local files. "
            "I can also manage system volume, adjust brightness, perform file operations in your Jarvis Workspace, "
            "and automate WhatsApp messages and calls."
        )
        print(response)
        speak(response)
        return response

    # 2. Check for basic greetings
    greetings = {
        "hello": "Hello! How can I help you today?",
        "hi": "Hi there! What can I do for you?",
        "how are you": "I am doing great, thank you for asking! How can I assist you?",
        "who are you": "I am Jarvis, your personal AI desktop assistant.",
        "who made you": "I was created by my developer to assist with desktop automation tasks.",
        "your name": "My name is Jarvis."
    }
    for g_key, g_resp in greetings.items():
        if g_key in user_input:
            print(g_resp)
            speak(g_resp)
            return g_resp
            
    # 3. Try to use HuggingChat as fallback if cookie.json exists
    cookie_path = os.path.join("backend", "cookie.json")
    if os.path.exists(cookie_path):
        try:
            chatbot = hugchat.ChatBot(cookie_path=cookie_path)
            id = chatbot.new_conversation()
            chatbot.change_conversation(id)
            response = chatbot.chat(user_input)
            print(response)
            speak(response)
            return response
        except Exception as e:
            print("HuggingChat API error:", e)
            
    # 4. Final offline fallback response
    response = "I'm not sure how to answer that conversationally, but I can search it on Google for you if you'd like, or perform desktop actions."
    print(response)
    speak(response)
    return response


def find_contact_in_query(query):
    import difflib
    try:
        with sqlite3.connect("jarvis.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, Phone FROM contacts")
            contacts = cursor.fetchall()
            
            # Step 1: Try exact match first (word boundaries)
            for name, phone in contacts:
                match = re.search(r'\b(' + re.escape(name.lower()) + r')\b', query.lower())
                if match:
                    # Return the original database name, phone, and the matched word from the query
                    return name, phone, match.group(1)
            
            # Step 2: Try fuzzy matching on each word in the query
            contact_names = [c[0].lower() for c in contacts]
            words = re.findall(r'\b\w+\b', query.lower())
            
            for word in words:
                matches = difflib.get_close_matches(word, contact_names, n=1, cutoff=0.7)
                if matches:
                    matched_name = matches[0]
                    # Find the original contact
                    for name, phone in contacts:
                        if name.lower() == matched_name:
                            return name, phone, word
    except Exception as e:
        print("Error in find_contact_in_query:", e)
    return None, None, None


def extract_message_from_query(query, matched_word):
    if not matched_word:
        return ""
    # Find the matched word in the query
    idx = query.lower().find(matched_word.lower())
    if idx == -1:
        return ""
    
    # Get the portion after the matched word
    message_part = query[idx + len(matched_word):].strip()
    
    # List of connector words to strip from the beginning of the message_part
    connectors = [
        "message", "whatspp", "whatsapp", "text", "msg",
        "that", "about", "karo", "kro", "send", "sent",
        "pe", "py", "pr", "par", "ko", "ky", "ke", "to", "ki", "k"
    ]
    
    # Keep stripping until no connector matches at the start
    changed = True
    while changed:
        changed = False
        words = message_part.split()
        if not words:
            break
        first_word = words[0].lower().strip(".,!?")
        if first_word in connectors:
            message_part = " ".join(words[1:])
            changed = True
            
    return message_part.strip()


def clean_contact_prefix(contact):
    words_to_strip = [
        "jarvis", "alexa", "meri", "whatsapp", "whatspp", 
        "open", "karo", "kro", "and", "to", "please", "ko"
    ]
    changed = True
    while changed:
        changed = False
        contact = contact.strip()
        words = contact.split()
        if not words:
            break
        # Check first word
        if words[0].lower().strip(".,!?") in words_to_strip:
            contact = " ".join(words[1:])
            changed = True
            continue
        # Check last word
        if words[-1].lower().strip(".,!?") in words_to_strip:
            contact = " ".join(words[:-1])
            changed = True
            continue
    return contact.strip()


def clean_message_prefix(msg):
    words_to_strip = [
        "ki", "ke", "karo", "kro", "bhejo", "bhej", "to", "that", "saying", "ko", "ky", "pr", "py", "ki:", "ke:"
    ]
    changed = True
    while changed:
        changed = False
        msg = msg.strip()
        words = msg.split()
        if not words:
            break
        if words[0].lower().strip(".,!?") in words_to_strip:
            msg = " ".join(words[1:])
            changed = True
    return msg.strip()


def parse_whatsapp_query(query):
    query_lower = query.lower()
    
    # 1. First, check colon patterns: "send/whatsapp/message [name] : [message]"
    for prefix in ["send ", "whatsapp ", "message ", "msg "]:
        if query_lower.startswith(prefix):
            rest = query[len(prefix):].strip()
            if ":" in rest:
                parts = rest.split(":", 1)
                contact = parts[0].strip()
                msg = parts[1].strip()
                if contact:
                    return contact, msg
            
    # 2. Hindi/Urdu patterns: "<Name> ko/py/pr/par message/msg/whatsapp karo/kro/bhejo <Message>"
    hindi_connectors = [
        " ko message karo ", " ko message kro ", " ko message ",
        " ko msg karo ", " ko msg kro ", " ko msg ",
        " ko whatsapp karo ", " ko whatsapp kro ", " ko whatsapp ",
        " py message ", " py msg ", " py whatsapp ",
        " pr message ", " pr msg ", " pr whatsapp ",
        " par message ", " par msg ", " par whatsapp "
    ]
    
    for conn in hindi_connectors:
        if conn in query_lower:
            idx = query_lower.find(conn)
            contact = query[:idx].strip()
            contact = clean_contact_prefix(contact)
            
            msg = query[idx + len(conn):].strip()
            msg = clean_message_prefix(msg)
            
            if contact:
                return contact, msg

    # Also check end-of-string patterns like "Ejaz ko message" or "Ejaz ko message karo" (no space at the end)
    hindi_endings = [
        " ko message karo", " ko message kro", " ko message",
        " ko msg karo", " ko msg kro", " ko msg",
        " ko whatsapp karo", " ko whatsapp kro", " ko whatsapp",
        " py message", " py msg", " py whatsapp",
        " pr message", " pr msg", " pr whatsapp",
        " par message", " par msg", " par whatsapp"
    ]
    for ending in hindi_endings:
        if query_lower.endswith(ending):
            idx = query_lower.rfind(ending)
            contact = query[:idx].strip()
            contact = clean_contact_prefix(contact)
            if contact:
                return contact, ""

    # 3. English "send/message/whatsapp [Name] [Message]" patterns
    # e.g., "send ahmed i will be late" or "send message to ahmed i will be late"
    for prefix in ["send message to ", "send msg to ", "send whatsapp to ", "send message ", "send whatsapp ", "send msg ", "send "]:
        if query_lower.startswith(prefix):
            rest = query[len(prefix):].strip()
            
            # Check if rest has a contact name in DB
            db_contact, db_phone, db_matched = find_contact_in_query(rest)
            if db_contact:
                msg = extract_message_from_query(rest, db_matched)
                return db_contact, msg
            else:
                # If not in DB, split by first space to get contact and message
                parts = rest.split(" ", 1)
                if len(parts) == 2:
                    return parts[0].strip(), parts[1].strip()
                elif len(parts) == 1:
                    return parts[0].strip(), ""

    # 4. General "message/whatsapp [Name] [Message]" anywhere
    for trigger in [" message ", " whatsapp ", " msg "]:
        if trigger in query_lower:
            idx = query_lower.find(trigger)
            prefix_part = query[:idx].strip()
            suffix_part = query[idx + len(trigger):].strip()
            
            # Check if suffix has contact in DB
            db_contact, db_phone, db_matched = find_contact_in_query(suffix_part)
            if db_contact:
                msg = extract_message_from_query(suffix_part, db_matched)
                return db_contact, msg
            else:
                # Assume first word of suffix is contact
                parts = suffix_part.split(" ", 1)
                if len(parts) == 2:
                    return parts[0].strip(), parts[1].strip()
                elif len(parts) == 1:
                    return parts[0].strip(), ""
                    
    return None, None


def whatsapp_search_send(contact_name, message):
    try:
        speak(f"Opening WhatsApp to message {contact_name}")
        
        # 1. Open WhatsApp Desktop App via protocol handler
        os.system('start whatsapp:')
        time.sleep(4) # Wait for the app to launch and acquire focus
        
        # 2. Press Ctrl + F to activate search box focus
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(1)
        
        # 3. Type contact name in the search box
        pyautogui.write(contact_name)
        time.sleep(2) # Give search results time to populate
        
        # 4. Press Enter to select the contact and open their chat box
        pyautogui.press('enter')
        time.sleep(1.5) # Wait for the chat text box to focus
        
        # 5. Type the message content
        pyautogui.write(message)
        time.sleep(1)
        
        # 6. Press Enter to send the message
        pyautogui.press('enter')
        time.sleep(0.5)
        
        speak("Your message has been sent.")
    except Exception as e:
        print("Error in whatsapp_search_send:", e)
        speak("Sorry, I encountered an error automating WhatsApp.")


def log_execution_command(query):
    try:
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] Command: {query}\n"
        with open("jarvis_commands.log", "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print("Error logging command:", e)


def closeCommand(query):
    query = query.lower().replace("close", "").strip()
    if not query:
        return
    app_process_map = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "chrome": "chrome.exe",
        "edge": "msedge.exe",
        "word": "winword.exe",
        "excel": "excel.exe",
        "whatsapp": "WhatsApp.exe",
        "browser": "msedge.exe"
    }
    process_name = app_process_map.get(query, query + ".exe")
    speak(f"Closing {query}")
    subprocess.run(f"taskkill /f /im {process_name}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def control_browser_tabs(query):
    q = query.lower()
    if "new tab" in q:
        pyautogui.hotkey('ctrl', 't')
        speak("Opened new tab")
    elif "close tab" in q:
        pyautogui.hotkey('ctrl', 'w')
        speak("Closed tab")
    elif "next tab" in q:
        pyautogui.hotkey('ctrl', 'tab')
        speak("Switched to next tab")
    elif "previous tab" in q or "prev tab" in q:
        pyautogui.hotkey('ctrl', 'shift', 'tab')
        speak("Switched to previous tab")


def manage_volume(query):
    try:
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = interface.QueryInterface(IAudioEndpointVolume)
        
        # Parse percentage
        nums = re.findall(r'\d+', query)
        if nums:
            percent = int(nums[0])
            percent = max(0, min(100, percent))
            volume.SetMasterVolumeLevelScalar(percent / 100.0, None)
            speak(f"Volume set to {percent} percent")
        elif "increase" in query or "up" in query or "raise" in query or "loud" in query:
            curr = volume.GetMasterVolumeLevelScalar()
            new_vol = min(1.0, curr + 0.1)
            volume.SetMasterVolumeLevelScalar(new_vol, None)
            speak(f"Volume increased to {int(new_vol * 100)} percent")
        elif "decrease" in query or "down" in query or "lower" in query or "quiet" in query:
            curr = volume.GetMasterVolumeLevelScalar()
            new_vol = max(0.0, curr - 0.1)
            volume.SetMasterVolumeLevelScalar(new_vol, None)
            speak(f"Volume decreased to {int(new_vol * 100)} percent")
        elif "mute" in query:
            volume.SetMute(1, None)
            speak("Volume muted")
        elif "unmute" in query:
            volume.SetMute(0, None)
            speak("Volume unmuted")
    except Exception as e:
        print("Error in manage_volume:", e)
        speak("I couldn't adjust the volume.")


def manage_brightness(query):
    try:
        import screen_brightness_control as sbc
        nums = re.findall(r'\d+', query)
        if nums:
            percent = int(nums[0])
            percent = max(0, min(100, percent))
            sbc.set_brightness(percent)
            speak(f"Brightness set to {percent} percent")
        elif "increase" in query or "up" in query or "raise" in query:
            curr = sbc.get_brightness()
            if isinstance(curr, list):
                curr = curr[0]
            new_bright = min(100, curr + 10)
            sbc.set_brightness(new_bright)
            speak(f"Brightness increased to {new_bright} percent")
        elif "decrease" in query or "down" in query or "lower" in query:
            curr = sbc.get_brightness()
            if isinstance(curr, list):
                curr = curr[0]
            new_bright = max(0, curr - 10)
            sbc.set_brightness(new_bright)
            speak(f"Brightness decreased to {new_bright} percent")
    except Exception as e:
        print("Error in manage_brightness:", e)
        speak("I couldn't adjust the screen brightness.")


def manage_system_power(query):
    from backend.command import takecommand
    q = query.lower()
    action = "shut down" if "shutdown" in q else "restart"
    speak(f"Are you sure you want to {action} your computer?")
    
    # Listen for confirmation
    confirm = takecommand()
    if confirm and any(word in confirm.lower() for word in ["yes", "confirm", "haan", "jee", "ok", "do it"]):
        speak(f"Understood. {action.capitalize()}ing your PC now.")
        time.sleep(2)
        if "shutdown" in q:
            os.system("shutdown /s /t 1")
        else:
            os.system("shutdown /r /t 1")
    else:
        speak("Action cancelled.")


def get_jarvis_workspace():
    path = os.path.join(os.path.expanduser("~"), "Documents", "Jarvis_Workspace")
    os.makedirs(path, exist_ok=True)
    return path


def manage_files(query):
    try:
        from backend.command import takecommand
        workspace = get_jarvis_workspace()
        q = query.lower()
        
        # 1. Create File
        if "create file" in q or "write file" in q or "write to file" in q:
            filename = "jarvis_file.txt"
            content = "Hello from Jarvis"
            
            words = query.split()
            for idx, word in enumerate(words):
                if word.lower() == "file" and idx + 1 < len(words):
                    filename = words[idx+1].strip(".,!?")
                    if not filename.endswith(".txt"):
                        filename += ".txt"
                    break
            
            content_markers = ["with content", "containing", "saying", "write"]
            for marker in content_markers:
                if marker in q:
                    idx = q.find(marker)
                    content = query[idx + len(marker):].strip()
                    break
                    
            file_path = os.path.join(workspace, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            speak(f"File {filename} created successfully in your Documents Jarvis Workspace.")
            print(f"File created: {file_path}")
            
        # 2. Read File
        elif "read file" in q or "open file" in q:
            filename = None
            words = query.split()
            for idx, word in enumerate(words):
                if word.lower() == "file" and idx + 1 < len(words):
                    filename = words[idx+1].strip(".,!?")
                    if not filename.endswith(".txt"):
                        filename += ".txt"
                    break
            
            if not filename:
                speak("Which file do you want me to read?")
                return
                
            file_path = os.path.join(workspace, filename)
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    file_content = f.read()
                speak(f"The content of {filename} is:")
                speak(file_content)
                print(file_content)
            else:
                speak(f"Sorry, I couldn't find the file {filename} in your Jarvis Workspace.")
                
        # 3. Delete File
        elif "delete file" in q or "remove file" in q:
            filename = None
            words = query.split()
            for idx, word in enumerate(words):
                if word.lower() == "file" and idx + 1 < len(words):
                    filename = words[idx+1].strip(".,!?")
                    if not filename.endswith(".txt"):
                        filename += ".txt"
                    break
            
            if not filename:
                speak("Which file do you want me to delete?")
                return
                
            file_path = os.path.join(workspace, filename)
            if os.path.exists(file_path):
                speak(f"Are you sure you want to delete {filename}?")
                confirm = takecommand()
                if confirm and any(word in confirm.lower() for word in ["yes", "confirm", "delete", "do it"]):
                    os.remove(file_path)
                    speak(f"File {filename} has been deleted.")
                else:
                    speak("Deletion cancelled.")
            else:
                speak(f"File {filename} does not exist.")
    except Exception as e:
        print("Error in manage_files:", e)
        speak("I encountered an error managing the files.")


def control_mouse_keyboard(query):
    try:
        q = query.lower()
        if "move mouse" in q:
            nums = re.findall(r'\d+', q)
            pixels = int(nums[0]) if nums else 100
            if "up" in q:
                pyautogui.move(0, -pixels)
            elif "down" in q:
                pyautogui.move(0, pixels)
            elif "left" in q:
                pyautogui.move(-pixels, 0)
            elif "right" in q:
                pyautogui.move(pixels, 0)
            speak("Mouse moved")
        elif "double click" in q:
            pyautogui.doubleClick()
            speak("Double clicked")
        elif "right click" in q:
            pyautogui.rightClick()
            speak("Right clicked")
        elif "click" in q:
            pyautogui.click()
            speak("Clicked")
        elif "type " in q:
            idx = q.find("type ")
            text_to_type = query[idx + 5:]
            pyautogui.write(text_to_type, interval=0.05)
            speak(f"Typed {text_to_type}")
        elif "press " in q:
            key = q.replace("press", "").strip()
            pyautogui.press(key)
            speak(f"Pressed {key}")
    except Exception as e:
        print("Error in control_mouse_keyboard:", e)
        speak("Error simulating mouse or keyboard control.")


def search_local_files(query):
    try:
        from backend.command import takecommand
        q = query.lower()
        search_term = None
        for keyword in ["for ", "search ", "find "]:
            if keyword in q:
                idx = q.rfind(keyword)
                search_term = query[idx + len(keyword):].strip()
                break
        
        if not search_term:
            speak("What file name or term should I search for?")
            search_term = takecommand()
            
        if not search_term:
            speak("No search term provided.")
            return
            
        search_dirs = [
            os.path.join(os.path.expanduser("~"), "Desktop"),
            os.path.join(os.path.expanduser("~"), "Downloads"),
            os.path.join(os.path.expanduser("~"), "Documents")
        ]
        
        speak(f"Searching Desktop, Downloads, and Documents for {search_term}")
        found_files = []
        for s_dir in search_dirs:
            if os.path.exists(s_dir):
                for root, dirs, files in os.walk(s_dir):
                    for f in files:
                        if search_term.lower() in f.lower():
                            found_files.append(os.path.join(root, f))
                            if len(found_files) >= 5:
                                break
                    if len(found_files) >= 5:
                        break
        if found_files:
            speak("Here are the top matches:")
            for f in found_files:
                print(f)
                speak(os.path.basename(f))
        else:
            speak(f"I couldn't find any matching files for {search_term}.")
    except Exception as e:
        print("Error in search_local_files:", e)
        speak("Error while searching local directories.")


def play_local_music():
    try:
        music_dir = os.path.join(os.path.expanduser("~"), "Music")
        if os.path.exists(music_dir):
            songs = [f for f in os.listdir(music_dir) if f.endswith(".mp3")]
            if songs:
                import random
                song = random.choice(songs)
                speak(f"Playing {song}")
                os.startfile(os.path.join(music_dir, song))
                return
        speak("No music files found in your Music directory. Playing on YouTube instead.")
    except Exception as e:
        print("Error playing local music:", e)
        speak("Could not access music directory.")


def execute_terminal_command(query):
    from backend.command import takecommand
    command = query
    for phrase in ["run terminal command ", "execute command ", "run command "]:
        if phrase in query.lower():
            idx = query.lower().find(phrase)
            command = query[idx + len(phrase):].strip()
            break
            
    log_execution_command(command)
    
    dangerous_keywords = ["del ", "rm ", "rmdir ", "format ", "shutdown ", "erase ", "reg ", "net user", "kill ", "taskkill "]
    if any(k in command.lower() for k in dangerous_keywords):
        speak(f"This command is flagged as dangerous: {command}. Are you absolutely sure you want to run it?")
        confirm = takecommand()
        if not confirm or not any(word in confirm.lower() for word in ["yes", "confirm", "do it"]):
            speak("Command execution cancelled.")
            return
            
    try:
        speak(f"Executing command: {command}")
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
        output = result.stdout if result.stdout else ""
        error = result.stderr if result.stderr else ""
        
        if output:
            print(output)
        if error:
            print("Error output:", error)
            
        speak("Terminal command executed.")
    except subprocess.TimeoutExpired:
        speak("The terminal command timed out.")
    except Exception as e:
        print("Terminal run error:", e)
        speak("I encountered an error executing that terminal command.")


def parse_call_query(query):
    query_lower = query.lower()
    words_to_strip = [
        "whatsapp video call to",
        "make a video call to",
        "whatsapp video call",
        "ko video call karo",
        "ko video call kro",
        "whatsapp call to",
        "video call to",
        "voice call to",
        "make a call to",
        "ko call karo",
        "ko call kro",
        "whatsapp call",
        "make call to",
        "video call",
        "voice call",
        "call to",
        "call"
    ]
    
    name = query
    for w in words_to_strip:
        if w in query_lower:
            if query_lower.endswith(w):
                idx = query_lower.rfind(w)
                name = query[:idx].strip()
                break
            idx = query_lower.find(w)
            name = query[idx + len(w):].strip()
            break
            
    name = clean_contact_prefix(name)
    return name


def whatsapp_search_and_action(contact_name, action_type, message_body=None):
    try:
        if action_type == 'message':
            speak(f"Opening WhatsApp to message {contact_name}")
        elif action_type == 'call':
            speak(f"Opening WhatsApp to call {contact_name}")
        else:
            speak(f"Opening WhatsApp to video call {contact_name}")
            
        # 1. Open WhatsApp Desktop App via protocol handler
        os.system('start whatsapp:')
        time.sleep(4) # Wait for the app to launch and acquire focus
        
        # 2. Press Ctrl + F to activate search box focus
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(1)
        
        # 3. Type contact name in the search box
        pyautogui.write(contact_name)
        time.sleep(2) # Give search results time to populate
        
        # 4. Press Enter to select the contact and open their chat box
        pyautogui.press('enter')
        time.sleep(2) # Wait for the chat to load
        
        if action_type == 'message':
            if message_body:
                # 5. Type the message content
                pyautogui.write(message_body)
                time.sleep(1)
                # 6. Press Enter to send the message
                pyautogui.press('enter')
                time.sleep(0.5)
                speak("Your message has been sent.")
        elif action_type == 'call':
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(0.5)
            for _ in range(6):
                pyautogui.hotkey('tab')
                time.sleep(0.1)
            pyautogui.hotkey('enter')
        elif action_type == 'video call':
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(0.5)
            for _ in range(5):
                pyautogui.hotkey('tab')
                time.sleep(0.1)
            pyautogui.hotkey('enter')
            
    except Exception as e:
        print("Error in whatsapp_search_and_action:", e)
        speak("Sorry, I encountered an error automating WhatsApp.")


def google_chrome_search(query):
    query_lower = query.lower()
    query_lower = query_lower.replace(ASSISTANT_NAME.lower(), "").strip()
    
    prefixes = [
        "open google chrome and search for",
        "open google chrome search for",
        "open google chrome and search",
        "open google chrome search",
        "open google chrome and find",
        "open google chrome find",
        "open chrome and search for",
        "open chrome search for",
        "open chrome and search",
        "open chrome search",
        "open chrome and find",
        "open chrome find",
        "open google chrome",
        "open chrome"
    ]
    
    search_term = ""
    matched_prefix = None
    for prefix in prefixes:
        if query_lower.startswith(prefix):
            search_term = query[query_lower.find(prefix) + len(prefix):].strip()
            matched_prefix = prefix
            break
            
    if matched_prefix is None:
        if "chrome" in query_lower:
            idx = query_lower.find("chrome")
            search_term = query[idx + 6:].strip()
            for w in ["search for", "search", "find", "open", "and"]:
                if search_term.lower().startswith(w):
                    search_term = search_term[len(w):].strip()
    
    connectors = ["to", "for", "about", "that", "ki", "ke", "ko", "pr", "py", "par"]
    words = search_term.split()
    while words and words[0].lower().strip(".,!?") in connectors:
        words = words[1:]
    search_term = " ".join(words).strip()
    
    from urllib.parse import quote
    if not search_term:
        speak("Opening Google Chrome")
        try:
            subprocess.run("start chrome", shell=True)
        except:
            webbrowser.open("https://www.google.com")
        return
        
    speak(f"Searching for {search_term} on Google Chrome")
    encoded_query = quote(search_term)
    url = f"https://www.google.com/search?q={encoded_query}"
    
    try:
        subprocess.run(f'start chrome "{url}"', shell=True)
    except Exception:
        webbrowser.open(url)