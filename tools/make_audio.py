"""
Makes the placeholder music and sound effects: two songs in the MOD tracker
format, and short WAV sound effects. Run it from the project folder:

    python tools/make_audio.py

It overwrites the files in audio/, so once you replace any with real audio,
don't run this again (or remove that file's section below first).

Everything here is synthesized from scratch: a plucked-string guitar
(Karplus-Strong), a bass, a reedy harmonica, and a brushed snare.
"""

import math
import os
import random
import struct
import wave

AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio')

# MOD samples play back at 8363 Hz on the note C-2
MOD_RATE = 8363


# ---- Instruments --------------------------------------------------------------

def to_signed_bytes(samples, peak=110):
    top = max(max(abs(value) for value in samples), 1e-9)
    return bytes((int(round(value / top * peak)) & 0xFF) for value in samples)


def pluck(frequency, seconds, decay, smoothing):
    """A plucked string (Karplus-Strong)."""
    random.seed(int(frequency * 10))
    period = int(round(MOD_RATE / frequency))
    line = [random.uniform(-1, 1) for _ in range(period)]
    output = []

    for index in range(int(MOD_RATE * seconds)):
        value = line[index % period]
        following = line[(index + 1) % period]
        line[index % period] = decay * ((1 - smoothing) * value + smoothing * following)
        output.append(value)

    return output


def guitar():
    return to_signed_bytes(pluck(261.63, 1.6, 0.996, 0.5))


def bass():
    samples = pluck(130.81, 1.6, 0.994, 0.7)
    # Round off the attack a little and warm it up with a low sine
    for index in range(len(samples)):
        samples[index] += 0.5 * math.sin(2 * math.pi * 130.81 * index / MOD_RATE) * math.exp(-index / 6000)
    return to_signed_bytes(samples)


def harmonica():
    """A reedy tone: a short attack, then a looped section that sustains."""
    period = 32     # samples per cycle, about C4
    harmonics = (1.0, 0.55, 0.45, 0.25, 0.18, 0.1)

    def cycle_value(position):
        return sum(level * math.sin(2 * math.pi * (h + 1) * position / period) for h, level in enumerate(harmonics))

    attack_length = 416
    loop_length = period * 32
    samples = []

    for index in range(attack_length + loop_length):
        level = min(index / attack_length, 1.0)
        samples.append(level * cycle_value(index % period))

    return to_signed_bytes(samples, 100), attack_length, loop_length


def brush():
    random.seed(4)
    samples = []
    previous = 0.0

    for index in range(int(MOD_RATE * 0.14)):
        noise = random.uniform(-1, 1)
        previous = 0.6 * previous + 0.4 * noise
        samples.append(previous * math.exp(-index / 350))

    return to_signed_bytes(samples, 90)


# ---- MOD writing ----------------------------------------------------------------

PERIODS = {
    1: [856, 808, 762, 720, 678, 640, 604, 570, 538, 508, 480, 453],
    2: [428, 404, 381, 360, 339, 320, 302, 285, 269, 254, 240, 226],
    3: [214, 202, 190, 180, 170, 160, 151, 143, 135, 127, 120, 113],
}
NOTE_NAMES = ['C-', 'C#', 'D-', 'D#', 'E-', 'F-', 'F#', 'G-', 'G#', 'A-', 'A#', 'B-']

GUITAR, BASS, HARMONICA, BRUSH = 1, 2, 3, 4


def period_of(note):
    """'A-2' or 'G#1' to a MOD period."""
    return PERIODS[int(note[2])][NOTE_NAMES.index(note[:2])]


