import numpy as np, soundfile as sf, json, warnings, sys
warnings.filterwarnings('ignore')
from piper_tts import PiperVoice, SynthesisConfig
from data import Q, LEVELS, FACT_SPOKEN as SF, ANS_SPOKEN, INTRO_SPOKEN, Q_SPOKEN
V=PiperVoice.load('../../voices/es_MX-claude-high.onnx'); SR=V.config.sample_rate
def say(txt,name,ls=0.95):
    cfg=SynthesisConfig(length_scale=ls,noise_scale=0.6,noise_w_scale=0.7)
    y=np.concatenate([c.audio_float_array for c in V.synthesize(txt,syn_config=cfg)])
    sf.write(f'nar/{name}.wav',y,SR); return len(y)/SR
import os; os.makedirs('nar',exist_ok=True)
SPOKEN_FACT=SF
SPOKEN_ANS=['Ag','Or','A, u','Fe']
T={}
T['intro']=say(INTRO_SPOKEN,'intro')
for k,(n,_) in enumerate(LEVELS): T[f'lvl{k}']=say(['¡Empezamos con el nivel fácil!','¡Ahora, el nivel medio!','¡Y por último, el nivel difícil!'][k],f'lvl{k}')
for i,(lv,code,qt,opts,ok,fact) in enumerate(Q):
    T[f'q{i}']=say(f'Pregunta {i+1}. {Q_SPOKEN.get(i,qt)}',f'q{i}')
    ans=ANS_SPOKEN.get(i,opts[ok])
    T[f'a{i}']=say(f'¡La respuesta correcta es la {"ABCD"[ok]}: {ans}!',f'a{i}')
    T[f'f{i}']=say('Dato curioso: '+SPOKEN_FACT[i],f'f{i}')
T['end']=say('¿Cuántas acertaste? ¡Escríbelo en los comentarios, y suscríbete para más cuises!','end')
json.dump(T,open('nar/durs.json','w'),indent=0); print(sum(T.values()))
