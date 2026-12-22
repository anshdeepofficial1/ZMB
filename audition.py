"""Compare two English voices without tempo changes or publishing."""
import sys
from pathlib import Path
import numpy as np
import audio, mastering
from stories import beats

def audition(engine):
    import torch
    torch.manual_seed(42)
    torch.set_num_threads(2)
    if engine=='pocket':
        from pocket_tts import TTSModel
        model=TTSModel.load_model(language="english")
        state=model.get_state_for_audio_prompt("marius")
        assert model.sample_rate==audio.S
        def speak(line):
            return model.generate_audio(state,line).detach().cpu().numpy().flatten()
    elif engine=='kokoro':
        from kokoro import KPipeline
        pipe=KPipeline(lang_code='a',device='cpu',repo_id='hexgrad/Kokoro-82M')
        def speak(line):
            return np.concatenate([r.audio.detach().cpu().numpy().flatten()
                for r in pipe(line,voice='am_michael',speed=1,split_pattern=None)])
    else:
        raise ValueError(engine)
    parts=[]
    for _,_,pause,_,line in list(beats(1))[:7]:
        x=speak(line)
        if not np.isfinite(x).all() or x.std()<.001:
            raise ValueError('Bad narration')
        x=audio.soften(x)
        parts.extend([x*min(.1/x.std(),.88/abs(x).max()),np.zeros(round(pause*audio.S))])
    Path('out').mkdir(exist_ok=True)
    speech=np.concatenate(parts)
    print(engine,len(speech)/audio.S,'seconds')
    audio.save('voice',speech)
    audio.score(len(speech),[(0,1,'station','bell')])
    mastering.master()
    mastering.verify('out/master.m4a')
if __name__=='__main__':
    audition(sys.argv[1])
