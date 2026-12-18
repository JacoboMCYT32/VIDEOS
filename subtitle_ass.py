"""ASS captions for vertical delivery, using measured cue intervals."""
from subtitle_timing import render_srt

def ass_time(cs):
    h,cs=divmod(cs,360000)
    m,cs=divmod(cs,6000)
    s,cs=divmod(cs,100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"

def render_ass(cues):
    cues=list(cues)
    render_srt(cues)
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,58,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,100,180,340,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines=[]
    previous=0
    for cue in cues:
        start,end=round(cue["start"]*100),round(cue["end"]*100)
        if start<previous or end<=start:
            raise ValueError("Cue too short or overlapping at ASS precision")
        text=cue["text"].strip()
        if any(c in text for c in "{}\\"):
            raise ValueError("Unsupported ASS control characters")
        text=text.replace("\r\n","\n").replace("\r","\n").replace("\n",r"\N")
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{text}")
        previous=end
    return header+"\n".join(lines)+"\n"
