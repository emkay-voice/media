import os
import ovos_skill_jamband as J
import ovos_skill_jamband.listen as L
f = L.recordings_folder()
str({"logs": J._dbg, "folder": str(f), "files": os.listdir(f) if f.exists() else None})
