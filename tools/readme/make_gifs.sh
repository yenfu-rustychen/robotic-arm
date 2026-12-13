#!/bin/sh
# The README's GIFs, cut from the site's own videos with ffmpeg (run from the site folder).
#   readme/arm.gif         the opening film: the arm picks up the Jolly Rancher
#   readme/controller.gif  the first 8 s of the controller bench loop
#   readme/build.gif       the build reel at double speed
# readme/arm3d.gif is recorded from the Try it page by tools/readme/record_3d.py (frames), then encoded the same way.
FF=${FF:-ffmpeg}
PAL="split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle"
"$FF" -y -i video/arm-film.mp4 -vf "crop=1500:844:300:150,hqdn3d=3:3:5:5,fps=12,scale=640:-1:flags=lanczos,$PAL" -loop 0 readme/arm.gif
"$FF" -y -t 8 -i video/controller-loop.mp4 -vf "hqdn3d=4:4:8:8,fps=10,scale=400:-1:flags=lanczos,$PAL" -loop 0 readme/controller.gif
"$FF" -y -i video/build-reel.mp4 -vf "setpts=PTS/2,hqdn3d=4:4:8:8,fps=8,scale=640:-1:flags=lanczos,$PAL" -loop 0 readme/build.gif
# "$FF" -y -framerate 12.5 -i cap3d_seq/s%04d.png -vf "$PAL" -loop 0 readme/arm3d.gif
