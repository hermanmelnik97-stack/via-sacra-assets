"""Validate the actual frame allocation, including changes within shots."""
import json
import math
from pathlib import Path

FULL = {"full", "diagonal", "city", "canopy"}

def check(rows, frames, minimum):
    if not 0 <= minimum <= 1 or len(rows) != len(frames) or not frames:
        raise ValueError("Check policy and layout count")
    full = 0
    for i, (row, n) in enumerate(zip(rows, frames)):
        if len(row) not in (2, 5) or n <= 0:
            raise ValueError(f"Invalid shot {i}")
        first = n
        if len(row) == 5:
            if not 0 < row[2] < 1:
                raise ValueError(f"Invalid cut in shot {i}")
            first = sum(frame / n < row[2] for frame in range(n))
            if row[3] in FULL:
                full += n - first
        if row[0] in FULL:
            full += first
    total = sum(frames)
    print(f"Full screen {full}/{total} frames ({full/total:.2%}), minimum {minimum:.2%}")
    if full / total < minimum:
        raise ValueError(f"Need {math.ceil(total*minimum)-full} more full-screen frames. Review layouts.json.")
    return full

if __name__ == '__main__':
    from timing import nf, pieces
    def read(name):
        return json.loads(Path(name + '.json').read_text())
    lines = read('lines')
    policy = read('policy')
    if not len(nf) == len(lines) == len(pieces):
        raise ValueError("Mismatched timing, narration and caption counts")
    if any(line.get('voice', policy['voice']['id']) != policy['voice']['id'] for line in lines):
        raise ValueError("Episode voice differs from studio policy")
    if ' '.join(line['text'] for line in lines) != ' '.join(Path('script.txt').read_text().split()):
        raise ValueError('Narration differs from approved script')
    check(read('layouts'), nf, policy['min_fullscreen_share'])
