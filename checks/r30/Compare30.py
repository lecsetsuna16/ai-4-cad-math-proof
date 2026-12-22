"""Offline grouping checks for all same-design triples and all matched negative controls."""
from Judge30 import *
import csv
def main():
 R,S,K=map(load,['Input30.json','Solution30.json','Key30.json']);matches=[];rows=[]
 def test(i,j,status):
  result=compare(S[i],S[j]);assert result['result']==status
  matches.append([i,j,result])
 for i,(r,c,key,mode) in enumerate(K):
  s=S[i];m=s['model'];d=s['decision']
  if mode!='whole':test(K.index([r,c,key,'whole']),i,'equivalent')
  if key=='locked':
   for a in ['opposite','product']:test(i,K.index([r,c,a,mode]),'family differs')
  if c==H:test(i,K.index([r,F(3,8),key,mode]),'trim differs')
  rows.append([i,r,c,key,mode,*m['topology'],m['raw_key_regions'],len(m['groups']),
      len(m['anatomy']['physical']),len(m['anatomy']['artificial']),s['marginal'],d['label'],
      *d['min_range'],d['maximum'],d.get('proof',{}).get('positions',''),len(json.dumps(R[i],default=str,separators=(',',':')).encode())])
 dump('Overlay30.json',matches)
 with (D/'Panel30.csv').open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow('id run center relation split faces edges vertices loops raw_regions solved_regions actual_seam_segments artificial_segments marginal joint min_lo min_hi maximum proof_sites bytes'.split());w.writerows(rows)
 print('pair checks',Counter(x[-1]['result']for x in matches))
 print('marginal vs joint',Counter((s['marginal'],s['decision']['label'])for s in S))
if __name__=='__main__':main()
