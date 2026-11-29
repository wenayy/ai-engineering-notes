"""Explainer-video pipeline (iart-ai explainer-video skill):
script (VO is the spine) -> per-sentence narration (Kokoro) -> word timing -> scene lengths derived from VO
-> every visual element keyed to the word that introduces it -> captions from the SAME timing array."""
import json, math, os, re, sys
import numpy as np, soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FPS, SR = 30, 24000
LEAD, GAP, TAIL = 0.35, 0.22, 0.75
PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ttscache")
PROPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "props")
os.makedirs(PROPS, exist_ok=True)
os.makedirs(PUB, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
VOICE, SPEED = "af_heart", 0.93

# written form -> how the narrator should say it (captions keep the written form)
SAY = [(r"\bUSB\b", "U S B"), (r"\bADK\b", "A D K"), (r"\bQA\b", "Q A"), (r"\bID\b", "I D"), (r"\bFastMCP\b", "Fast M C P"), (r"\bHTTP\b", "H T T P"), (r"\bXGBoost\b", "X G Boost"), (r"\b3B\b", "three B"),
       (r"\bcrew\.py\b", "crew dot py"), (r"\bmain\.cpp\b", "main dot C P P"), (r"\bRunner\.run\b", "Runner dot run"), (r"\b2023\b", "twenty twenty three"),
       (r"\bRAG\b", "rag"), (r"\bLLMs\b", "L L Ms"), (r"\bLLM\b", "L L M"), (r"\bQLoRA\b", "Q Lora"), (r"\bLoRA\b", "Lora"),
       (r"\bMRR\b", "M R R"), (r"\bnDCG\b", "N D C G"), (r"\bJSONL\b", "jason L"), (r"\bJSON\b", "jason"), (r"\bAPI\b", "A P I"),
       (r"\bGPU\b", "G P U"), (r"\bGPUs\b", "G P Us"), (r"\bMCP\b", "M C P"), (r"\bSDK\b", "S D K"), (r"\bUI\b", "U I"),
       (r"\bC\+\+", "C plus plus"), (r"\bGPT\b", "G P T"), (r"\bRSS\b", "R S S"), (r"\bnf4\b", "N F 4"), (r"\bOpenAI\b", "Open A I"),
       (r"\bHugging Face\b", "Hugging Face"), (r"\bt-SNE\b", "T snee"), (r"\bAI\b", "A I"), (r"\bCrewAI\b", "Crew A I"),
       (r"\bLangGraph\b", "Lang Graph"), (r"\bAutoGen\b", "Auto Gen"), (r"\bYAML\b", "yamel"), (r"\bSQL\b", "sequel"),
       (r"\bk\b", "K"), (r"\$(\d+)\.(\d+)", r"\1 dollars \2"), (r"\$(\d+)", r"\1 dollars"), (r"(\d+)X\b", r"\1 times"),
       (r"\bvs\b", "versus"), (r"\be\.g\.", "for example"),
       (r"\bIAM\b", "I A M"), (r"\bAWS\b", "A W S"), (r"\bS3\b", "S 3"), (r"\bSQS\b", "S Q S"), (r"\bOIDC\b", "O I D C"),
       (r"\bJWT\b", "J W T"), (r"\bECR\b", "E C R"), (r"\bARN\b", "A R N"), (r"\bGCP\b", "G C P"), (r"\bCI\b", "C I"),
       (r"\bHTTPS\b", "H T T P S"), (r"\bAPIs\b", "A P Is"), (r"\bFastAPI\b", "Fast A P I"), (r"\bLiteLLM\b", "Lite L L M"),
       (r"\bLangFuse\b", "Lang Fuse"), (r"\bAgentCore\b", "Agent Core"), (r"\bCloudFront\b", "Cloud Front"), (r"\bCloudWatch\b", "Cloud Watch"),
       (r"\bDynamoDB\b", "Dynamo D B"), (r"\bSageMaker\b", "Sage Maker"), (r"\bPydantic\b", "Pie dantic"), (r"\bamd64\b", "A M D 64")]

_k = None


def tts(text):
    global _k
    spoken = text
    for a, b in SAY:
        spoken = re.sub(a, b, spoken)
    key = re.sub(r"[^a-z0-9]+", "_", (VOICE + str(SPEED) + spoken).lower())[:150] + f"_{abs(hash(spoken)) % 10**8}"
    path = f"{CACHE}/{key}.npy"
    if os.path.exists(path):
        return np.load(path)
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.getenv("KOKORO_MODEL", "kokoro-v1.0.int8.onnx"), os.getenv("KOKORO_VOICES", "voices-v1.0.bin"))
    samples, sr = _k.create(spoken, voice=VOICE, speed=SPEED, lang="en-us")
    assert sr == SR
    samples = trim(samples)
    np.save(path, samples)
    return samples


def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - 600): min(len(x), idx[-1] + 1200)]


def sentences(vo):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", vo.strip()) if s.strip()]


def norm(w):
    return re.sub(r"[^a-z0-9$%]", "", w.lower())


