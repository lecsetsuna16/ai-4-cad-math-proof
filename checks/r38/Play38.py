"""Public finite action table or synthetic template. No hidden row argument.
Each command plans on the public model. Only given replies determine the live path."""
from Price38 import Pricer
from Search38 import receive
from Table38 import make,select_actions,CASES,Q,json
from pathlib import Path
import argparse
def read_problem(file):
    if file in CASES:return make(file)
    d=json.loads(Path(file).read_text(encoding='utf8'))
    C=d['costs'];rows=d['rows'];names=d['actions']
    assert len(names)==len(C)==len(set(names)) and names and rows
    assert all(type(c)==int and c>0 for c in C)
    assert all(t[0]not in 'XY' for t in names)
    assert all(len(w['answers'])==len(C) and w['reject'] in [0,1] for w in rows)
    return select_actions(names,C,list(range(len(rows))),lambda i:rows[i]['reject'],lambda i:rows[i]['answers'])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    p.add_argument('responses',nargs='*')
    p.add_argument('--write-example')
    p.add_argument('--budget',type=int);p.add_argument('--tree',action='store_true')
    args=p.parse_args()
    if args.write_example:
        n=3
        example=dict(actions=['A','B','C'],costs=[1,1,1],
           rows=[dict(answers=[i+(n+1)*int(k==j)for k in range(1,n+1)],reject=int(j!=0))
            for i in range(1,n+1)for j in range(n+1)if i!=j])
        path=Path(args.write_example)
        if path.exists():raise ValueError('choose an unused file name')
        path.write_text(json.dumps(example,indent=2),encoding='utf8')
    m=read_problem(args.case)
    policy=Pricer(m,False).solve()
    if policy.get('status')=='impossible':
        print(json.dumps(dict(status='global_collision')));return
    if args.budget!=None and policy['value']>args.budget:
        print(json.dumps(dict(status='global_budget_insufficient',required=policy['value'])));return
    def parse(x):
        try:return int(x)
        except ValueError:return x
    t=receive(m,policy,list(map(parse,args.responses)))
    if args.tree:t.update(tree=policy['tree'])
    print(json.dumps(dict(worst=policy['value'],**t)))
if __name__=='__main__':main()
