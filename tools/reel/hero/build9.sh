set -e
cd "C:/Users/marcc/AppData/Local/Temp/claude/s/293284846540/scratchpad"
FF=$(./vid/Scripts/python.exe -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
land() {
  DUMP_ALPHA=cleancut/alpha9.npy ./vid/Scripts/python.exe vidfilm7.py armvid/land8.json | grep -v "^frame [0-9]*$\|mask_cut frame\|hold fill" | tail -40
  "$FF" -y -loglevel error -i armvid/land8_24.mp4 -an -vf "unsharp=5:5:0.6:5:5:0.0" -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -g 8 -keyint_min 8 -sc_threshold 0 -movflags +faststart armvid/out9/arm-film.mp4
  "$FF" -y -loglevel error -i armvid/out9/arm-film.mp4 -frames:v 1 -q:v 3 -update 1 armvid/out9/arm-film.jpg
}
port() {
  ./vid/Scripts/python.exe vidfilm7.py armvid/port8.json | grep -v "^frame [0-9]*$\|mask_cut frame\|hold fill" | tail -40
  "$FF" -y -loglevel error -i armvid/port8_24.mp4 -an -vf "scale=720:1280:flags=lanczos,unsharp=5:5:0.6:5:5:0.0" -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -g 4 -keyint_min 4 -sc_threshold 0 -movflags +faststart armvid/out9/arm-film-small.mp4
  "$FF" -y -loglevel error -i armvid/out9/arm-film-small.mp4 -frames:v 1 -q:v 3 -update 1 armvid/out9/arm-film-small.jpg
}
land > armvid/out9/land.log 2>&1 &
port > armvid/out9/port.log 2>&1 &
wait
echo "both builds finished"; tail -3 armvid/out9/land.log; tail -3 armvid/out9/port.log; ls -l armvid/out9/arm-film*
