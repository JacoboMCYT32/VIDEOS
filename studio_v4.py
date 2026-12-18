"""V4 production preflight prototype. Does not launch a renderer."""
import argparse
import json
import math
import shutil
from pathlib import Path

PROFILES={"preview":{"width":540,"height":960,"fps":25},
          "cinema":{"width":1080,"height":1920,"fps":25}}

def preflight(project, output, profile, seconds, seconds_per_frame=None, bytes_per_frame=None):
    if profile not in PROFILES or not math.isfinite(seconds) or not 30<=seconds<=60:
        raise ValueError("Invalid profile or duration")
    project=Path(project)
    output=Path(output)
    p=PROFILES[profile].copy()
    frames=math.ceil(seconds*p["fps"])
    checks={"script":(project/"script.json").is_file(),"ffmpeg":bool(shutil.which("ffmpeg"))}
    for value in (seconds_per_frame,bytes_per_frame):
        if value is not None and (not math.isfinite(value) or value<=0):
            raise ValueError("Invalid benchmark")
    ancestor=output.resolve()
    while not ancestor.exists():
        ancestor=ancestor.parent
    free=shutil.disk_usage(ancestor).free
    estimate=None if bytes_per_frame is None else math.ceil(frames*bytes_per_frame)
    return {"profile":p,"frames":frames,"duration":seconds,"checks":checks,
            "free_bytes":free,"estimated_frame_bytes":estimate,
            "estimated_capture_seconds":None if seconds_per_frame is None else frames*seconds_per_frame,
            "preflight_passed":all(checks.values()) and (estimate is None or free>=estimate),
            "render_approved":False,"limitations":["Browser, assets, audio and renderer compatibility require separate checks","Estimates exclude setup, audio and assembly"]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--output",required=True)
    parser.add_argument("--profile",choices=PROFILES,default="preview")
    parser.add_argument("--seconds",type=float,default=60)
    parser.add_argument("--seconds-per-frame",type=float)
    parser.add_argument("--bytes-per-frame",type=float)
    args=parser.parse_args()
    report=preflight(args.project,args.output,args.profile,args.seconds,args.seconds_per_frame,args.bytes_per_frame)
    print(json.dumps(report,indent=2))
    return 0 if report["preflight_passed"] else 1

if __name__=="__main__":
    raise SystemExit(main())
