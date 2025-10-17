import cv2, socket, struct, pickle, threading, pyaudio, signal

VIDEO_PORT = 9999
AUDIO_PORT = 9998
stop_flag = False

def handle_exit(sig, frame):
    global stop_flag
    stop_flag = True
    print("\nStopped")
signal.signal(signal.SIGINT, handle_exit)

def receive_video():
    global stop_flag
    c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    c.connect(("127.0.0.1", VIDEO_PORT))
    data = b""
    size = struct.calcsize("Q")
    while not stop_flag:
        try:
            while len(data) < size:
                packet = c.recv(4096)
                if not packet: return
                data += packet
            packed = data[:size]
            data = data[size:]
            msg_size = struct.unpack("Q", packed)[0]
            while len(data) < msg_size:
                data += c.recv(4096)
            frame_data = data[:msg_size]
            data = data[msg_size:]
            frame = pickle.loads(frame_data)
            frame = cv2.imdecode(frame, cv2.IMREAD_COLOR)
            cv2.imshow("Live Stream", frame)
            if cv2.waitKey(1) == 13:
                break
        except:
            break
    c.close()
    cv2.destroyAllWindows()

def receive_audio():
    global stop_flag
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=2, rate=44100, output=True, frames_per_buffer=1024)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect(("127.0.0.1", AUDIO_PORT))
    while not stop_flag:
        try:
            data = s.recv(1024)
            if not data: break
            stream.write(data)
        except:
            break
    stream.stop_stream(); stream.close(); p.terminate(); s.close()

t1 = threading.Thread(target=receive_video)
t2 = threading.Thread(target=receive_audio)
t1.start(); t2.start()
t1.join(); t2.join()
cv2.destroyAllWindows()
print("Client stopped.")
