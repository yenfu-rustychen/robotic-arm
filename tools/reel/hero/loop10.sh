# The hero video as a plain loop (since 12 December 2026, late): from the vidfilm7 renders (build9.sh writes
# armvid/land8_24.mp4 and port8_24.mp4), the last second cross-fades into the first so the loop has no jump,
# with a keyframe every 2 s (nothing scrubs any more). Output 18.9 s; the site loads them as ?v=13.
set -e
cd "C:/Users/marcc/AppData/Local/Temp/claude/s/293284846540/scratchpad"
FF=$(./vid/Scripts/python.exe -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
mkdir -p armvid/out10
LOOP="[0:v]split[a][b];[a]trim=start=1,setpts=PTS-STARTPTS[a1];[b]trim=end=1,setpts=PTS-STARTPTS[b1];[a1][b1]xfade=transition=fade:duration=1:offset=17.9167"
"$FF" -y -v error -i armvid/land8_24.mp4 -filter_complex "$LOOP,unsharp=5:5:0.6:5:5:0.0[v]" -map "[v]" -an -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -g 48 -movflags +faststart armvid/out10/arm-film.mp4
"$FF" -y -v error -i armvid/port8_24.mp4 -filter_complex "$LOOP,scale=720:1280:flags=lanczos,unsharp=5:5:0.6:5:5:0.0[v]" -map "[v]" -an -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -g 48 -movflags +faststart armvid/out10/arm-film-small.mp4
for f in arm-film arm-film-small; do "$FF" -y -v error -i armvid/out10/$f.mp4 -frames:v 1 -q:v 3 -update 1 armvid/out10/$f.jpg; done
