# The hero video, 13 December 2026: vidfilm9 (keyplate.py: the arm cut out against a clean plate of the empty wall,
# relit per frame, wall bits cut away, dropped pieces such as the candy put back, each frame audited) on
# land9.json / port9.json, then the same plain loop as loop10.sh (the last second cross-fades into the first,
# keyframe every 2 s). Needs armvid/plate/plate.npy + plate_n.npy from plate.py:
#   ./vid/Scripts/python.exe plate.py armvid/arm_crop3.mp4 armvid/arm_cut3.webm armvid/hf_cut3.mp4 armvid/plate 2 plate_windows.json
# Check a render frame by frame: AUDIT=armvid/audit/<name> on the vidfilm9 run, then
#   audit_review.py armvid/audit/<name> summary   and   audit_review.py armvid/audit/<name> sheets <outdir> 16 120
# One frame only, with its data saved: DBG_FRAME=<n> DBG_OUT=<file.npz> (send "out" to a scratch file first).
# SKIP_RENDER=1 only loops renders that already exist. Output in armvid/out11; the site loads the films as ?v=14.
set -e
cd "C:/Users/marcc/AppData/Local/Temp/claude/s/293284846540/scratchpad"
FF=$(./vid/Scripts/python.exe -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
mkdir -p armvid/out11
LOOP="[0:v]split[a][b];[a]trim=start=1,setpts=PTS-STARTPTS[a1];[b]trim=end=1,setpts=PTS-STARTPTS[b1];[a1][b1]xfade=transition=fade:duration=1:offset=17.9167"
land() {
  [ -n "$SKIP_RENDER" ] || ./vid/Scripts/python.exe vidfilm9.py armvid/land9.json | grep -v "^frame [0-9]*$\|mask_cut frame\|hold fill" | tail -40
  "$FF" -y -v error -i armvid/land9_24.mp4 -filter_complex "$LOOP,unsharp=5:5:0.6:5:5:0.0[v]" -map "[v]" -an -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -g 48 -movflags +faststart armvid/out11/arm-film.mp4
  "$FF" -y -v error -i armvid/out11/arm-film.mp4 -frames:v 1 -q:v 3 -update 1 armvid/out11/arm-film.jpg
}
port() {
  [ -n "$SKIP_RENDER" ] || ./vid/Scripts/python.exe vidfilm9.py armvid/port9.json | grep -v "^frame [0-9]*$\|mask_cut frame\|hold fill" | tail -40
  "$FF" -y -v error -i armvid/port9_24.mp4 -filter_complex "$LOOP,scale=720:1280:flags=lanczos,unsharp=5:5:0.6:5:5:0.0[v]" -map "[v]" -an -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -g 48 -movflags +faststart armvid/out11/arm-film-small.mp4
  "$FF" -y -v error -i armvid/out11/arm-film-small.mp4 -frames:v 1 -q:v 3 -update 1 armvid/out11/arm-film-small.jpg
}
land > armvid/out11/land.log 2>&1 &
port > armvid/out11/port.log 2>&1 &
wait
echo "both builds finished"; tail -3 armvid/out11/land.log; tail -3 armvid/out11/port.log; ls -l armvid/out11/arm-film*
