"""Trilha e efeitos por evento para roteiros de tamanho variável."""
from audio import narrate, SR, np, wave, json

def mix(shots,folder):
    rng=np.random.default_rng(217)
    total=4*len(shots)
    sound=np.zeros((total*SR,2),dtype=np.float32)
    def clock(sec):return np.arange(round(sec*SR))/SR
    def add(at,waveform,pan=0):
        dest=sound[round(at*SR):round(at*SR)+len(waveform)]
        dest+=waveform[:len(dest),None]*np.sqrt([1-pan,1+pan])
    def note(at,n,amp,decay,pan=0,bell=False):
        t=clock(decay*4)
        phase=2*np.pi*440*2**((n-69)/12)*t
        y=np.sin(phase)+.36*np.sin(phase*2.006)+.18*np.sin(phase*(2.74 if bell else 3.002))
        add(at,amp*y*np.minimum(t*120,1)*np.exp(-t/decay),pan)
    def noise(at,dur,level,k,pan=0):
        t=clock(dur)
        a=np.convolve(rng.normal(size=len(t)),np.ones(k)/np.sqrt(k),'same')
        add(at,level*a*np.sin(np.pi*t/dur)**2,pan)
    timings=[]
    for i,(shot,voice) in enumerate(zip(shots,narrate([s['text'] for s in shots]),strict=True)):
        at=4*i
        chord=[(40,55,59,66),(36,55,59,64),(33,52,60,64),(35,54,57,63)][i%4]
        t=clock(5)
        for j,n in enumerate(chord):
            phase=2*np.pi*440*2**((n-69)/12)*t
            add(at,(.039 if j==0 else .014)*(np.sin(phase)+.43*np.sin(phase*1.003))*np.sin(t*np.pi/5)**2,[0,-.46,.45,.1][j])
        if i<len(shots)-1:
            for j in range(3):
                note(at+2.55+.39*j,chord[3-j]+12,.024,.54,(-1)**j*.46)
        if shot['place']=='oficina':
            for j in range(8):noise(at+j*.5,.028,.016,7,(-1)**j*.6)
        if shot['rain'] or shot['place'] in ('ponte','lago'):
            for pan in [-.8,.8]:noise(at,4,.013,3 if shot['rain'] else 40,pan)
        if shot['rise'] or shot['open']:
            noise(at+.25,3.55,.044,180)
            for j in range(7):note(at+.4+j*.41,31+j%3,.072,.2)
        if shot['run'] or shot['walk']:
            for j in range(10 if shot['run'] else 6):
                pos=at+.26+j*(.35 if shot['run'] else .6)
                noise(pos,.08,.028,12)
                note(pos,42,.074,.043)
        if shot['bell'] or shot['lift']:
            note(at+(2.08 if shot['lift'] else 3),76 if shot['lift'] else 50,.09,.87,.18,True)
        start=at+.19
        if shot['father']:
            # Transposição modesta para distinguir a voz do pai.
            voice=np.interp(np.arange(0,len(voice),max(.89,len(voice)/(3.58*SR))),np.arange(len(voice)),voice)
        envelope=np.zeros(4*SR)
        envelope[round(.19*SR):round(.19*SR)+len(voice)]=voice
        shot['levels']=np.minimum(1,np.sqrt(np.mean(envelope.reshape(120,-1)**2,axis=1))*5)
        add(start,voice)
        add(start+.112,voice*.083,.36)
        if shot['place']=='gruta':add(start+.214,voice*.09,-.6)
        timings.append(dict(start=start,duration=round(len(voice)/SR,4)))
    sound[-SR//2:]*=np.linspace(1,0,SR//2)[:,None]
    pcm=(31000*np.tanh(sound*1.49)).astype('<i2')
    with wave.open(str(folder/'mix.wav'),'wb') as f:
        f.setparams((2,2,SR,len(pcm),'NONE','not compressed'))
        f.writeframes(pcm.tobytes())
    (folder/'voz.json').write_text(json.dumps(timings,indent=2))


