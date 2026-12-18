"""Phrase-level SRT from measured intervals, not guessed speech alignment."""
import math

def timestamp(ms):
    h,ms=divmod(ms,3600000)
    m,ms=divmod(ms,60000)
    s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def render_srt(cues):
    blocks=[]
    previous=0
    for i,cue in enumerate(cues,1):
        a,b=cue["start"],cue["end"]
        if not all(math.isfinite(x) and x>=0 for x in (a,b)):
            raise ValueError("Invalid cue time")
        start,end=round(a*1000),round(b*1000)
        text=cue["text"].strip()
        if start<previous or end<=start or not text or "\n\n" in text.replace("\r\n","\n"):
            raise ValueError("Invalid or overlapping cue")
        blocks.append(f"{i}\n{timestamp(start)} --> {timestamp(end)}\n{text}")
        previous=end
    return "\n\n".join(blocks)+("\n" if blocks else "")
