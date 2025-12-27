import threading
import sys
import time
import pyaudio
import matplotlib.pyplot as plt
import wave
import speech_recognition as sr
from speech_recognition import AudioData
import numpy as np


stop_event = threading.Event()


def wait_for_enter():
    input("Press Enter to Stop Recording...")
    stop_event.set()
    
def spinner():
    spinner_chars = '|/-\\' 
    idx = 0
    while not stop_event.is_set():
        sys.stdout.write('\rRecording...' + spinner_chars[idx % len(spinner_chars)])
        sys.stdout.flush()
        idx += 1
        time.sleep(0.1)
    sys.stdout.write('\rRecording stopped.          \n')
    
def record_until_enter():
    p = pyaudio.PyAudio()
    format = pyaudio.paInt16
    channels = 1
    rate = 16000
    frams_per_buffer = 1024
    #---
    stream = p.open(format=format, channels=channels, rate=rate, input=True, frames_per_buffer=frams_per_buffer)
    frames = []
    #---
    threading.Thread(target=wait_for_enter).start()
    threading.Thread(target=spinner).start()
    #---
    while not stop_event.is_set():
        try:
            data = stream.read(frams_per_buffer)
            frames.append(data)
        except Exception as e:
            print('Error reading stream:', e)
            break
    stream.stop_stream()
    stream.close()
    sample_width = p.get_sample_size(format)
    p.terminate()
    audio_data = b''.join(frames)
    return audio_data, rate, sample_width
def save_audio(data, rate, width, filename="audio.wav"):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)
    print(f"Saved! {filename}")
    
def transcribe_audio(data, rate, width, filename="transcription.wav"):
    r = sr.Recognizer()
    audio = AudioData(data, rate, width)
    try:
        text = r.recognize_google(audio)
    except sr.UnknownValueError as e:
        text = f"API error: {e}"
    print("Transcription", text)
    with open(filename, "w") as f:
        f.write(text)
    print(f"Saved: {filename}")
def show_wavefrom(data, rate):
    sampl = np.frombuffer(data, dtype=np.int16)
    time_axis = np.linspace(0, len(sampl) / rate, num=len(sampl))
    plt.plot(time_axis, sampl)
    plt.title("Audio Wave Form")
    plt.xlabel('Time (s)')
    plt.ylabel('Amplitude')
    plt.tight_layout()
    plt.show()
    
def main():
    print("Start Speaking, Press Enter to Stop")
    audioata, rate, width = record_until_enter()
    save_audio(audioata, rate, width)
    transcribe_audio(audioata, rate, width)
    show_wavefrom(audioata, rate)

if __name__ == '__main__':
    main()
    