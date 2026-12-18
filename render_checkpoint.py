"""Atomic frame checkpoints with content verification."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

def file_digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1048576),b""):
            h.update(block)
    return h.hexdigest()

def atomic_json(path,data):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".checkpoint-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            json.dump(data,f,sort_keys=True,allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def inspect_frames(directory,expected,checkpoint,key):
    """Return reusable and missing frame names; never trust unrecorded files."""
    root=Path(directory)
    try:
        data=json.loads(Path(checkpoint).read_text(encoding="utf-8"))
        records=data.get("frames",{}) if data.get("key")==key else {}
        if not isinstance(records,dict):
            records={}
    except (OSError,ValueError,AttributeError):
        records={}
    reusable=[]
    missing=[]
    for name in expected:
        if not isinstance(name,str) or Path(name).name!=name or name in (".",".."):
            raise ValueError("Invalid frame name")
        path=root/name
        try:
            valid=not path.is_symlink() and path.is_file() and path.stat().st_size>0 and records.get(name)==file_digest(path)
        except OSError:
            valid=False
        (reusable if valid else missing).append(name)
    return {"reusable":reusable,"missing":missing}
