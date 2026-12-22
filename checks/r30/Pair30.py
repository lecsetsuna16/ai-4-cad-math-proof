"""Command-line inspector for one or two unlabelled public shell records."""
from Judge30 import load,solve,compare,json,sys
def summarize(x):
 if 'open'in x:return x
 m=x['model'];d=x['decision']
 return dict(topology=m['topology'],supports=m['supports'],groups=m['groups'],weight_hull=m['hull'],
  split_hole=m['anatomy']['hole_diameter'],proof=d.get('proof'),max_interval=[float(d['min_range'][0]),float(d['maximum'])],
  marginal=x['marginal'],decision=d['label'])
def main():
 x=load(sys.argv[1])
 if type(x)==dict:items=[x]+[load(f)for f in sys.argv[2:]]
 else:items=[x[int(i)]for i in sys.argv[2:]]
 assert 1<=len(items)<=2
 z=list(map(solve,items))
 print(json.dumps(dict(geometries=list(map(summarize,z)),comparison=compare(*z)if len(z)==2 else None),default=str,indent=1))
if __name__=='__main__':main()
