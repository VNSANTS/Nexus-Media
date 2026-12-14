"""Offline after the first model download. All cue times are seconds."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
import wave

import numpy as np

SR = 22050
REV = "58a8b9408e89ae616f72cdef2df05ebce43aa58d"
BASE = f"https://huggingface.co/rhasspy/piper-voices/resolve/{REV}/pt/pt_BR/faber/medium/"
MODEL = "pt_BR-faber-medium.onnx"


def voice_model():
    directory = Path(sys.prefix) if sys.prefix != sys.base_prefix else Path.home() / ".cache" / "nexus"
    directory.mkdir(parents=True, exist_ok=True)
    for suffix, expected in [
        ("", "75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc"),
        (".json", "6b6801319e5a70aa4d75c63343515f55d1cd671ecd1ac511586bc16216812261"),
    ]:
        dest = directory / (MODEL + suffix)
        temp = dest.with_suffix(dest.suffix + ".part")
        path = dest if dest.exists() else temp
        if path == temp:
            with urllib.request.urlopen(BASE + dest.name, timeout=90) as src, temp.open("wb") as dst:
                while block := src.read(1 << 20):
                    dst.write(block)
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"SHA256 incorreto em {path}")
        if path == temp:
            temp.replace(dest)
    return directory / MODEL


def narrate(lines):
    from piper_tts import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(voice_model())
    for line in lines:
        speed = 1.34
        for attempt in range(3):
            config = SynthesisConfig(length_scale=speed, noise_scale=.5, noise_w_scale=.333)
            signal = np.concatenate([c.audio_float_array for c in voice.synthesize(line, config)])
            active = np.flatnonzero(np.abs(signal) > .009)
            if not len(active):
                raise ValueError("Fala sem áudio")
            signal = signal[max(0, active[0]-900):active[-1]+1800]
            if len(signal) <= 3.55*SR:
                break
            speed *= 3.38*SR/len(signal)
            if speed < .74:
                raise ValueError(f"Encurte a fala: {line}")
        else:
            raise ValueError(f"Fala longa: {line}")
        signal = signal - signal.mean()
        gain = .16 / np.sqrt(np.mean(signal**2))
        yield .85*np.tanh(signal*gain/.85)


def make(lines, folder):
    if len(lines) != 8 or not all(s.strip() for s in lines):
        raise ValueError("Forneça oito falas não vazias")
    folder = Path(folder)
    rng = np.random.default_rng(728)
    mix = np.zeros((32*SR, 2))
    tau = np.pi*2

    def add(start, samples, pan=0):
        i = round(start*SR)
        dest = mix[i:i+len(samples)]
        dest += samples[:len(dest), None] * np.sqrt([1-pan, 1+pan])

    def clock(length):
        return np.arange(round(length*SR))/SR

    def chime(start, note, amp, pan, decay):
        t = clock(4*decay)
        f = tau*440*2**((note-69)/12)
        y = sum(a*np.sin(f*k*t)*np.exp(-t*k**.5/decay)
                for a,k in [(1,1),(.46,2.007),(.21,2.74),(.14,4.09),(.05,5.4)])
        add(start, amp*y*np.minimum(t*150,1),pan)

    # D minor, suspended second over the final low A.
    for i, chord in enumerate([(38,57,65),(34,53,62),(41,57,64),(36,55,62),
                               (34,53,60),(38,57,65),(33,52,62),(33,58,64)]):
        t = clock(5)
        env = np.sin(np.pi*t/5)**1.3
        for j, n in enumerate(chord):
            f = tau*440*2**((n-69)/12)
            y = np.sin(f*t)+.51*np.sin(2.003*f*t)+.19*np.sin(3*f*t)
            add(i*4, env*y*(.047 if j==0 else .019), [0,-.55,.55][j])
        if i < 6:
            chime(4*i+3.17,chord[2]+12,.027,.41,.8)
    # Water and wood.
    for pan in (-.68,.68):
        t = clock(32)
        wash = np.convolve(rng.normal(size=len(t)), np.ones(17)/17, "same")
        add(0, wash*(.017+.021*np.sin(t*.84+pan)**2),pan)
    for i in range(8):
        t = clock(.25)
        step = (.11*np.sin(tau*(147-95*t)*t)+.05*rng.normal(size=len(t)))*np.exp(-27*t)
        add(8.22+.385*i, step, (-1)**i*.24)

    chime(.04,50,.139,-.2,2)
    for i in range(3):
        chime(12.45+i*1.14,74,.067,.48,.63)
        chime(20.52+i*1.14,81,.053,-.48,.66)
    t = clock(3.7)
    add(24, .052*np.sin(tau*(73*t+14*t*t))*(t/3.7)**3)
    chime(27.99,38,.14,0,1.2)
    chime(31.28,74,.072,.5,.79)
    times = []
    for i, speech in enumerate(narrate(lines)):
        start = 4*i+.25
        add(start, speech)
        add(start+.096, .064*speech,-.48)
        add(start+.168, .046*speech,.48)
        times.append(dict(start=start, duration=round(len(speech)/SR,4)))
    mix[:222] *= np.linspace(0,1,222)[:,None]
    mix[-5512:] *= np.linspace(1,0,5512)[:,None]
    pcm = (31000*np.tanh(mix*1.39)).astype("<i2")
    with wave.open(str(folder/"mix.wav"),"wb") as out:
        out.setparams((2,2,SR,len(pcm),"NONE","not compressed"))
        out.writeframes(pcm.tobytes())
    (folder/"voice.json").write_text(json.dumps(times,indent=2),encoding="utf-8")
