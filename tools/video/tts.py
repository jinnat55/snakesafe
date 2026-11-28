import subprocess, json, wave
from script import SCENES
out={}
for sid,sents in SCENES.items():
    out[sid]=[]
    for i,t in enumerate(sents):
        f=f"aud/{sid}_{i}.wav"
        subprocess.run(["python3","-m","piper","-m","/tmp/tts/ryan.onnx","--length-scale","1.05","--sentence-silence","0.15","-f",f],input=t.encode(),check=True,capture_output=True)
        w=wave.open(f); d=w.getnframes()/w.getframerate(); out[sid].append(round(d,3))
json.dump(out,open("durs.json","w")); print(out)