class Pattern:
    def __init__(self):
        self.rows = [[(0, 0, 0, 0) for _ in range(4)] for _ in range(64)]

    def note(self, row, channel, note, sample, effect=0, parameter=0):
        self.rows[row][channel] = (period_of(note), sample, effect, parameter)

    def effect(self, row, channel, effect, parameter):
        period, sample, _, _ = self.rows[row][channel]
        self.rows[row][channel] = (period, sample, effect, parameter)

    def rest(self, row, channel):
        self.effect(row, channel, 0xC, 0)       # volume to 0

    def encode(self):
        data = bytearray()

        for row in self.rows:
            for period, sample, effect, parameter in row:
                data += bytes([(sample & 0xF0) | (period >> 8), period & 0xFF,
                               ((sample & 0x0F) << 4) | effect, parameter])

        return bytes(data)


def write_mod(name, title, patterns, order):
    samples = {
        GUITAR: ('guitar', guitar(), 48, 0, 0),
        BASS: ('bass', bass(), 56, 0, 0),
        BRUSH: ('brush', brush(), 22, 0, 0),
    }
    harmonica_data, loop_start, loop_length = harmonica()
    samples[HARMONICA] = ('harmonica', harmonica_data, 34, loop_start, loop_length)

    data = bytearray(title.encode('ascii')[:20].ljust(20, b'\0'))

    for number in range(1, 32):
        if number in samples:
            sample_name, sample_data, volume, repeat_start, repeat_length = samples[number]
            length = len(sample_data) // 2
            data += sample_name.encode('ascii').ljust(22, b'\0')
            data += struct.pack('>HBBHH', length, 0, volume, repeat_start // 2, max(repeat_length // 2, 1))
        else:
            data += bytes(22) + struct.pack('>HBBHH', 0, 0, 0, 0, 1)

    data += bytes([len(order), 127])
    data += bytes(order).ljust(128, b'\0')
    data += b'M.K.'

    for pattern in patterns:
        data += pattern.encode()

    for number in range(1, 32):
        if number in samples:
            sample_data = samples[number][1]
            data += sample_data[:len(sample_data) // 2 * 2]

    with open(os.path.join(AUDIO, name + '.mod'), 'wb') as mod_file:
        mod_file.write(data)


# ---- The songs ---------------------------------------------------------------------

# Fingerpicking patterns: eight notes per bar, one every two rows
PICKING = {
    'Am': ['A-1', 'E-2', 'A-2', 'C-3', 'E-2', 'A-2', 'C-3', 'A-2'],
    'F': ['F-1', 'C-2', 'F-2', 'A-2', 'C-2', 'F-2', 'A-2', 'F-2'],
    'C': ['C-1', 'G-1', 'C-2', 'E-2', 'G-1', 'C-2', 'E-2', 'C-2'],
    'G': ['G-1', 'D-2', 'G-2', 'B-2', 'D-2', 'G-2', 'B-2', 'G-2'],
    'Dm': ['D-1', 'A-1', 'D-2', 'F-2', 'A-1', 'D-2', 'F-2', 'D-2'],
    'E': ['E-1', 'B-1', 'E-2', 'G#2', 'B-1', 'E-2', 'G#2', 'E-2'],
}

# Bass: root on beat 1, fifth on beat 3
BASS_NOTES = {
    'Am': ('A-1', 'E-1'), 'F': ('F-1', 'C-1'), 'C': ('C-1', 'G-1'), 'G': ('G-1', 'D-1'),
    'Dm': ('D-1', 'A-1'), 'E': ('E-1', 'B-1'),
}


def trail_pattern(chords, melody=(), first=False):
    """Four bars of 16 rows. melody is a list of (bar, row, note or None for a rest)."""
    pattern = Pattern()

    for bar, chord in enumerate(chords):
        base = bar * 16

        for step, note in enumerate(PICKING[chord]):
            pattern.note(base + step * 2, 0, note, GUITAR)

        root, fifth = BASS_NOTES[chord]
        pattern.note(base, 1, root, BASS)
        pattern.note(base + 8, 1, fifth, BASS)
        pattern.note(base + 4, 2, 'C-2', BRUSH)
        pattern.note(base + 12, 2, 'C-2', BRUSH)

    for bar, row, note in melody:
        if note:
            pattern.note(bar * 16 + row, 3, note, HARMONICA, 0x4, 0x34)     # with a little vibrato
        else:
            pattern.rest(bar * 16 + row, 3)

    if first:
        pattern.effect(0, 1, 0xF, 100)      # 100 beats per minute

    return pattern


def make_trail_song():
    intro = trail_pattern(['Am', 'F', 'C', 'G'], first=True)
    verse = trail_pattern(['Am', 'F', 'C', 'G'], [
        (0, 0, 'E-3'), (0, 8, 'D-3'), (0, 12, 'C-3'),
        (1, 0, 'C-3'), (1, 8, 'A-2'), (1, 14, None),
        (2, 0, 'G-2'), (2, 6, 'E-2'), (2, 8, 'G-2'), (2, 14, None),
        (3, 0, 'D-3'), (3, 12, 'B-2'),
    ])
    bridge = trail_pattern(['Am', 'Dm', 'E', 'Am'], [
        (0, 0, 'A-2'), (0, 4, 'C-3'), (0, 8, 'E-3'),
        (1, 0, 'F-3'), (1, 8, 'E-3'), (1, 12, 'D-3'),
        (2, 0, 'E-3'), (2, 8, 'B-2'), (2, 12, 'G#2'),
        (3, 0, 'A-2'), (3, 12, None),
    ])
    write_mod('long15', 'The Long 15', [intro, verse, bridge], [0, 1, 0, 2])


def make_title_song():
    """Slow and lonely: strummed chords down the Am-G-F-E progression, harmonica over the top."""
    strums = {
        'Am': ['A-1', 'E-2', 'A-2', 'C-3'], 'G': ['G-1', 'D-2', 'G-2', 'B-2'],
        'F': ['F-1', 'C-2', 'F-2', 'A-2'], 'E': ['E-1', 'B-1', 'E-2', 'G#2'],
    }
    bass_notes = {'Am': 'A-1', 'G': 'G-1', 'F': 'F-1', 'E': 'E-1'}

    def campfire_pattern(melody, first=False):
        pattern = Pattern()

        for bar, chord in enumerate(['Am', 'G', 'F', 'E']):
            base = bar * 16

            for step, note in enumerate(strums[chord]):
                pattern.note(base + step, 0, note, GUITAR)

            for step, note in enumerate(strums[chord][1:]):
                pattern.note(base + 10 + step, 0, note, GUITAR)

            pattern.note(base, 1, bass_notes[chord], BASS)

        for bar, row, note in melody:
            if note:
                pattern.note(bar * 16 + row, 3, note, HARMONICA, 0x4, 0x33)
            else:
                pattern.rest(bar * 16 + row, 3)

        if first:
            pattern.effect(0, 1, 0xF, 72)
            pattern.effect(0, 2, 0xF, 6)

        return pattern

    first = campfire_pattern([
        (0, 4, 'E-3'), (0, 12, 'D-3'),
        (1, 0, 'D-3'), (1, 8, 'B-2'), (1, 14, None),
        (2, 4, 'C-3'), (2, 12, 'A-2'),
        (3, 0, 'G#2'), (3, 8, 'B-2'), (3, 14, None),
    ], first=True)
    second = campfire_pattern([
        (0, 4, 'A-2'), (0, 8, 'C-3'), (0, 12, 'E-3'),
        (1, 0, 'D-3'), (1, 12, None),
        (2, 4, 'C-3'), (2, 8, 'B-2'), (2, 12, 'A-2'),
        (3, 0, 'B-2'), (3, 8, 'G#2'), (3, 12, None),
    ])
    write_mod('campfire', 'Campfire', [first, second], [0, 1])


# ---- Sound effects ----------------------------------------------------------------

SFX_RATE = 16000


def write_wav(name, samples):
    top = max(max(abs(value) for value in samples), 1e-9)

    with wave.open(os.path.join(AUDIO, name + '.wav'), 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(1)
        wav_file.setframerate(SFX_RATE)
        wav_file.writeframes(bytes(int(128 + value / top * 110) for value in samples))


def tone(frequency, seconds, shape='square', decay=None):
    output = []

    for index in range(int(SFX_RATE * seconds)):
        phase = (frequency * index / SFX_RATE) % 1.0
        value = (1.0 if phase < 0.5 else -1.0) if shape == 'square' else math.sin(2 * math.pi * phase)
        envelope = math.exp(-index / (decay * SFX_RATE)) if decay else 1.0
        output.append(value * envelope)

    return output


def silence(seconds):
    return [0.0] * int(SFX_RATE * seconds)


def mix(*tracks):
    length = max(len(track) for track in tracks)
    return [sum(track[index] if index < len(track) else 0.0 for track in tracks) for index in range(length)]


def pluck_sfx(frequency, seconds):
    random.seed(int(frequency))
    period = max(int(round(SFX_RATE / frequency)), 2)
    line = [random.uniform(-1, 1) for _ in range(period)]
    output = []

    for index in range(int(SFX_RATE * seconds)):
        value = line[index % period]
        line[index % period] = 0.996 * 0.5 * (value + line[(index + 1) % period])
        output.append(value)

    return output


def make_sound_effects():
    # Pip-Boy menu click and confirm
    write_wav('blip', tone(1400, 0.035, decay=0.012))
    write_wav('select', tone(900, 0.035, decay=0.02) + tone(1350, 0.05, decay=0.025))

    # Caps clinking together
    clink = mix(tone(2600, 0.12, 'sine', 0.03), tone(3900, 0.12, 'sine', 0.02), tone(5200, 0.1, 'sine', 0.015))
    write_wav('caps', mix(clink, silence(0.05) + clink))

    # A gunshot: a crack of noise and a low thump
    random.seed(9)
    crack = []
    smooth = 0.0

    for index in range(int(SFX_RATE * 0.45)):
        smooth = 0.5 * smooth + 0.5 * random.uniform(-1, 1)
        crack.append(smooth * math.exp(-index / (0.06 * SFX_RATE)))

    write_wav('gunshot', mix(crack, [0.8 * value for value in tone(70, 0.3, 'sine', 0.08)]))

    # A radio alert for events
    write_wav('alert', tone(660, 0.08, decay=0.2) + silence(0.03) + tone(880, 0.12, decay=0.15))

    # Geiger counter crackle
    random.seed(12)
    geiger = silence(0.6)

    for _ in range(40):
        start = random.randint(0, len(geiger) - 40)
        for offset in range(30):
            geiger[start + offset] += random.uniform(-1, 1) * math.exp(-offset / 6)

    write_wav('geiger', geiger)

    # A funeral bell
    bell = mix(*(
        [level * value for value in tone(frequency, 1.8, 'sine', length)]
        for frequency, level, length in ((196, 1.0, 0.7), (392, 0.5, 0.5), (466, 0.35, 0.35), (587, 0.25, 0.25))
    ))
    write_wav('toll', bell)

    # Jingles: a plucked arpeggio for arriving somewhere, and a longer one for New Vegas
    def arpeggio(notes, gap, tail):
        parts = [silence(gap * index) + pluck_sfx(frequency, tail) for index, frequency in enumerate(notes)]
        return mix(*parts)

    write_wav('arrive', arpeggio([392.0, 493.9, 587.3], 0.12, 0.8))
    write_wav('victory', arpeggio([261.6, 329.6, 392.0, 523.3, 659.3], 0.14, 1.4))


if __name__ == '__main__':
    os.makedirs(AUDIO, exist_ok=True)
    make_trail_song()
    make_title_song()
    make_sound_effects()
    print('Placeholder audio written to audio/')
