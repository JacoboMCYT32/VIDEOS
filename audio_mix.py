"""PCM mixing with voice-driven ducking, independent of video FPS."""
import math

def mix_samples(voice, music, rate, music_gain=.25, duck_gain=.25,
                attack=.03, release=.25, threshold=.02):
    if rate<=0 or attack<=0 or release<=0:
        raise ValueError("Invalid timing")
    if not all(math.isfinite(x) and 0<=x<=1 for x in (music_gain,duck_gain,threshold)):
        raise ValueError("Invalid gain")
    if len(voice)!=len(music):
        raise ValueError("Tracks must be aligned and equally long")
    envelope=1.0
    out=[]
    for v,m in zip(voice,music):
        if not all(math.isfinite(x) and -1<=x<=1 for x in (v,m)):
            raise ValueError("Expected normalized PCM")
        target=duck_gain if abs(v)>=threshold else 1.0
        alpha=math.exp(-1/(rate*(attack if target<envelope else release)))
        envelope=target+(envelope-target)*alpha
        out.append(v+m*music_gain*envelope)
    peak=max((abs(x) for x in out),default=0)
    gain=min(1,.98/peak) if peak else 1
    return [x*gain for x in out]
