"""Online and cached accounting. Explicit coding convention, not an optimum."""
import json,csv
from pathlib import Path
def main():
 packet=json.loads(Path('Packet32.json').read_text(encoding='utf8'))
 summary=json.loads(Path('Trace32.json').read_text(encoding='utf8'))['counts']
 with Path('Price32.csv').open('w',newline='',encoding='utf8')as stream:
  a=csv.writer(stream)
  a.writerow('case b p cached_sites asks batches map rule physical_list explicit_UV explicit_chart list_index synced_replies explicit_break_even'.split())
  for i,name,n,k,bat in [(0,'hard',2,2,1),(1,'review_fixed',4,4,1),(1,'review_adaptive',4,3,3)]:
   w=packet[i]['map'];p=int(w[3:5],2);b=int(w[5:9],2)
   assert n==int(w[9:13],2) and len(w)==13+n*(2+2*p+2*b)
   uv,chart=1+2*b,2+2*p
   cost,pcost=(uv+4)*k,(chart+4)*k
   a.writerow([name,b,p,n,k,bat,len(w),len(packet[i]['rule']),13+n*uv,cost,pcost,(4+(n-1).bit_length())*k,4*k,len(w)//(cost-pcost)+1])
 for i in [0,1]:
  print('case',i,'runs',sum(v for j,k,z,v in summary if i==j),'reads',sum(v*z for j,k,z,v in summary if i==j))
if __name__=='__main__':main()
