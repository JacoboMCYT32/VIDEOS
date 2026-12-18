"""Sample-aligned mono effect placement; final mastering is separate."""
import math

def place_effects(frame_count, rate, events, assets):
    if not isinstance(frame_count,int) or frame_count<0 or not isinstance(rate,int) or rate<=0:
        raise ValueError("Invalid timeline")
    track=[0.0]*frame_count
    for event in events:
        start=event["start"]
        gain=event.get("gain",1.0)
        if not math.isfinite(start) or start<0 or not math.isfinite(gain) or not 0<=gain<=1:
            raise ValueError("Invalid effect timing or gain")
        asset=assets[event["asset"]]
        if asset["rate"]!=rate:
            raise ValueError("Resample effect before placement")
        offset=round(start*rate)
        samples=asset["samples"]
        if offset+len(samples)>frame_count:
            raise ValueError("Effect extends beyond timeline")
        for i,sample in enumerate(samples):
            if not math.isfinite(sample) or abs(sample)>1:
                raise ValueError("Expected normalized PCM")
            track[offset+i]+=sample*gain
    return track
