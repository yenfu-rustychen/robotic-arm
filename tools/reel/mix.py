# Lays the soundtrack under the reel: the music bed (fades in, ducks a little under the real clips, fades
# out over the end card) plus the arm's own faint sounds from the phone footage under the hook, the carpet
# clip and the pickup. Writes master_sound.mp4 (1080p) and from-scratch.mp4 (810x1440) with AAC audio.
import os, subprocess, sys, imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = imageio_ffmpeg.get_ffmpeg_exe()
MUSIC = sys.argv[1]
RAW = r"..\phone2\IMG_0933.MOV"; CARPET = r"..\phone\new\IMG_1112.MOV"
# (source, source start, reel start, length, gain dB): the film runs 0.5 s behind the raw footage
import json; TL = json.load(open("timeline.json")); TOTAL = round(TL["total"], 2)
def at(src, n=1):   # the reel start, length and source start of the n-th clip cut from src
    ks = [k for k, s in enumerate(TL["srcs"]) if s == src]; k = ks[n - 1]; return TL["starts"][k], TL["lens"][k], TL["from"][k]
LAPTOP = r"..\phone8\IMG_1120.MOV"; FILM = r"..\armvid\port4_24.mp4"
fin = at(FILM, 2); car = at(CARPET); lap = at(LAPTOP)
# the cut-out film runs 0.5 s behind the raw footage, so its sound comes from 0.5 s later in IMG_0933
SEG = [(RAW, 15.5, 0.0, 3.0, 18), (CARPET, car[2], car[0], car[1], 12), (LAPTOP, lap[2], lap[0], lap[1], 14), (RAW, fin[2] + .5, fin[0], fin[1], 20)]
print("sound segments", [(round(q[2], 2), round(q[3], 2)) for q in SEG])
def trap(a, b, r=0.45): return "max(0,min(1,(t-%.2f)/%.2f))*max(0,min(1,(%.2f-t)/%.2f))" % (a, r, b, r)
duck = "+".join(trap(s[2] - .2, s[2] + s[3] + .2) for s in SEG)
fc = ["[0:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=duration=%.2f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.8,afade=t=out:st=%.2f:d=2.2,volume='0.9*(1-0.4*(%s))':eval=frame[m]" % (TOTAL, TOTAL - 2.2, duck)]
args = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", MUSIC]
labels = ["[m]"]
for k, (src, s0, r0, ln, g) in enumerate(SEG):
    args += ["-ss", "%.2f" % s0, "-t", "%.2f" % (ln + .3), "-i", src]
    fc.append("[%d:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=duration=%.2f,asetpts=PTS-STARTPTS,highpass=f=160,volume=%ddB,afade=t=in:st=0:d=0.35,afade=t=out:st=%.2f:d=0.4,adelay=%d|%d[r%d]" % (k + 1, ln, g, ln - .4, int(r0 * 1000), int(r0 * 1000), k))
    labels.append("[r%d]" % k)
fc.append("".join(labels) + "amix=inputs=%d:duration=first:normalize=0,alimiter=limit=0.95[a]" % len(labels))
args += ["-filter_complex", ";".join(fc), "-map", "[a]", "-t", "%.2f" % TOTAL, "-c:a", "aac", "-b:a", "160k", "mix.m4a"]
r = subprocess.run(args); print("mix", r.returncode)
for src, dst in (("master.mp4", "master_sound.mp4"), ("from-scratch_silent.mp4", "from-scratch.mp4")):
    if src == "from-scratch_silent.mp4" and not os.path.exists(src): os.replace("from-scratch.mp4", src)
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-i", "mix.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", "-shortest", dst])
    print(dst, r.returncode, os.path.getsize(dst) // 1024, "KB")
