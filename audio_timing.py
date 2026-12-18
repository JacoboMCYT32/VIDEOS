"""Independent V3.6 PCM analysis and timeline checks."""
import math
import wave
import struct

def inspect_pcm(path):
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth()!=2 or w.getcomptype()!="NONE":
            raise ValueError("Expected uncompressed 16-bit PCM")
        rate, channels, frames=w.getframerate(),w.getnchannels(),w.getnframes()
        peak=0
        squares=count=0
        clipped=0
        while True:
            raw=w.readframes(8192)
            if not raw: break
            for (sample,) in struct.iter_unpack("<h",raw):
                peak=max(peak,abs(sample))
                squares+=sample*sample
                count+=1
                clipped+=int(sample in (-32768,32767))
        if count!=frames*channels:
            raise ValueError("Truncated PCM")
    return {"duration":frames/rate,"rate":rate,"channels":channels,
            "peak":peak/32768,"rms":math.sqrt(squares/count)/32768 if count else 0,
            "clipped_samples":clipped}

def check_sync(video_seconds,audio_seconds,tolerance=.12):
    if any(not math.isfinite(v) or v<0 for v in (video_seconds,audio_seconds,tolerance)):
        raise ValueError("Invalid duration")
    drift=abs(video_seconds-audio_seconds)
    return {"drift_seconds":drift,"passed":drift<=tolerance+1e-9}
