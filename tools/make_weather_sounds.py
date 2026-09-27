"""
Makes the weather sounds in web/assets/audio/:

    thunder.wav   a rolling rumble with a crack at the start, played after lightning
    rain.wav      rain on the road and the wagon canvas, made to loop seamlessly

Run it from the project folder:

    python tools/make_weather_sounds.py

Everything is synthesized from noise, so once you replace either file with a real
recording, don't run this again (or remove that sound below first).
"""

import math
import os
import random
import wave

AUDIO_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'audio')
RATE = 22050


def write_wav(name, samples, peak=0.9):
    top = max(max(abs(value) for value in samples), 1e-9)

    with wave.open(os.path.join(AUDIO_OUT, name + '.wav'), 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(RATE)
        frames = bytearray()
        for value in samples:
            level = int(max(-1.0, min(1.0, value / top * peak)) * 32767)
            frames += level.to_bytes(2, 'little', signed=True)
        wav_file.writeframes(bytes(frames))


def low_pass(samples, amount):
    """A simple one-pole filter: amount near 1 keeps only the low rumble."""
    output = []
    level = 0.0
    for value in samples:
        level = amount * level + (1 - amount) * value
        output.append(level)
    return output


def thunder():
    random.seed(7)
    seconds = 3.6
    count = int(RATE * seconds)
    noise = [random.uniform(-1, 1) for _ in range(count)]
    rumble = low_pass(low_pass(noise, 0.985), 0.97)
    crack = low_pass(noise, 0.6)
    output = []

    for index in range(count):
        t = index / RATE
        # The crack, then a swell of rumble that rolls in waves as it dies away
        crack_level = math.exp(-t / 0.08) * 0.35
        swell = min(t / 0.25, 1) * math.exp(-t / 1.3) * (0.75 + 0.25 * math.sin(t * 7.3) * math.sin(t * 2.1 + 1))
        output.append(crack[index] * crack_level + rumble[index] * swell * 9)

    return output


def rain():
    random.seed(11)
    seconds = 4.0
    count = int(RATE * seconds)
    # A hiss of fine rain, and drops pattering on canvas and puddles
    hiss = low_pass([random.uniform(-1, 1) for _ in range(count)], 0.55)
    output = [value * 0.35 for value in hiss]

    for _ in range(900):
        start = random.randint(0, count - 1)
        loud = random.uniform(0.2, 1.0)
        pitch = random.uniform(0.3, 0.8)
        for offset in range(220):
            index = (start + offset) % count             # wraps around, so the loop has no seam
            output[index] += loud * math.exp(-offset / 30) * math.sin(offset * pitch)

    output = low_pass(output, 0.3)

    # Fade the loop's ends into each other so it repeats without a click
    fade = int(RATE * 0.05)
    for index in range(fade):
        mix = index / fade
        output[index] = output[index] * mix + output[count - fade + index] * (1 - mix)

    return output[:count - fade]


if __name__ == '__main__':
    os.makedirs(AUDIO_OUT, exist_ok=True)
    write_wav('thunder', thunder())
    write_wav('rain', rain(), peak=0.6)
    print('Weather sounds written to web/assets/audio/')
