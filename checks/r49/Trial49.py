"""A second synthetic family, fixed before running. The reader does not import this module."""
from Cases49 import build,F
def unseen():
    def family(a,b,t):
        A=(1+2*a)/10;B=(1+2*b)/10;C=F(1,5)+a*b/10
        return A,B,C,{(1,1):(1+2*a,2+b,3+4*t),
                       (4,3):(2+b,1+2*a,F(38,5)-4*t)}
    return build([[F(1,5),F(1,2),F(4,5)],[F(2,5),F(3,5)]],family,
        ['p','q','s'],['01','01',''],[(0,0),(1,0),(1,F(9,10)),(F(9,10),1),(0,1)],
        [(F(1,2),F(1,4),F(1,16),F(1,12)),(F(1,2),F(7,10),F(3,50),F(1,20)),
         (F(3,10),F(15,16),F(3,100),F(31,512))],(F(3,20),F(1,4),F(1,10),F(4,25)))
