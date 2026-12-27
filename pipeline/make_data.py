import sys, random, json, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import all_data as A
key=sys.argv[1]; v=A.V[key]
rnd=random.Random(key)
targets=[0,1,2,3]*4; rnd.shuffle(targets)
Q=[]
for i,(lv,e,qt,opts,ok,fact) in enumerate(v['Q']):
    opts=list(opts)
    numeric=all(any(ch.isdigit() for ch in o) for o in opts) or all(len(o)<=2 for o in opts)
    if not numeric:
        t=targets[i]; opts[ok],opts[t]=opts[t],opts[ok]; ok=t
    Q.append((lv,e,qt,opts,ok,fact))
FS=[v['fs'].get(i,q[5]) for i,q in enumerate(Q)]
with open('data.py','w') as f:
    f.write("LEVELS=[('NIVEL FÁCIL',(46,204,113)),('NIVEL MEDIO',(243,156,18)),('NIVEL DIFÍCIL',(231,76,60))]\n")
    f.write('THEME='+repr(v['theme'])+'\nQ='+repr(Q)+'\nFACT_SPOKEN='+repr(FS)+'\nANS_SPOKEN='+repr(v['ans'])+'\nQ_SPOKEN='+repr(v['qs'])+'\nINTRO_SPOKEN='+repr(v['intro'])+'\n')
json.dump({'music':v['music'],'thumb':v['thumb'],'theme':v['theme']},open('cfg.json','w'),ensure_ascii=False)
import collections; print(key,'correctas:',dict(collections.Counter('ABCD'[q[4]] for q in Q)))
