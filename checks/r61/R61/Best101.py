from Blend61 import *
if __name__=='__main__':
    d=json.loads((root/'cuts101.json').read_bytes())
    for i,S in enumerate(d['proposals']):
        g=make(3,S,cap=17,strategy=0,signed=True)
        if g:
            print(i)
            (root/'best101.json').write_text(json.dumps(g,default=str,separators=(',',':')),encoding='ascii')
            break
