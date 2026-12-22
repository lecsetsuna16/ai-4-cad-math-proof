"""Offline validation of per-frame Qwen counts for the exactly specified frame language."""
from Select20 import *
import sys,re,hashlib,csv
I=load('Invoice');R=load('Receipts');U=load()
# The original byte-BPE splits digits individually. These are ALL possible nondigit pieces
# in the compact protocol (including its one final newline, represented by U+010A).
parts=['["','Q','E','",','",-',',',',-',']Ċ']+list('0123456789')
if len(sys.argv)>1:
 raw=Path(sys.argv[1]).read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539'
 model=json.loads(raw)
 assert r'\p{N}|' in model['pre_tokenizer']['pretokenizers'][0]['pattern']['Regex']
 merges={k:i for i,k in enumerate(model['model']['merges'])}
 for v in parts:
  tokens=list(v)
  while len(tokens)>1:
   idx,i=min((merges.get(a+' '+b,10**10),i)for i,(a,b)in enumerate(zip(tokens,tokens[1:])))
   assert idx<10**10
   tokens[i:i+2]=[''.join(tokens[i:i+2])]
  assert v in model['model']['vocab']
 print('PASS official tokenizer checksum and all Q/E pieces')
def count(tag,V):
 s=json.dumps([tag,*V],separators=(',',':'))+'\n'
 p=re.findall('[0-9]|[QE]|[^0-9QE]+',s)
 assert ''.join(p)==s and all(x.replace('\n','Ċ')in parts for x in p)
 return len(p)
report=json.loads((P/'Cost-20.json').read_text())
for r in report:
 n=r['budget'];k=r['plan']
 full=fees=N=0
 rows=list(csv.DictReader((P/'Jobs-20.csv').open(encoding='utf-8-sig')))
 eligible=[z for z in rows if int(z['budget'])==n and z['plan']==k]
 assert len(eligible)==120
 for z in eligible:
  h=z['id'];m=int(z['reads'])
  full+=int(z['full']);N+=m
  if h in R:
   q=sum(count('Q',u)+count('E',v)for u,v,_ in R[h]['C' if k=='C'else 'A']['path'][:m])
   assert q==int(z['QE']);fees+=q
 assert N==r['queries'] and fees==r['frames']and full==r['nets']
 assert full+fees+392==r['increment'] and 1067447+r['increment']==r['total']
if len(sys.argv)>2:
 d=Path(sys.argv[2]);t=json.loads((d/'Review19-cost.json').read_text(encoding='utf8'))
 base=list(csv.DictReader((d/'Review19-jobs.csv').open(encoding='utf-8-sig')))
 assert len(base)==120 and all(U['jobs'][r['hash']]['pre']==r['first'] and (r['pre']=='open')==(r['first']=='open') for r in base)
 for r in report:
  if r['plan']!='A':continue
  p=t['summary']['cubic/'+str(r['budget'])]['pre']
  assert [r.get(k,0) for k in ['queries','fail','open','increment']]==[p[k] for k in ['reads','hits','fallback','qwen']]
 print('PASS independent prefilter signatures and reference cost totals')
print('PASS all 16 invoices')
