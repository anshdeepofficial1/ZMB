"""Measure the floating-point mix, master it once, and check the encoded audio."""
import json
import subprocess
from pathlib import Path
import numpy as np

TARGET = 'loudnorm=I=-16:LRA=9:TP=-2.5'
def ff(*args):
    return subprocess.run(['ffmpeg','-hide_banner','-nostats','-y',*args],
                          check=True,stderr=subprocess.PIPE).stderr.decode()

def measure(path):
    log=ff('-i',path,'-vn','-af',TARGET+':print_format=json','-f','null','-')
    fields=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    result={k:float(v) for k,v in fields.items() if k.startswith('input_') or k=='target_offset'}
    if not all(np.isfinite(v) for v in result.values()):
        raise ValueError('Invalid audio measurement')
    return result

def master():
    args=[]
    for stem in ('voice','music','effects'):
        args.extend(['-i',f'out/{stem}.wav'])
    # Maximum gain reduction approaches 6 dB at typical narration level.
    mix=('[0:a]highpass=f=70,asplit=2[v][key];'
         '[1:a][key]sidechaincompress=threshold=0.035:ratio=2:attack=35:release=400:link=average[m];'
         '[v][m][2:a]amix=inputs=3:duration=first:normalize=0[a]')
    src='out/premaster.wav'
    ff(*args,'-filter_complex',mix,'-map','[a]','-c:a','pcm_f32le',src)
    m=measure(src)
    params=(f":measured_I={m['input_i']}:measured_LRA={m['input_lra']}"
            f":measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true")
    ff('-i',src,'-af',TARGET+params,'-ar','48000','-c:a','aac','-b:a','160k','out/master.m4a')

def verify(path):
    m=measure(path)
    print('Integrated LUFS',m['input_i'],'true peak dBTP',m['input_tp'])
    Path('out/levels.json').write_text(json.dumps(m,indent=2))
    if not -17.5<=m['input_i']<=-14.5 or m['input_tp']>-1:
        raise ValueError('Encoded loudness or peak outside studio targets')

if __name__=='__main__':
    from audio import build
    import sys
    Path('out').mkdir(exist_ok=True)
    build(int(sys.argv[1]),False)
    master()
    verify('out/master.m4a')
