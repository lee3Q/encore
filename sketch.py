"""Original 8-bar GarageBand starting points. Python 3, no packages."""
from struct import pack
from pathlib import Path

def vlq(n):
    buf=[n&127]
    while n>127:
        n>>=7
        buf.insert(0,128|(n&127))
    return bytes(buf)

def track(events):
    buf=b''
    last=0
    for tick,msg in sorted(events):
        buf+=vlq(tick-last)+msg
        last=tick
    buf+=vlq(15360-last)+b'\xff\x2f\x00'
    return b'MTrk'+pack('>I',len(buf))+buf

chords=[[50,57,60,65],[46,53,57,62],[41,48,55,57],[48,55,62,64],
        [46,53,57,62],[43,50,57,58],[45,52,55,61],[50,57,60,65]]
guide=[[57,60,62,60],[57,53,55,57],[60,62,65,64],[62,60,55,57],
       [62,65,69,67],[65,62,60,58],[57,61,64,67],[65,64,62,62]]

def build(wide,shift=0):
    parts=[[(0,b'\xff\x51\x03'+(60000000//76).to_bytes(3,'big'))]]
    for c,(program,name) in enumerate([(73,b'Guide'),(0,b'Keys'),(33,b'Bass'),(48,b'Strings')]):
        events=[(0,bytes([255,3,len(name)])+name),(0,bytes([192+c,program]))]
        def note(beat,dur,pitch,vel):
            tick=int(beat*480)
            events.extend([(tick,bytes([144+c,pitch+shift,vel])),(tick+int(dur*480),bytes([128+c,pitch+shift,0]))])
        for i,ch in enumerate(chords):
            t=i*4
            if c==0:
                for j,(b,d) in enumerate([(0,.7),(.75,.6),(1.5,1.4),(3,.75)]):
                    note(t+b,d,guide[i][j],61+3*i)
            elif c==1:
                if wide and i>=4:
                    for b in (0,1.5,3):
                        for p in ch: note(t+b,.8,p,80 if b==0 else 58)
                else:
                    for j,k in enumerate([0,2,1,3,2,1]):
                        note(t+j*.5,.95,ch[k],52-j*2)
            elif c==2: note(t,3.75,ch[0]-12,62 if wide else 42)
            elif wide and i>=4:
                for p in ch[1:]: note(t,3.9,p+12,65)
        parts.append(events)
    return b'MThd'+pack('>IHHH',6,1,len(parts),480)+b''.join(map(track,parts))

if __name__=='__main__':
    import sys
    for wide,name in enumerate(['Room','Tide']):
        with Path(name+'.mid').open('xb') as f:
            f.write(build(wide,int(sys.argv[1]) if len(sys.argv)>1 else 0))
