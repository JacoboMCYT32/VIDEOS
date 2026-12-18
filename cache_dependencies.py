"""Stage-specific deterministic cache keys. Callers supply actual content digests."""
import hashlib
import json

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def stage_keys(*,visual,audio,captions,assembly,voice_motion=None):
    image_key=digest({"schema":1,"visual":visual,"voice_motion":voice_motion})
    audio_key=digest({"schema":1,"audio":audio})
    caption_key=digest({"schema":1,"captions":captions})
    delivery_key=digest({"schema":1,"image":image_key,"audio":audio_key,"captions":caption_key,"assembly":assembly})
    return {"images":image_key,"audio":audio_key,"captions":caption_key,"delivery":delivery_key}
