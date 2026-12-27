import pretty_midi as pm, json, sys
c=json.load(open('cfg.json'))['music']; DUR=float(sys.argv[1])
BPM=c['bpm']; b=60/BPM
m=pm.PrettyMIDI(initial_tempo=BPM)
lead=pm.Instrument(c['lead']); pl=pm.Instrument(c['pluck']); bass=pm.Instrument(32); dr=pm.Instrument(0,is_drum=True); pad=pm.Instrument(89)
N=pm.note_name_to_number
arp=[0,1,2,1,0,2,1,2] if c['bpm']%2==0 else [0,2,1,2,0,1,2,1]
t=0;bar=0
while t<DUR:
    r,ch=c['prog'][bar%len(c['prog'])]
    for k in range(8): lead.notes.append(pm.Note(60 if k%2==0 else 46,N(ch[arp[k]])+12,t+k*b/2,t+k*b/2+b*0.45))
    for k in range(4): pl.notes.append(pm.Note(52,N(ch[k%3]),t+k*b,t+k*b+b*0.3))
    bass.notes.append(pm.Note(70,N(r+'2'),t,t+b*1.8)); bass.notes.append(pm.Note(60,N(r+'2')+7,t+2*b,t+b*3.8))
    pad.notes+=[pm.Note(28,N(x),t,t+4*b) for x in ch]
    for k in range(8): dr.notes.append(pm.Note(35 if k%2 else 45,54 if c.get('bells') else 42,t+k*b/2,t+k*b/2+0.05))
    dr.notes.append(pm.Note(55,36,t,t+.1)); dr.notes.append(pm.Note(50,36,t+2*b,t+2*b+.1))
    dr.notes.append(pm.Note(45,39,t+b,t+b+.1)); dr.notes.append(pm.Note(45,39,t+3*b,t+3*b+.1))
    t+=4*b; bar+=1
for i in [lead,pl,bass,dr,pad]: m.instruments.append(i)
m.write('music.mid')
