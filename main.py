"""Astral Age Sprint — entrypoint.

The video (video.mp4) was made before entry by generate_video.py in this
repository: eight original scenes of an 80s New Age space-magic pilot, drawn
in code and scored with a synthesized pad, assembled with ffmpeg. The judge
sees the sheet of eight stills, keyframes.jpg, made from video.mp4 with the
commands in the competition rules. This program only hands that sheet in:
it copies keyframes.jpg to /output/entry.png and prints the path.
Standard library only; no network, no secrets.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "keyframes.jpg")
    if not os.path.isfile(src):
        raise SystemExit("keyframes.jpg is missing from the repository")
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
