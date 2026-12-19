"""Generate episode dialogue using the approved Lewis Subtle profile."""
import json
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
import onnxruntime as rt

models = Path(sys.argv[1])
settings = json.loads(Path("policy.json").read_text())["voice"]
options = rt.SessionOptions()
options.intra_op_num_threads = 4
session = rt.InferenceSession(str(models / "kokoro-v1.0.onnx"), options,
                              providers=["CPUExecutionProvider"])
voices = str(models / "voices-v1.0.bin")
kokoro = Kokoro.from_session(session, voices)
with np.load(voices) as samples:
    style = samples[settings["base"]].copy()
    fraction = settings["prosody_mix"]
    style[..., 128:] = ((1 - fraction) * style[..., 128:] +
                        fraction * samples[settings["accent"]][..., 128:])

durations = {}
lines = json.loads(Path("lines.json").read_text())
for i, line in enumerate(lines):
    text = line.get("performance", line["text"])
    pace = "question" if "?" in text else "long" if len(text) > 65 else "short"
    beat = line.get("beat", "story")
    speed = line.get("speed", settings[pace] * {"hook": .99, "turn": .95, "cta": .96}.get(beat, 1.0))
    audio, rate = kokoro.create(text, style, speed, lang=settings["language"],
                                clause_pause=line.get("clause_pause", .13 if "beat" in line else .04),
                                sentence_pause=line.get("sentence_pause", .26 if "beat" in line else .1))
    active = np.flatnonzero(abs(audio) > .004)
    if rate != 24000 or len(active) < 560:
        raise ValueError(f"Invalid narration in line {i}")
    audio = audio[max(0, active[0]-660):active[-1]+1600].copy()
    audio[:240] *= np.linspace(0, 1, 240)
    audio[-560:] *= np.linspace(1, 0, 560)
    audio *= min(.85/abs(audio).max(), .087/np.mean(audio*audio)**.5)
    sf.write(f"vo/l{i}.wav", audio, rate)
    durations[str(i)] = len(audio)/rate
    print(i, settings['id'], speed, text, flush=True)
Path("vo/dur.json").write_text(json.dumps(durations))
