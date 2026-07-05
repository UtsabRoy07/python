from gtts import gTTS
import os
from playsound import playsound
import time

names = ['Pikachu', 'Bubu', 'Dona']
folder = 'Audio'
filenames = []

if not os.path.exists(folder):
    os.makedirs(folder)

for i, name in enumerate(names):
    mytext = f"Good evening, {name}. Just thinking of you fills my heart with warmth."
    tts = gTTS(text=mytext, lang='en', slow=False)
    filename = os.path.join(folder, f"greeting_{i+1}_{name}.mp3")
    tts.save(filename)
    filenames.append(filename)

for file in filenames:
    print(f"Playing: {file}")
    playsound(file)
    time.sleep(1)
