"""Build a numbered episode in an isolated workspace."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FILM = Path(__file__).resolve().parent
STUDIO = FILM / "studio"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", help="e.g. 003")
    parser.add_argument("action", choices=["check", "still", "catalog", "video"])
    parser.add_argument("--out", type=Path, default=FILM.parent / "build")
    parser.add_argument("--models", type=Path, default=Path(os.environ.get("KOKORO_DIR", FILM.parent / ".models")))
    parser.add_argument("--shots", type=int, nargs="+", help="preview selected shots, starting at zero")
    parser.add_argument("--plate", choices=["04", "06"], help="Render an approved standalone still")
    args = parser.parse_args()
    if args.plate and (args.action != 'still' or args.shots or args.episode != {'04':'001','06':'003'}[args.plate]):
        parser.error("Use 001 still --plate 04 or 003 still --plate 06")
    matches = [p for p in (FILM / 'episodes').iterdir() if p.name.split('-')[0] == args.episode and (p/'layouts.json').exists()]
    if len(matches) != 1:
        parser.error("Choose one numbered episode")
    episode = matches[0]
    spec = json.loads((episode / "build.json").read_text())
    if args.action == 'catalog' and not spec.get('catalog'):
        parser.error("Use 002 catalog for the layout contact sheet")
    if args.action == 'video':
        for name in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            if not (args.models / name).is_file():
                parser.error(f"Specify --models directory containing {name}")
    dest = args.out.resolve() / episode.name
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        work = Path(tmp)
        for folder in (STUDIO, episode):
            for file in folder.iterdir():
                if file.suffix in ('.py', '.txt', '.sh', '.json', '.c'):
                    shutil.copyfile(file, work/file.name)
        (work/'src').symlink_to(FILM.parent, target_is_directory=True)
        for d in ['vo', 'seg', 'art', 'cast', 'still']:
            (work/d).mkdir()
        def run(*cmd):
            subprocess.run(cmd, check=True, cwd=work)
        def py(name,*params):
            run(sys.executable, name+'.py', *params)
        if args.action == 'video':
            py('voice', args.models.resolve())
        else:
            shutil.copyfile(work/'durations.json', work/'vo/dur.json')
        py('balance')
        if args.action == 'check':
            return
        run("gcc","-O3","-shared","-fPIC","-o","blend.so","blend.c","-lm")
        for stage in spec['art']:
            py(stage)
        if args.plate:
            py("plate", args.plate)
        elif args.action == "video":
            py('music')
            py('film','all')
            run('bash','merge.sh')
        elif args.action == 'catalog':
            py('catalog')
        else:
            py('film','still', *map(str,args.shots or []))
        for pattern in ('*.mp4', 'still/*.jpg', 'ViaSacra_Layouts.jpg', 'captions.srt','timeline.json','vo/dur.json'):
            for path in work.glob(pattern):
                if args.action != 'video' and path.name in ('captions.srt','timeline.json','dur.json'):
                    continue
                path.replace(dest/path.name)
    print(dest)

if __name__ == "__main__":
    main()
