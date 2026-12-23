"""Produce public model variants only. No labels or hidden coefficients."""
from Choose34 import load,F
from copy import deepcopy
def cases():
    d=load('Sheet34.json')
    z={k:deepcopy(d) for k in ('base','nominal','linear','wide','reversed','diagonal','tiny','review','review_wide','coarse','scale','trim','shift','anti_good','noisy')}
    z['nominal'].update(position_um=0,noise_um=0)
    z['linear']['rows'][2][1][1:3]=[8,0]
    z['wide']['prior']['width']=F(1,3)
    z['reversed']['prior']['sign']=-1
    z['diagonal']['prior']['width']=0
    z['tiny']['rows'][0][1][4]=F(1,10**9)
    z['review'].update(contract='review')
    z['review_wide'].update(contract='review',gamma=F(1,5))
    z['coarse']['step_um']=F(1,4)
    z['scale']['scale']=F(1,16)
    z['trim']['corner']=[F(4,5),F(1,32)]
    z['shift']['circle']=[F(9,16),F(1,2),F(1,6)]
    z['anti_good']['prior']['sign']=-1
    for _,r in z['anti_good']['rows']:r[4]=-r[4];r[5]=-r[5]
    z['noisy']['noise_um']=F(1,16)
    return z
