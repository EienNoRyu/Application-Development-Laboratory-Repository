import re
import sys
import time
from datetime import datetime, timedelta
import keyboard
import pyautogui


def get_current_active_window_title() -> str:
    """Detects the real-time active window title across different Operating Systems."""
    try:
        # Cross-platform check using PyAutoGUI's built-in window mechanics
        active_window = pyautogui.getActiveWindow()
        if active_window and hasattr(active_window, "title") and active_window.title:
            return active_window.title
    except Exception:
        pass

    # Platform-specific native fallbacks
    if sys.platform.startswith("win"):
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            return win32gui.GetWindowText(hwnd)
        except ImportError:
            pass
    elif sys.platform.startswith("linux"):
        import os
        try:
            # Uses xdotool to grab the active window name natively on Linux
            return os.popen("xdotool getactivewindow getwindowname").read().strip()
        except Exception:
            pass
            
    return "Unknown Window (Could not intercept title metadata)"


def send_key_with_sonar(key: str, text: str = None):
    """Sonar phase: Intercepts the focused window in real-time, then optionally types text and triggers key."""
    # 1. Ping the active environment to find exactly who has window focus
    active_target = get_current_active_window_title()
    
    # 2. Reverberate the 'sonar wave' back to the terminal
    if text:
        print(f"\n[SONAR ECHO] Typing text then keypress '{key}' successfully caught by window:")
        print(f"   \"{active_target}\"")
        print(f"   Text to type: \"{text}\"")
    else:
        print(f"\n[SONAR ECHO] Keypress '{key}' successfully caught by window:")
        print(f"   \"{active_target}\"")
    
    # 3. Optionally type the provided text first
    if text:
        # Small pause to ensure focus is stable, then type the text
        time.sleep(0.1)
        pyautogui.write(text)
        # Brief pause after typing before sending the key
        time.sleep(0.15)
    
    # 4. Fire the hardware key instruction
    pyautogui.press(key)


def run_countdown(target_datetime: datetime, key: str, text: str = None):
    """Displays an in-place live countdown timer in the terminal."""
    print(f"\nTarget execution time: {target_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"CRITICAL: Click inside your browser tab/target window before the timer ends!\n")

    while True:
        now = datetime.now()
        remaining = target_datetime - now
        total_seconds = int(remaining.total_seconds())

        if total_seconds <= 0:
            break

        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        sys.stdout.write(f"\rTime remaining: {hours:02d}h {minutes:02d}m {seconds:02d}s")
        sys.stdout.flush()
        time.sleep(1)

    sys.stdout.write("\rTime remaining: 00h 00m 00s\n")
    sys.stdout.flush()
    
    # Fire sonar key tracking (with optional text)
    send_key_with_sonar(key, text)


def parse_duration_string(duration_str: str) -> datetime:
    """Parses natural text input like '5 secs', '10 mins', '2 hours'."""
    clean_str = duration_str.lower().strip()
    hours_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:h|hr|hour|hours)', clean_str)
    minutes_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:m|min|mins|minute|minutes)', clean_str)
    seconds_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:s|sec|secs|second|seconds)', clean_str)
    
    if not (hours_match or minutes_match or seconds_match):
        if clean_str.replace('.', '', 1).isdigit():
            return datetime.now() + timedelta(minutes=float(clean_str))
        else:
            print("Error: Could not understand the time format.")
            sys.exit(1)

    total_seconds = 0.0
    if hours_match:
        total_seconds += float(hours_match.group(1)) * 3600
    if minutes_match:
        total_seconds += float(minutes_match.group(1)) * 60
    if seconds_match:
        total_seconds += float(seconds_match.group(1))
    return datetime.now() + timedelta(seconds=total_seconds)


def get_exact_time_target() -> datetime:
    """Prompts user for an exact clock time."""
    target_time_str = input("Enter exact target time (24-hour format HH:MM or HH:MM:SS): ").strip()
    now = datetime.now()
    try:
        parsed_time = datetime.strptime(target_time_str, "%H:%M:%S").time()
    except ValueError:
        try:
            parsed_time = datetime.strptime(target_time_str, "%H:%M").time()
        except ValueError:
            print("Error: Time format must be 'HH:MM' or 'HH:MM:SS'.")
            sys.exit(1)
    target_datetime = datetime.combine(now.date(), parsed_time)
    if target_datetime < now:
        target_datetime += timedelta(days=1)
    return target_datetime


# ==========================================
# MAIN EXECUTION INTERFACE
# ==========================================
if __name__ == "__main__":
    print("=== Custom Key Scheduler ===")
    print("1. Countdown Duration (e.g., '5 mins', '30 secs')")
    print("2. Exact Clock Time (e.g., '15:30')")
    
    choice = input("Select an option (1 or 2): ").strip()

    if choice == "1":
        user_input = input("Enter how long to wait (e.g., 5 mins, 30 secs): ")
    elif choice == "2":
        target_time = get_exact_time_target()
    else:
        print("Invalid option. Exiting.")
        sys.exit(1)

    # Key Capture Mode Selection
    print("\nHow would you like to specify the key?")
    print("1. Press the physical key on your keyboard right now")
    print("2. Type the name of the key manually")
    key_choice = input("Select option (1 or 2): ").strip()

    KEY_TO_SEND = ""
    if key_choice == "1":
        print("\n[RECORDS ON KEYPRESS] Press any key on your keyboard now...")
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN:
            KEY_TO_SEND = event.name
        print(f"Registered physical key: '{KEY_TO_SEND}'")
    elif key_choice == "2":
        KEY_TO_SEND = input("Enter key name (e.g. enter, space, f5, tab): ").strip().lower()
    else:
        print("Invalid option. Exiting.")
        sys.exit(1)

    if not KEY_TO_SEND:
        print("Error: Valid key selection required.")
        sys.exit(1)

    # Optional text to type before the keystroke
    print("\nDo you want to type any text before sending the keystroke?")
    print("1. Yes - type text, then send the key")
    print("2. No  - send only the keystroke")
    text_choice = input("Select option (1 or 2): ").strip()

    TEXT_TO_TYPE = None
    if text_choice == "1":
        TEXT_TO_TYPE = input("Enter the exact text to type (then the key will be pressed): ")
        if not TEXT_TO_TYPE:
            print("No text entered. Proceeding with keystroke only.")
            TEXT_TO_TYPE = None
        else:
            print(f"Text registered: \"{TEXT_TO_TYPE}\"")
    elif text_choice == "2":
        print("Proceeding with keystroke only (no text).")
    else:
        print("Invalid option. Defaulting to keystroke only.")
        TEXT_TO_TYPE = None

    # Calculate target time for countdowns right before launch
    if choice == "1":
        target_time = parse_duration_string(user_input)

    # Start countdown loop
    run_countdown(target_time, KEY_TO_SEND, TEXT_TO_TYPE)