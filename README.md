# ASCII-Pixel — Pixels to Characters

Convert ordinary videos into animated ASCII art while preserving the original RGB colours.

## 1. Requirements
- Python 3.9+
- A video file such as `eye.mp4`

## 2. Install packages
```bash
python -m pip install -r requirements.txt
```

## 3. Add your video
Copy your video into this project folder and name it `eye.mp4`.

## 4. Run
```bash
python colour_eye.py
```

You can also choose another video and change the character width:
```bash
python colour_eye.py --video my_video.mp4 --columns 110
```

## Controls
- `Space`: pause / resume
- `Q` or `Esc`: quit

## How it works
1. OpenCV reads video frames.
2. Each frame is resized to a character grid.
3. Pixel brightness selects an ASCII character.
4. Original pixel RGB values colour each character.
5. Pygame displays the frames as an animation.

## Files
- `colour_eye.py` — main application
- `requirements.txt` — Python dependencies
- `README.md` — project instructions
