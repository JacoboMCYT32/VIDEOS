"""Deterministic V3.5 planning from measured narration durations."""
import math
from asset_catalog import load_catalog, validate_script

def plan_story(script, durations, fps=24, catalog=None):
    if type(fps) is not int or fps <= 0:
        raise ValueError("Invalid FPS")
    validate_script(script, load_catalog() if catalog is None else catalog)
    shots = script["shots"]
    if len(shots) < 3:
        raise ValueError("Story needs hook, development and ending")
    ids = [s["id"] for s in shots]
    if len(set(ids)) != len(ids) or set(ids) != set(durations):
        raise ValueError("Shot IDs and narration durations must match")
    timeline = []
    cursor = 0
    for i, shot in enumerate(shots):
        seconds = durations[shot["id"]]
        minimum = shot.get("min_seconds", 0)
        if any(isinstance(v, bool) or not isinstance(v, (int,float)) or not math.isfinite(v) or v < 0 for v in (seconds, minimum)):
            raise ValueError("Invalid shot duration")
        frames = max(1, math.ceil(max(seconds, minimum)*fps))
        timeline.append({**shot, "beat": "hook" if i == 0 else "ending" if i == len(shots)-1 else "development",
                         "start_frame": cursor, "frames": frames, "duration": frames/fps})
        cursor += frames
    if not 30*fps <= cursor <= 60*fps:
        raise ValueError("Short must last 30–60 seconds; revise narration")
    return {"id": script["id"], "fps": fps, "width":1080, "height":1920,
            "frames":cursor, "duration":cursor/fps, "shots":timeline}
