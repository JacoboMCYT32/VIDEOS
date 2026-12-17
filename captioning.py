"""Subtítulos por plano basados en fotogramas, no en duración teórica."""
from pathlib import Path

def timestamp(seconds, ass=False):
    units=100 if ass else 1000
    ticks=round(seconds*units)
    h,ticks=divmod(ticks,3600*units);m,ticks=divmod(ticks,60*units);s,rest=divmod(ticks,units)
    return f"{h}:{m:02}:{s:02}.{rest:02}" if ass else f"{h:02}:{m:02}:{s:02},{rest:03}"

def cues(data):
    fps=data["video"]["fps"];frame=0
    for shot in data["shots"]:
        end=frame+round(shot["duration"]*fps)
        if shot.get("caption"):
            caption_end=frame+shot.get("caption_end_frame",end-frame) if data.get("schema")==4 else end
            yield frame/fps,caption_end/fps,shot["caption"]
        frame=end

def write_captions(data,destination):
    """Devuelve las rutas SRT y ASS; None si no hay subtítulos."""
    entries=list(cues(data))
    if not entries:return None
    dest=Path(destination);srt=dest/"captions.srt";ass=dest/"captions.ass"
    srt.write_text("\n\n".join(f"{i}\n{timestamp(a)} --> {timestamp(b)}\n{txt}" for i,(a,b,txt) in enumerate(entries,1))+"\n",encoding="utf-8")
    w,h=data["video"]["width"],data["video"]["height"]
    size=round(min(w*.067,h*.043));outline=max(2,round(size*.10));margin=round(h*.18)
    header=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Default,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},1,2,{round(w*.08)},{round(w*.08)},{margin},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    ass.write_text(header+"\n".join(f"Dialogue: 0,{timestamp(a,True)},{timestamp(b,True)},Default,,0,0,0,,{txt}" for a,b,txt in entries)+"\n",encoding="utf-8")
    return srt,ass
