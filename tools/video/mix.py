import json, subprocess
from script import SCENES
exec(open("build.py").read().split("OVER_CSS=")[0].split("from script import SCENES")[1].replace("D=json.load(open(\"durs.json\"))","D=json.load(open('durs.json'))"))
ids=list(SCENES)
# per-scene voice track
for sid in ids:
    st=starts(sid); n=len(st)
    cmd=["ffmpeg","-y","-loglevel","error"]
    for i in range(n): cmd+=["-i",f"aud/{sid}_{i}.wav"]
    fl=";".join(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(st[i]*1000)}|{int(st[i]*1000)}[a{i}]" for i in range(n))
    fl+=";"+"".join(f"[a{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0,apad=whole_dur={dur(sid):.3f},atrim=0:{dur(sid):.3f}[o]"
    subprocess.run(cmd+["-filter_complex",fl,"-map","[o]","-ar","44100",f"vo_{sid}.wav"],check=True)
open("vlist.txt","w").write("".join(f"file scene_{s}.mp4\n" for s in ids))
open("alist.txt","w").write("".join(f"file vo_{s}.wav\n" for s in ids))
subprocess.run("ffmpeg -y -loglevel error -f concat -i vlist.txt -c copy video_all.mp4 && ffmpeg -y -loglevel error -f concat -i alist.txt -c:a pcm_s16le vo_all.wav",shell=True,check=True)
T=sum(dur(s) for s in ids); print("total",T)
# music bed: soft evolving pad (Am-F-C-G), synthesised
chords=[(220,261.63,329.63),(174.61,220,261.63),(261.63,329.63,392),(196,246.94,293.66)]
parts=[]
seg=T/ (len(chords)*3)
inp=[]
for k in range(len(chords)*3):
    c=chords[k%4]
    inp.append(f"sine=f={c[0]/2}:d={seg+2}:sample_rate=44100,volume=0.5[x{k}a];sine=f={c[1]}:d={seg+2}:sample_rate=44100,volume=0.25[x{k}b];sine=f={c[2]}:d={seg+2}:sample_rate=44100,volume=0.2[x{k}c];[x{k}a][x{k}b][x{k}c]amix=inputs=3:normalize=0,afade=t=in:d=1.5,afade=t=out:st={seg+0.5}:d=1.5,adelay={int(k*seg*1000)}|{int(k*seg*1000)}[m{k}]")
mix=";".join(inp)+";"+"".join(f"[m{k}]" for k in range(len(chords)*3))+f"amix=inputs={len(chords)*3}:normalize=0,lowpass=f=900,aecho=0.8:0.6:600:0.3,atrim=0:{T:.2f},afade=t=in:d=2,afade=t=out:st={T-3:.2f}:d=3[mus]"
subprocess.run(["ffmpeg","-y","-loglevel","error","-filter_complex",mix,"-map","[mus]","-ar","44100","music.wav"],check=True)
fc="[1:a]asplit[v1][v2];[2:a]volume=0.5[m];[m][v1]sidechaincompress=threshold=0.02:ratio=10:attack=20:release=400[md];[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9[a]"
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","video_all.mp4","-i","vo_all.wav","-i","music.wav","-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart","snakesafe_demo_v2.mp4"],check=True)
