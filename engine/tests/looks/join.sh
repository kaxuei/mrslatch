#!/bin/sh
# join.sh frames_folder sound.wav out.mp4 python : makes a phone-ready video, pixels kept sharp
F=$("$4" -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())")
"$F" -v error -y -framerate 24 -i "$1/%04d.png" -i "$2" -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
