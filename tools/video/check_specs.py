import numpy as np, story_build as sb, story_specs as ss, sys
sb.tts = lambda text: np.zeros(int(len(text) * 0.06 * sb.SR), dtype=np.float32)
import soundfile, json
sb.sf.write = lambda *a, **k: None
real_dump = json.dump
sb.json.dump = lambda *a, **k: None
bad = 0
for k, v in ss.VIDEOS.items():
    for si in range(len(v["scenes"])):
        try:
            sb.build(k, dict(v, scenes=[v["scenes"][si]]))
        except ValueError as e:
            print("MISSING:", k, "scene", si, str(e).split(":")[1][:60]); bad += 1
print("problems:", bad)
