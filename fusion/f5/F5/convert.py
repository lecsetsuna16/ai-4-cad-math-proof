"""python -B F5/convert.py source.json certificate.json ; '-' reads one JSON from stdin."""
import sys
from surface import extract
from domain import process,approx
from bridge import report
from atlas import radial
from algebra import digest,read,dump
def convert(doc):
    rec=dict(format='unroll-1',input_sha256=digest(doc),source=doc)
    try:S,P=extract(doc)
    except (ArithmeticError,KeyError,IndexError,ValueError,TypeError)as e:
        return dict(rec,status='bad_input',reason=str(e))
    rec['base']=S
    try:A,path=process(S,doc)
    except (KeyError,ValueError,IndexError,TypeError,ArithmeticError)as e:
        A=dict(status='unknown',reason='curve_input:'+str(e));path=None
    rec['trim']=A
    rec['A']='exact_function'if A['status']=='certified'and S['status']['denominator']=='positive'else 'not_certified'
    rec['B']=radial(S,P,A,doc)
    rec['C']=approx(S,A,path,doc)if 'tau_um'in doc else dict(status='not_requested')
    rec['registration']=report(S,A,doc,P)
    return rec
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    if sys.argv[1]=='-':
        import json
        from fractions import Fraction
        src=json.load(sys.stdin,parse_float=Fraction)
    else:src=read(sys.argv[1])
    rec=convert(src)
    dump(sys.argv[2],rec)
    print('A',rec.get('A','bad_input'),'B',rec.get('B',{}).get('status'),'C',rec.get('C',{}).get('status'))
