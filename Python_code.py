import speech_recognition as sr
import serial
import time

print("Hello! Welcome to Delta. Made by Darsh, Jaden, Malhar, and Neev . Speak when I say 'Listening...'. Thank you.")

# create a global Recognizer instance for use in listen()
recognizer = sr.Recognizer()

def listen(timeout: float = 5.0, phrase_time_limit: float = 8.0) -> str:
    """
    Listen for a voice command using the global recognizer and the default microphone.
    Returns the recognized command as a lower-case string, or an empty string on failure.
    Falls back to text input if the microphone is unavailable.
    """
    global recognizer
    try:
        # Use the default microphone; adjust for ambient noise briefly
        with sr.Microphone() as mic:
            recognizer.adjust_for_ambient_noise(mic, duration=0.5)
            print("Listening...")
            audio = recognizer.listen(mic, timeout=timeout, phrase_time_limit=phrase_time_limit)
        try:
            cmd = recognizer.recognize_google(audio)
            cmd = cmd.lower().strip()
            print("Heard:", cmd)
            return cmd
        except sr.UnknownValueError:
            print("Heard:(incomprehensible)")
            return ""
        except sr.RequestError as e:
            print("Speech recognition service error:", e)
            return ""
    except Exception as e:
        # Microphone unavailable or other error — fall back to typed input
        print("Microphone not available or error:", e)
        try:
            return input("Type command: ").lower().strip()
        except Exception:
            return ""

# serial helper: initialize and send to Arduino (safe no-op if serial unavailable)
_serial = None

def init_arduino(port: str = None, baudrate: int = 9600, timeout: float = 1.0):
    """
    Initialize the serial connection to the Arduino and return the serial object.
    If port is None, the function will attempt to open a common default (COM3)
    — adjust the default port for your system as needed.
    """
    global _serial
    if _serial is not None:
        return _serial
    try:
        if port is None:
            port = "COM6"  # change to your Arduino port (e.g., "/dev/ttyACM0" on Linux)
        _serial = serial.Serial(port, baudrate, timeout=timeout)
        # Give Arduino time to reset after serial open
        time.sleep(2.0)
    except Exception as e:
        print("init_arduino: could not open serial port:", e)
        _serial = None
    return _serial

def send_to_arduino(msg: str, wait_ack: bool = True):
    """
    Send a message string to the Arduino over serial (appends newline).
    Returns True on success, False on failure. If serial is not available,
    this logs and returns False (previous behavior continues).
    """
    ser = _serial or init_arduino()
    if ser is None:
        print("send_to_arduino: serial not available; message not sent:", msg)
        return False
    try:
        data = (msg + "\n").encode("utf-8")
        ser.write(data)
        if wait_ack:
            # try to read a short acknowledgement line without blocking forever
            prev_timeout = getattr(ser, "timeout", None)
            ser.timeout = 2.0
            try:
                ack = ser.readline().decode("utf-8", errors="ignore").strip()
                # consider any non-empty line an ack
                return True if ack else True
            finally:
                if prev_timeout is not None:
                    ser.timeout = prev_timeout
        return True
    except Exception as e:
        print("send_to_arduino: error sending data:", e)
        return False

while True:
    command = listen()
    if not command:
        continue

    # Check for exit commands anywhere in the phrase
    if any(x in command for x in ("stop", "exit", "quit")):
        break

    # Check for other commands anywhere in the phrase
    if any(x in command for x in ("open", "type", "search", "close")):
        send_to_arduino(command, wait_ack=False)
        