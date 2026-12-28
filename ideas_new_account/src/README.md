# How the four pictures were made

Blender as a Python package, free, no graphics card. From this folder:

```bash
python3 -m venv v && v/bin/pip install bpy        # version 5.3.1 was used
K=1.6667 SPP=96 v/bin/python egg2.py -- "$PWD/egg.png"
python3 grade.py egg.png egg.jpg                  # brighter colours, needs numpy and Pillow
```

`K` is the size (1 = 432 x 768, 2.5 = 1080 x 1920) and `SPP` the quality. `BORDER=1` on `egg2.py` draws only the part that moves, which is how a film frame was timed. `N=48 F0=0 F1=48` on `spin.py` draws one full turn, 48 pictures. The calendar needs the font TeX Gyre Schola Bold.

| Frame, full size | Seconds |
|---|---|
| Egg, moving part only, 32 samples | 33.5 |
| Shadow, whole picture, 24 samples | 20.2 |
