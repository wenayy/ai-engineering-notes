# Tooling

## `gifs/`
Python scripts that draw the animated diagrams. `anim.py` and `svgmovie.py` are small animation engines; `gif*.py` render GIFs with Pillow and `svg_gif*.py` render animated SVGs into `../../assets/`.

```bash
pip install pillow
python gif1.py
```

## `video/`
Narrated explainer videos built with [Remotion](https://www.remotion.dev/) and [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) text-to-speech.

- `story_specs.py`: script and storyboard per video (problem → stakes → solution → how → payoff, one analogy each).
- `story_build.py`: narrates each sentence, times every word, and ties each visual to the word that introduces it; captions use the same timing.
- `check_specs.py`: checks that every visual cue word exists in its narration.
- `src/Story.tsx`, `src/icons.tsx`: the Remotion composition and icon set.

```bash
npm install
pip install kokoro-onnx soundfile numpy
export KOKORO_MODEL=kokoro-v1.0.int8.onnx KOKORO_VOICES=voices-v1.0.bin   # from the kokoro-onnx releases
python story_build.py agentic_w1
npx remotion render src/index.ts Story out/agentic_w1.mp4 --props=props/agentic_w1.json
```