def build(key, spec):
    t = 0.0
    audio, scenes_out, all_words = [], [], []
    for si, sc in enumerate(spec["scenes"]):
        sents = sentences(sc["vo"])
        st = LEAD
        parts = [np.zeros(int(LEAD * SR), dtype=np.float32)]
        words = []  # scene-local (word, start_s, end_s)
        for k, sent in enumerate(sents):
            a = tts(sent)
            d = len(a) / SR
            toks = sent.split()
            weights = [len(x) + 2 for x in toks]
            tot = sum(weights)
            cur = st
            for tok, wgt in zip(toks, weights):
                dd = d * wgt / tot
                words.append((tok, cur, cur + dd))
                cur += dd
            parts.append(a.astype(np.float32))
            st += d
            if k < len(sents) - 1:
                parts.append(np.zeros(int(GAP * SR), dtype=np.float32)); st += GAP
        hold = sc.get("hold", 0)
        length = st + TAIL + hold
        frames = math.ceil(length * FPS)
        parts.append(np.zeros(int((frames / FPS - st) * SR), dtype=np.float32))
        audio.append(np.concatenate(parts))
        start_f = round(t * FPS)

        def at_frame(spec_at, default=0):
            """'word' -> frame where that word is spoken (scene-local); 'word#2' second occurrence; float<1 -> fraction."""
            if spec_at is None:
                return default
            if isinstance(spec_at, (int, float)):
                return int(spec_at * frames) if spec_at <= 1 else int(spec_at)
            word, _, nth = spec_at.partition("#")
            nth = int(nth or 1)
            target = norm(word)
            seen = 0
            for (w, s, e) in words:
                if norm(w).startswith(target):
                    seen += 1
                    if seen == nth:
                        return max(0, int(s * FPS) - 3)
            raise ValueError(f"{key} scene {si}: word '{spec_at}' not found in VO: {sc['vo'][:60]}")

        out = {k: v for k, v in sc.items() if k not in ("vo",)}
        out.update(type=sc["type"], **{"from": start_f, "frames": frames})
        for lst in ("actors", "links", "flows", "pops", "items"):
            if lst in out:
                new = []
                for el in out[lst]:
                    el = dict(el)
                    el["atF"] = at_frame(el.pop("at", None), 0)
                    if "out" in el: el["outF"] = at_frame(el.pop("out"))
                    if "focus" in el: el["focusF"] = at_frame(el.pop("focus"))
                    if "dur" in el: el["durF"] = int(el.pop("dur") * FPS)
                    new.append(el)
                out[lst] = new
        for side in ("left", "right"):
            if side in out:
                d = dict(out[side]); d["atF"] = at_frame(d.pop("at", None), 0)
                d["items"] = [dict(text=i["text"], atF=at_frame(i.get("at"), d["atF"] + 10)) for i in d.get("items", [])]
                out[side] = d
        if "marks" in out:
            out["marks"] = [dict(m, atF=at_frame(m.get("at"), 0)) for m in out["marks"]]
        for fld in ("sub", "cta", "note"):
            if f"{fld}At" in out:
                out[f"{fld}F"] = at_frame(out.pop(f"{fld}At"))
        if sc["type"] == "hook":
            big = sc["big"].split()
            bw, cursor = [], 0
            for i, w in enumerate(big):
                f = None
                for j in range(cursor, len(words)):
                    if norm(words[j][0]) == norm(w) and norm(w):
                        f = max(0, int(words[j][1] * FPS) - 3); cursor = j + 1; break
                if f is None:
                    f = (bw[-1]["atF"] + 4) if bw else 4
                bw.append(dict(w=w, atF=f))
            out["bigWords"] = bw
        scenes_out.append(out)
        for (w, s, e) in words:
            all_words.append((w, start_f + int(s * FPS), start_f + int(e * FPS), si))
        t = (start_f + frames) / FPS

    # captions: <= ~74 chars (2 lines of ~42), break at sentence end / scene change
    cues, cur, chars = [], [], 0
    for i, (w, s, e, si) in enumerate(all_words):
        if cur and (chars + len(w) > 74 or si != cur[-1][3]):
            cues.append(cur); cur, chars = [], 0
        cur.append((w, s, e, si)); chars += len(w) + 1
        if w.endswith((".", "?", "!")) and chars > 30:
            cues.append(cur); cur, chars = [], 0
    if cur: cues.append(cur)
    cue_out = [dict(start=c[0][1], end=c[-1][2] + 6, words=[dict(w=w, s=s, e=e) for (w, s, e, _) in c]) for c in cues]
    for a, b in zip(cue_out, cue_out[1:]):
        a["end"] = min(a["end"], b["start"] - 1)

    wav = np.concatenate(audio)
    sf.write(f"{PUB}/{key}.wav", wav, SR)
    total = scenes_out[-1]["from"] + scenes_out[-1]["frames"]
    props = dict(title=spec["title"], accent=spec["accent"], audio=f"{key}.wav", scenes=scenes_out, cues=cue_out, durationInFrames=total)
    json.dump(props, open(os.path.join(PROPS, f"{key}.json"), "w"), indent=1)

    def ts(f):
        s = f / FPS
        return "%02d:%02d:%02d,%03d" % (s // 3600, s % 3600 // 60, s % 60, (s % 1) * 1000)
    with open(os.path.join(PROPS, f"{key}.srt"), "w") as fh:
        for n, c in enumerate(cue_out, 1):
            fh.write(f"{n}\n{ts(c['start'])} --> {ts(c['end'])}\n{' '.join(w['w'] for w in c['words'])}\n\n")
    words_n = sum(len(s["vo"].split()) for s in spec["scenes"])
    print(f"{key}: {total / FPS:.1f}s, {len(scenes_out)} scenes, {words_n} words, {len(cue_out)} captions")
    return props


if __name__ == "__main__":
    os.makedirs(PROPS, exist_ok=True)
    from prod_specs import VIDEOS   # includes every spec from story_specs
    for k in (sys.argv[1:] or VIDEOS):
        build(k, VIDEOS[k])
