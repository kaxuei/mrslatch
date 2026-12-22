#!/bin/sh
# Films every scene of episode 1, adds the sound and saves out/episode1.mp4. Run build.sh, plates.py and plates_ep1.py first.
set -e
for i in 0 1 2 3 4; do python3 ep1.py $i; done
python3 ep1mix.py
for i in 0 1 2 3 4; do echo "file 'ep1_$i.mp4'"; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -c copy out/ep1_v.mp4
python3 -c "import mux;mux.mux('out/ep1_v.mp4','out/ep1.wav','out/episode1.mp4',-15.6)"
