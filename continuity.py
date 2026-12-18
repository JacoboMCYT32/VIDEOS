"""Explicit continuity state across adjacent shots."""
def continuity_warnings(shots):
    warnings=[]
    previous=None
    for shot in shots:
        start=shot.get("continuity_start",{})
        end=shot.get("continuity_end",{})
        if previous is not None and not shot.get("continuity_reset",False):
            for key in sorted(previous.keys() & start.keys()):
                if previous[key]!=start[key]:
                    warnings.append({"shot":shot["id"],"field":key,"expected":previous[key],"actual":start[key]})
        previous=end
    return warnings
