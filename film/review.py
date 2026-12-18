"""Decode the export and sample each layout interval for visual review."""
import json
import subprocess
import sys
from pathlib import Path
from fractions import Fraction
import cv2
import numpy as np
from studio.balance import check

def require(test, message):
    if not test:
        raise ValueError(message)

def review(path):
    episode = Path(__file__).parent / "episodes" / path.parent.name
    rows = json.loads((episode / "layouts.json").read_text())
    policy = json.loads((episode.parents[1] / "studio/policy.json").read_text())
    lines = json.loads((episode / "lines.json").read_text())
    require(" ".join((episode / "script.txt").read_text().split()) ==
            " ".join(" ".join(line["text"] for line in lines).split()), "Script mismatch")
    lengths = json.loads(path.with_name("timeline.json").read_text())["len"]
    counts = [round(x*24) for x in lengths]
    require(len(lines) == len(counts), "Timing count mismatch")
    check(rows, counts, policy["min_fullscreen_share"])
    streams = json.loads(subprocess.check_output(
        ["ffprobe","-v","error","-show_streams","-of","json",path]))["streams"]
    v, a = [next(s for s in streams if s["codec_type"] == kind) for kind in ("video","audio")]
    require((v["width"],v["height"],v["codec_name"],Fraction(v["avg_frame_rate"])) ==
            (1080,1920,"h264",24), "Video format")
    require((a["codec_name"],int(a["sample_rate"])) == ("aac",48000), "Audio format")
    require(int(v["nb_frames"]) == sum(counts) and
            abs(float(a["duration"])-sum(counts)/24) <= 1/24, "A/V duration")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",path,"-f","null","-"],check=True)
    folder = path.with_name(path.stem + "_review")
    folder.mkdir(exist_ok=True)
    cap = cv2.VideoCapture(str(path))
    start = 0
    for i,(row,n) in enumerate(zip(rows, counts)):
        cuts = [0,n]
        if len(row)==5:
            cuts.insert(1, sum(frame/n < row[2] for frame in range(n)))
        tiles=[]
        for lo,hi in zip(cuts,cuts[1:]):
            require(hi > lo, "Empty layout interval")
            frames=[]
            for offset in (lo,(lo+hi)//2,hi-1):
                cap.set(cv2.CAP_PROP_POS_FRAMES,start+offset)
                ok,img=cap.read()
                require(ok, f"Decode shot {i}")
                tile=cv2.resize(img,(360,640),interpolation=cv2.INTER_AREA)
                tile=cv2.copyMakeBorder(tile,0,36,0,0,cv2.BORDER_CONSTANT)
                cv2.putText(tile,f"{i:02}   {(start+offset)/24:.2f} s   f{start+offset}",
                            (10,665),cv2.FONT_HERSHEY_SIMPLEX,.6,(250,250,250),1,cv2.LINE_AA)
                frames.append(tile)
            tiles.append(np.hstack(frames))
        require(cv2.imwrite(str(folder/f"{i:03}.jpg"),np.vstack(tiles)), "Write review")
        start+=n
    cap.release()
    print(f"Review {len(rows)} sheets in {folder}. Watch and listen to the complete export.")

if __name__ == "__main__":
    review(Path(sys.argv[1]).absolute())
