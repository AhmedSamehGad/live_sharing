import cv2, socket, struct, pickle, threading, pyaudio, signal
from mss import mss
import numpy as np
import pyautogui

VIDEO_PORT = 9999
AUDIO_PORT = 9998
WIDTH, HEIGHT = 1280, 720
AUDIO_DEVICE_INDEX = 1
stop_flag = False

def handle_exit(sig, frame):
    global stop_flag
    stop_flag = True
    print("\nStopped")
signal.signal(signal.SIGINT, handle_exit)

def video_stream():
    global stop_flag
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("0.0.0.0", VIDEO_PORT))
    s.listen(1)
    conn, _ = s.accept()
    mon = {'top': 0, 'left': 0, 'width': WIDTH, 'height': HEIGHT}
    with mss() as sct:
        while not stop_flag:
            img = np.array(sct.grab(mon))
            x, y = pyautogui.position()
            cv2.circle(img, (x, y), 10, (255, 0, 0), -1)
            frame = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 60])[1]
            data = pickle.dumps(frame)
            conn.sendall(struct.pack("Q", len(data)) + data)
    conn.close()
    s.close()

def audio_stream():
    global stop_flag
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("0.0.0.0", AUDIO_PORT))
    s.listen(1)
    conn, _ = s.accept()
    p = pyaudio.PyAudio()
    try:
        stream = p.open(format=pyaudio.paInt16, channels=2, rate=44100, input=True, input_device_index=AUDIO_DEVICE_INDEX, frames_per_buffer=1024)
    except Exception as e:
        print("Audio init error:", e)
        conn.close(); s.close(); p.terminate(); return
    while not stop_flag:
        try:
            data = stream.read(1024, exception_on_overflow=False)
            conn.sendall(data)
        except:
            break
    stream.stop_stream(); stream.close(); p.terminate()
    conn.close(); s.close()

t1 = threading.Thread(target=video_stream)
t2 = threading.Thread(target=audio_stream)
t1.start(); t2.start()
t1.join(); t2.join()
print("Server stopped.")
