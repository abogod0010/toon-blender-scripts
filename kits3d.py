# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 the Toon Studio authors. Free software under the GNU GPL v3 or later, see LICENSE.
# Blender-side builders for kits_data.KITS (exec'd inside scene3d.py; uses its helpers P_, sph, cyl, cube, cone, tor, mk, mat, sh).
# Reference style: chunky rounded primitives, flat saturated palette, soft shapes, darker accent colour for details.
EYE='#1a1418'
def _eyes(p,x,y,z,r=.03,sp=.07):
    for sx in(-1,1): P_(p,sph,(sx*sp,y,z),(r,r,r),EYE,0.2)
def g_quad(p,c,s):
    L,T,Hh,hs=s['L'],s['T'],s['leg'],s['head']; col=s['col']; dk=sh(col,.72)
    bt=s.get('bodyt','egg')
    if bt=='sausage': P_(p,sph,(0,0,Hh+T*.5),(T*.42,L/2,T*.42),col); P_(p,sph,(0,-L*.2,Hh+T*.5),(T*.45,L*.2,T*.45),col); P_(p,sph,(0,L*.2,Hh+T*.5),(T*.45,L*.2,T*.45),col)
    elif bt=='barrel': P_(p,cyl,(0,0,Hh+T*.5),(1,1,1),col,radius=T*.5,depth=L*.85,rot=(1.5708,0,0)); P_(p,sph,(0,-L*.42,Hh+T*.5),(T*.5,T*.5,T*.5),col); P_(p,sph,(0,L*.42,Hh+T*.5),(T*.5,T*.5,T*.5),col)
    elif bt=='deep': P_(p,sph,(0,-L*.12,Hh+T*.45),(T*.62,L*.3,T*.58),col); P_(p,sph,(0,L*.2,Hh+T*.55),(T*.4,L*.26,T*.4),col)
    else: P_(p,sph,(0,0,Hh+T*.5),(T*.55,L/2,T/2),col)
    bk=s.get('back','none')
    if bk=='ridge': P_(p,cube,(0,0,Hh+T*1.0),(.012,L*.4,T*.1),sh(col,.6))
    elif bk=='spikes':
        for i_ in range(5): P_(p,cone,(0,-L*.3+i_*L*.15,Hh+T*.95),(1,1,1),sh(col,.6),radius1=T*.1,depth=T*.3)
    if s.get('spots'):
        for i,(x,y,z) in enumerate([(.35,-.15,.2),(-.35,.2,.15),(.3,.3,-.1),(-.3,-.25,-.05),(0,.05,.5)]): P_(p,sph,(x*T*1.1,y*L,Hh+T*(.5+z*.6)),(T*.22,L*.12,T*.2),s['spots'],.9)
    if s.get('wool'):
        import random; r=random.Random(3)
        for i in range(14): P_(p,sph,(r.uniform(-.7,.7)*T*.5,r.uniform(-.8,.8)*L*.45,Hh+T*r.uniform(.55,1.0)),(T*.26,T*.26,T*.24),'#fbf8ee',0.95)
    fy=-L/2; nl=s.get('neck',0); tl=s.get('tilt',0)
    hz=Hh+T*.62; hy=fy-hs*.4
    if nl:
        P_(p,cyl,(0,fy+nl*.5*-math.sin(tl)*.6,Hh+T*.55+nl*.5*math.cos(tl)),(1,1,1),col,radius=T*.22,depth=nl,rot=(tl,0,0))
        hy=fy-nl*math.sin(tl)-hs*.3; hz=Hh+T*.55+nl*math.cos(tl)+hs*.2
    fc=s.get('face') or col
    ht=s.get('headt','round')
    if ht=='wedge': P_(p,cone,(0,hy-hs*.3,hz),(1,1,1),fc,radius1=hs*.8,radius2=hs*.25,depth=hs*1.6,vertices=16,rot=(1.5708,0,0)); P_(p,sph,(0,hy+hs*.2,hz),(hs*.8,hs*.7,hs*.8),fc)
    elif ht=='box':
        P_(p,sph,(0,hy+hs*.05,hz),(hs*.85,hs*1.0,hs*.85),fc); P_(p,cyl,(0,hy-hs*.75,hz-hs*.3),(1,1,1),sh(fc,1.06),radius=hs*.5,depth=hs*.9,rot=(1.5708,0,0),vertices=16)
    elif ht=='long':
        P_(p,sph,(0,hy-hs*.1,hz-hs*.1),(hs*.6,hs*1.15,hs*.65),fc,rot=(.45,0,0)); P_(p,cyl,(0,hy-hs*1.05,hz-hs*.75),(1,1,1),sh(fc,1.05),radius=hs*.36,depth=hs*.8,rot=(1.2,0,0),vertices=16)
    elif ht=='narrow': P_(p,sph,(0,hy,hz),(hs*.6,hs*1.25,hs*.65),fc)
    else: P_(p,sph,(0,hy,hz),(hs*.85,hs*1.0,hs*.85),fc)
    sn=s.get('snout',0)
    if sn: P_(p,sph,(0,hy-hs*.8,hz-hs*.25),(sn*.9,sn*1.1,sn*.7),sh(fc,1.08 if not s.get('trunk') else .9),0.6)
    if s.get('trunk'):
        P_(p,cyl,(0,hy-hs*.7,hz-hs*.9),(1,1,1),col,radius=hs*.28,depth=hs*1.9,rot=(.25,0,0))
        for sx in(-1,1): P_(p,cone,(sx*hs*.4,hy-hs*.8,hz-hs*.55),(1,1,1),'#f1eee6',radius1=hs*.1,depth=hs*.8,rot=(2.2,0,0))
    _eyes(p,0,hy-hs*.78,hz+hs*.18,hs*.12,hs*.45)
    e=s.get('ear')
    for sx in(-1,1):
        if e=='cone': P_(p,cone,(sx*hs*.5,hy+hs*.1,hz+hs*.85),(1,1,1),col,radius1=hs*.22,depth=hs*.5)
        elif e=='round': P_(p,sph,(sx*hs*.6,hy+hs*.1,hz+hs*.7),(hs*.22,hs*.12,hs*.22),dk)
        elif e=='floppy': P_(p,sph,(sx*hs*.85,hy+hs*.2,hz),(hs*.12,hs*.3,hs*.5),dk)
        elif e=='side': P_(p,sph,(sx*hs*.95,hy+hs*.2,hz+hs*.1),(hs*.4,hs*.14,hs*.12),dk)
        elif e=='long': P_(p,sph,(sx*hs*.35,hy+hs*.3,hz+hs*1.2),(hs*.2,hs*.12,hs*.9),col)
        elif e=='rabbit': P_(p,sph,(sx*hs*.3,hy+hs*.4,hz+hs*1.7),(hs*.14,hs*.1,hs*1.0),col,.6,rot=(0,sx*.15,0))
        elif e=='tuft':
            P_(p,cone,(sx*hs*.5,hy+hs*.1,hz+hs*.85),(1,1,1),col,radius1=hs*.22,depth=hs*.5); P_(p,cone,(sx*hs*.5,hy+hs*.1,hz+hs*1.3),(1,1,1),'#2a2a30',radius1=hs*.06,depth=hs*.3)
        elif e=='small': P_(p,sph,(sx*hs*.6,hy+hs*.25,hz+hs*.65),(hs*.1,hs*.1,hs*.1),dk)
        elif e=='big': P_(p,sph,(sx*hs*1.05,hy+hs*.3,hz+hs*.1),(hs*.12,hs*.7,hs*.8),dk)
        if s.get('horns'): P_(p,cone,(sx*hs*.45,hy+hs*.1,hz+hs*.9),(1,1,1),'#e8dcc4' if s['en']!='Giraffe' else dk,radius1=hs*.1,depth=hs*.5,rot=(0,sx*.4,0))
    if s.get('mane'):
        mc=s.get('mane_col') or dk
        if s['en']=='Lion': P_(p,sph,(0,hy+hs*.25,hz),(hs*1.25,hs*.9,hs*1.25),mc,0.95); P_(p,sph,(0,hy-hs*.35,hz),(hs*.85,hs*1.0,hs*.85),fc)
        else:
            for i_ in range(7):
                u=i_/6.0; yy=(fy-nl*math.sin(tl)*(1-u)) if nl else fy+.0; zz=(Hh+T*.55+nl*math.cos(tl)*(1-u)+hs*.5*(1-u)) if nl else Hh+T*(1.0-.15*u)
                P_(p,sph,(0,yy+hs*.55*(1-u)+T*.12,zz+T*.18+hs*.1),(hs*.28,hs*.4,hs*.4),mc,.9)
    if s.get('hump'): P_(p,sph,(0,L*.05,Hh+T*1.0),(T*.35,T*.35,T*.45),col)
    t=s.get('tail','short'); by=L/2
    if t=='long': P_(p,cyl,(0,by+.12,Hh+T*.35),(1,1,1),dk,radius=.03,depth=.5,rot=(-.3,0,0))
    elif t=='up': P_(p,cyl,(0,by+.1,Hh+T*.8),(1,1,1),col,radius=.035,depth=.3,rot=(-.9,0,0))
    elif t=='short': P_(p,sph,(0,by,Hh+T*.55),(.05,.1,.05),dk)
    elif t=='curl': P_(p,tor,(0,by+.03,Hh+T*.6),(1,1,1),col,major_radius=.05,minor_radius=.015,rot=(0,1.57,0))
    elif t=='bushy': P_(p,sph,(0,by+.15,Hh+T*.55),(.09,.25,.09),col,.95)
    elif t=='tuft': P_(p,cyl,(0,by+.1,Hh+T*.4),(1,1,1),dk,radius=.02,depth=.3,rot=(-.4,0,0)); P_(p,sph,(0,by+.22,Hh+T*.3),(.05,.08,.05),'#2a2a30',.9)
    elif t=='flat': P_(p,cube,(0,by+.12,Hh+T*.35),(.1,.2,.015),dk)
    elif t=='whip': P_(p,cyl,(0,by+.3,Hh+T*.7),(1,1,1),dk,radius=.012,depth=.7,rot=(-.9,0,0))
    elif t=='puff': P_(p,sph,(0,by+.03,Hh+T*.45),(.07,.07,.07),'#fbf8ee')
    if s.get('beard'): P_(p,cone,(0,hy-hs*.5,hz-hs*.8),(1,1,1),'#e8e2d6',radius1=hs*.12,depth=hs*.4,rot=(3.14,0,0))
    lr=s.get('leg_r',.05+T*.04); lt_=s.get('legt_','stick')
    if lt_=='thick': lr*=1.6
    elif lt_=='stick': lr*=.7
    for sx in(-1,1):
        for fy2 in(-1,1):
            P_(p,cyl,(sx*T*.3,fy2*L*.25,(Hh+T*.25)/2),(1,1,1),col if Hh>.3 else dk,radius=lr,depth=Hh+T*.25)
            if lt_=='hoof': P_(p,cyl,(sx*T*.3,fy2*L*.25,.03),(1,1,1),'#2a2a30',radius=lr*1.25,depth=.07)
            elif lt_=='paw': P_(p,sph,(sx*T*.3,fy2*L*.25-.02,.03),(lr*1.6,lr*2.2,.04),dk)
            else: P_(p,sph,(sx*T*.3,fy2*L*.25-.01,.03),(lr*1.2,lr*1.5,.04),dk)
def g_bird(p,c,s):
    z=s['size']; col=s['col']; dk=sh(col,.7)
    P_(p,sph,(0,0,z*.9),(z*.5,z*.6,z*.7),col)
    if s.get('belly'): P_(p,sph,(0,-z*.18,z*.85),(z*.38,z*.4,z*.55),s['belly'])
    hy=-z*.25 if s.get('flat') else -z*.1
    hz=z*1.6; hs=z*.32; P_(p,sph,(0,hy,hz),(hs,hs,hs),col)
    P_(p,cone,(0,hy-hs*.95,hz-hs*.1),(1,1,1),s['beak'],radius1=hs*.28,depth=hs*.7,rot=(math.pi/2,0,0)); _eyes(p,0,hy-hs*.75,hz+hs*.2,hs*.14,hs*.45)
    for sx in(-1,1):
        P_(p,sph,(sx*z*.5,z*.05,z*.95),(z*.1,z*.38,z*.4),dk)
        P_(p,cyl,(sx*z*.18,0,z*.22),(1,1,1),s['legs'],radius=z*.04,depth=z*.45)
        P_(p,sph,(sx*z*.18,-z*.06,.012),(z*.1,z*.14,.012),s['legs'])
        if s.get('ears'): P_(p,cone,(sx*hs*.6,hy,hz+hs*.9),(1,1,1),dk,radius1=hs*.25,depth=hs*.5)
    if s.get('comb'): P_(p,sph,(0,hy,hz+hs*1.0),(hs*.12,hs*.5,hs*.35),s['comb']); P_(p,sph,(0,hy-hs*.8,hz-hs*.55),(hs*.15,hs*.15,hs*.3),s['comb'])
    P_(p,cone,(0,z*.62,z*1.0),(1,1,1),dk,radius1=z*.28,depth=z*.5,rot=(-2.2,0,0))
def _win(p,x,y,z,w,h,col='#8ac0e0'):
    P_(p,cube,(x,y,z),(w/2,.02,h/2),'#5a3a22'); P_(p,cube,(x,y-.015,z),(w/2*.8,.02,h/2*.8),col,0.15)
def g_building(p,c,s):
    w,d,fl,fh=s['w'],s['d'],max(1,s['fl']),s['fh']; col=s['col']; H=fl*fh; rc=s['rc']
    if s.get('tent'):
        R=w/2*1.0; wh=.75*s.get('door_h',1); tc=rc; fl_=sh(rc,.55)
        if s.get('wall_r',.5)>.45:      # bell tent: low wall + cone, pole, door flap, ropes, pegs
            P_(p,cyl,(0,0,wh/2),(1,1,1),tc,.9,radius=R,depth=wh,vertices=16)
            P_(p,cone,(0,0,wh+s.get('roof_h',1)*.6),(1,1,1),sh(tc,1.08),.9,radius1=R*1.08,depth=s.get('roof_h',1)*1.2,vertices=16)
            P_(p,cyl,(0,0,wh+s.get('roof_h',1)*1.25),(1,1,1),'#5a3a22',.6,radius=.03,depth=.35)
            P_(p,cube,(0,-R-.01,wh*.55),(.28,.03,wh*.55),fl_,.9); P_(p,cube,(0,-R-.03,wh*.55),(.2,.02,wh*.5),'#2a2a30',.9)
            for k in range(6):
                a=k*1.0472+.5; P_(p,cyl,(math.cos(a)*(R+.45),math.sin(a)*(R+.45),.12),(1,1,1),'#8a8d95',.4,radius=.015,depth=.25,rot=(0,0,0))
        else:                            # A-frame tent: two sloped panels, back and front triangles, door gap, ridge pole
            hh=1.0*s.get('roof_h',1)+.3; hw_=R*.9; th_=math.atan2(hh,hw_); sl=math.hypot(hh,hw_)
            for sx in(-1,1): P_(p,cube,(sx*hw_/2,0,hh/2),(sl/2,d/2,.025),tc,.9,rot=(0,sx*(1.5708-th_)*-1 if False else sx*th_,0))
            P_(p,cube,(0,0,hh+.02),(.03,d/2+.1,.03),'#5a3a22',.6)
            P_(p,cube,(0,-d/2-.02,hh*.3),(hw_*.3,.02,hh*.3),'#2a2a30',.9)
            for sx in(-1,1):
                for sy in(-1,1): P_(p,cyl,(sx*(hw_+.35),sy*d*.4,.1),(1,1,1),'#8a8d95',.4,radius=.015,depth=.2)
        return
    if s.get('round'): P_(p,cyl,(0,0,H/2),(1,1,1),col,radius=w/2,depth=H,vertices=24)
    else: P_(p,cube,(0,0,H/2),(w/2,d/2,H/2),col,0.5+0.45*s.get('wall_r',.8))
    fy=-(w/2 if s.get('round') else d/2)-.01
    dw=s.get('door_w',.28); P_(p,cube,(s.get('door_x',0)*w*.25,fy,.45*s.get('door_h',1)),(dw,.03,.45*s.get('door_h',1)),s.get('door_col','#5a3a22'))
    if s.get('trim_h'): P_(p,cube,(0,0,s['trim_h']/2),(w/2+.03,d/2+.03,s['trim_h']/2),s.get('trim_col','#7a766e'),0.9)
    nwin=s.get('win',0)
    for f in range(fl):
        for i in range(nwin):
            x=(i-(nwin-1)/2)*(w/(nwin+.5)); 
            if f==0 and abs(x)<.4: continue
            if s.get('round') and abs(x)>w*.25: continue
            _win(p,x,fy,f*fh+fh*.62,s.get('win_w',.34),s.get('win_h',.4),s.get('win_col','#8ac0e0'))
    r=s['roof']; top=H
    if r=='gable':
        rh=min(2.2,max(.35,w*.22*s.get('roof_h',1))); rh=min(rh,w*.45); th_=math.atan2(rh,w/2); sl=(w/2*s.get('roof_o',1)+.12)/math.cos(th_)
        for sx in(-1,1): P_(p,cube,(sx*w/4*s.get('roof_o',1),0,top+rh/2+.04),(sl/2,d/2+.15,.04),rc,0.8,rot=(0,sx*th_,0))
        prism(p,w,d,rh,top-.02,col,0.9)
    elif r=='hip': P_(p,cone,(0,0,top+.5),(1,1,1),rc,radius1=w*.78,depth=1.0*s.get('roof_h',1),vertices=4,rot=(0,0,.7854))
    elif r=='dome':
        dr_=min(w,d)*.44; P_(p,sph,(0,0,top),(dr_,dr_,dr_*.85),s['rc'],0.4); P_(p,cyl,(0,0,top+dr_*.85+.12),(1,1,1),'#d9a62b',radius=.03,depth=.3)
    elif r=='cone': P_(p,cone,(0,0,top+.55),(1,1,1),rc,radius1=w*.62,depth=1.1*s.get('roof_h',1),vertices=24 if s.get('round') else 8)
    else:
        P_(p,cube,(0,0,top+.05),(w/2+.05,d/2+.05,.06),rc,0.8)
        if s.get('battle'):
            for i in range(-4,5):
                for sy in(-1,1): P_(p,cube,(i*w/9,sy*d/2,top+.2),(.1,.08,.12),col)
    if s.get('chim'): P_(p,cube,(w*s.get('chim_x',.28),0,top+.5),(.14,.14,.4),'#8a4a3a')
    if s.get('awning'): P_(p,cube,(0,fy-.25,fh*.85),(w/2*.9,.28,.04),s['awning'],rot=(.35,0,0))
    if s.get('balcony'): P_(p,cube,(0,fy-.2,fh+.02),(.7,.2,.03),'#7a766e')
    if s.get('barn'):
        P_(p,cube,(0,fy,fh*.45),(.7,.03,fh*.45),'#f1eee6'); P_(p,cube,(0,fy-.01,fh*.45),(.62,.02,.04),'#b4433a',rot=(0,.9,0))
    if s.get('minaret'):
        for sx in(-1,1):
            P_(p,cyl,(sx*(w/2+.35),0,2.2),(1,1,1),'#f1eee6',radius=.2,depth=4.4); P_(p,tor,(sx*(w/2+.35),0,3.5),(1,1,1),'#d9a62b',major_radius=.28,minor_radius=.05)
            P_(p,cone,(sx*(w/2+.35),0,4.8),(1,1,1),rc,radius1=.26,depth=.8)
    if s.get('towers'):
        for sx in(-1,1): P_(p,cyl,(sx*w/2,0,H/2+.4),(1,1,1),sh(col,.9),radius=.55,depth=H+.8); P_(p,cone,(sx*w/2,0,H+1.1),(1,1,1),'#8a3a2a',radius1=.7,depth=.9)
    if s.get('blades'):
        bl=1.5+w*.35; hz_=top+.55; hy_=fy-.3; P_(p,cyl,(0,hy_+.1,hz_),(1,1,1),'#5a3a22',.5,radius=.09,depth=.3,rot=(1.5708,0,0))
        for k in range(4):
            a=k*1.5708+.45; ca,sa=math.cos(a),math.sin(a)
            P_(p,cube,(sa*bl/2,hy_-.02,hz_+ca*bl/2),(.045,.03,bl/2),'#8a5a35',.7,rot=(0,a,0))
            P_(p,cube,(sa*bl*.58+ca*.2,hy_-.05,hz_+ca*bl*.58-sa*.2),(.18,.012,bl*.34),'#f1eee6',.9,rot=(0,a,0))
    if s.get('flag'): P_(p,cyl,(0,0,top+.9),(1,1,1),'#555',radius=.025,depth=1.6); P_(p,cube,(.25,0,top+1.5),(.25,.01,.15),'#d63a3a')
    if s.get('cross'): P_(p,cube,(0,fy,H-.35),(.25,.02,.07),'#d63a3a'); P_(p,cube,(0,fy,H-.35),(.07,.02,.25),'#d63a3a')
def _wheel(p,x,y,r,col='#25252e',hub=.45):
    P_(p,cyl,(x,y,r),(1,1,1),col,radius=r,depth=.12,rot=(0,1.5708,0)); P_(p,cyl,(x*1.02,y,r),(1,1,1),'#cfd3dc',radius=r*hub,depth=.13,rot=(0,1.5708,0))
def g_vehicle(p,c,s):
    L,W,H=s['L'],s['W'],s['H']; col=s['col']; n=s.get('wheels',4)
    r=H*.28 if not s.get('big_rear') else H*.3
    P_(p,cube,(0,0,r+H*.35),(W/2,L/2,H*.35),col,0.5)
    if s.get('cab') and n>=6:   # truck: forward cab, lower cargo deck behind, rails, bumper
        P_(p,cube,(0,L*.22,r+H*.5),(W*.52,L*.42,H*.5),'#d9d5c8',0.7)
        for sx in(-1,1): P_(p,cube,(sx*W*.5,L*.22,r+H*.78),(.03,L*.42,.05),'#8a8d95',0.6)
        P_(p,cube,(0,-L*.5-.03,r+H*.18),(W*.5,.05,.06),'#3a3a42',0.7)
        for sx in(-1,1): P_(p,cube,(sx*W*.34,-L*.5-.04,r+H*.3),(.09,.04,.05),'#f0e3a8',0.3)
        P_(p,cube,(0,-L*.28,r+H*.68),(W*.45,L*.18,H*.32),sh(col,1.15),0.5)
        P_(p,cube,(0,-L*.28-.19,r+H*.7),(W*.4,.02,H*.22),'#8ac0e0',0.1)
    elif s.get('cab'): P_(p,cube,(0,-L*.3,r+H*.95),(W*.45,L*.18,H*.32),sh(col,1.15),0.5); P_(p,cube,(0,-L*.3-.2,r+H*.98),(W*.4,.02,H*.22),'#8ac0e0',0.1)
    elif s.get('windows'):
        for i in range(5): P_(p,cube,(0,-L*.4+i*L*.2,r+H*.55),(W/2+.01,L*.08,H*.14),'#8ac0e0',0.1)
    if s.get('big_rear'):   # tractor: front hood, exhaust pipe, rear fenders over the big wheels
        P_(p,cyl,(W*.28,-L*.45,r+H*1.02),(1,1,1),'#3a3a42',.5,radius=.045,depth=.55); P_(p,cube,(0,L*.3,r+H*.78),(W*.5,L*.2,.04),sh(col,.8),0.6)
    ys=[-L*.33,L*.33] if n<=4 else [-L*.35,L*.15,L*.38]
    for y in ys:
        for sx in(-1,1):
            rr=r*(1.5 if (s.get('big_rear') and y>0) else 1); _wheel(p,sx*(W/2+.02),y,rr)
def g_bike(p,c,s):
    _wheel(p,0,-.5,.34); _wheel(p,0,.5,.34); col=s['col']
    P_(p,cyl,(0,0,.5),(1,1,1),col,radius=.025,depth=1.0,rot=(1.5708,0,0)); P_(p,cyl,(0,.2,.6),(1,1,1),col,radius=.025,depth=.5,rot=(.4,0,0)); P_(p,cyl,(0,-.45,.6),(1,1,1),col,radius=.025,depth=.55,rot=(-.2,0,0))
    P_(p,cube,(0,.2,.85),(.05,.12,.02),'#25252e'); P_(p,cube,(0,-.48,.9),(.22,.02,.02),'#25252e')
def g_boat(p,c,s):
    P_(p,sph,(0,0,.25),(.5,1.3,.3),s['col'],0.5); P_(p,cube,(0,0,.5),(.46,1.15,.02),'#a8683f'); P_(p,cyl,(0,-.1,1.4),(1,1,1),'#8a5a35',radius=.03,depth=1.8); P_(p,cube,(.3,-.1,1.5),(.3,.01,.55),'#f1eee6',rot=(0,0,.1))
def g_plane(p,c,s):
    P_(p,sph,(0,0,1.2),(.28,1.3,.28),s['col'],0.3); P_(p,cube,(0,-.1,1.2),(1.5,.25,.03),sh(s['col'],.85)); P_(p,cube,(0,1.1,1.45),(.5,.15,.03),sh(s['col'],.85)); P_(p,cube,(0,1.15,1.45),(.03,.15,.3),'#d63a3a'); P_(p,sph,(0,-1.2,1.22),(.1,.1,.1),'#555')
def g_cart(p,c,s):
    P_(p,cube,(0,0,.7),(.6,.9,.2),s['col'],0.8); 
    for sx in(-1,1): _wheel(p,sx*.65,0,.4,'#6a4a2a')
    P_(p,cyl,(0,-1.5,.65),(1,1,1),'#6a4a2a',radius=.04,depth=1.4,rot=(1.5708,0,0))
def g_nature(p,c,s):
    k=s['gen']; col=s['col']
    if k=='pine':
        P_(p,cyl,(0,0,.3),(1,1,1),'#7a4a2a',radius=.12,depth=.6)
        for i,(z,r) in enumerate([(.9,.9),(1.5,.7),(2.1,.5)]): P_(p,cone,(0,0,z),(1,1,1),sh(col,1+i*.08),radius1=r,depth=1.0,vertices=12)
    elif k=='bush':
        for x,y,r in[(0,0,.45),(.4,.1,.35),(-.4,.05,.32),(.1,-.3,.3)]: P_(p,sph,(x,y,r),(r,r,r),col,0.9)
    elif k=='rock': P_(p,sph,(0,0,.3),(.6,.45,.35),col,0.9); P_(p,sph,(.4,.1,.18),(.3,.25,.2),sh(col,.9),0.9)
    elif k=='hill': P_(p,sph,(0,0,0),(3,2.4,1.2),col,0.95)
    elif k=='pond': P_(p,cyl,(0,0,.02),(1,.7,1),col,0.05,radius=1.4,depth=.04,vertices=32); P_(p,tor,(0,0,.03),(1,.7,1),'#8a8d95',major_radius=1.4,minor_radius=.1)
    elif k=='hay': P_(p,cyl,(0,0,.45),(1,1,1),col,0.95,radius=.55,depth=.9); P_(p,cone,(0,0,1.15),(1,1,1),sh(col,.9),0.95,radius1=.55,depth=.5)
    elif k=='wheat':
        import random; r=random.Random(5)
        for i in range(60): x,y=r.uniform(-1.2,1.2),r.uniform(-1.0,1.0); P_(p,cyl,(x,y,.3),(1,1,1),col,radius=.015,depth=.6); P_(p,sph,(x,y,.62),(.03,.03,.08),sh(col,1.1))
    elif k=='cactus':
        P_(p,cyl,(0,0,.7),(1,1,1),col,radius=.2,depth=1.4); P_(p,sph,(0,0,1.4),(.2,.2,.2),col)
        for sx in(-1,1): P_(p,cyl,(sx*.38,0,.9),(1,1,1),col,radius=.1,depth=.5); P_(p,cyl,(sx*.28,0,.6),(1,1,1),col,radius=.1,depth=.3,rot=(0,1.5708,0))
    elif k=='dune': P_(p,sph,(0,0,0),(3,2,.8),col,0.95)
    elif k=='well':
        P_(p,cyl,(0,0,.4),(1,1,1),col,radius=.55,depth=.8,vertices=16); P_(p,cyl,(0,0,.82),(1,1,1),'#25303a',radius=.42,depth=.02)
        for sx in(-1,1): P_(p,cyl,(sx*.55,0,1.2),(1,1,1),'#7a4a2a',radius=.04,depth=1.2)
        P_(p,cube,(0,0,1.85),(.7,.2,.05),'#a8442a',rot=(0,0,0))
def g_interior(p,c,s):
    k=s['gen']; col=s['col']; dk=sh(col,.75)
    if k=='sofa': P_(p,cube,(0,0,.3),(.9,.4,.2),col,0.9); P_(p,cube,(0,.32,.6),(.9,.1,.3),dk,0.9); [P_(p,cube,(sx*.85,0,.45),(.1,.4,.25),dk,0.9) for sx in(-1,1)]
    elif k=='bed': P_(p,cube,(0,0,.25),(.55,1.0,.2),'#a8683f'); P_(p,cube,(0,0,.5),(.5,.95,.12),'#f1eee6',0.95); P_(p,cube,(0,.35,.55),(.5,.6,.07),col,0.95); P_(p,sph,(0,-.75,.65),(.3,.18,.1),'#fbfbf6',0.95)
    elif k=='wardrobe': P_(p,cube,(0,0,1.0),(.6,.3,1.0),col,0.8); [P_(p,cube,(sx*.3,-.31,1.0),(.28,.01,.9),dk,0.8) for sx in(-1,1)]; [P_(p,sph,(sx*.06,-.33,1.0),(.025,.025,.025),'#d9a62b',.3) for sx in(-1,1)]
    elif k=='shelf':
        P_(p,cube,(0,0,.9),(.55,.15,.9),col,0.8)
        for i in range(4):
            P_(p,cube,(0,-.02,.3+i*.45),(.5,.16,.02),dk); 
            for j in range(4): P_(p,cube,(-.35+j*.2,-.04,.4+i*.45),(.05,.1,.15),['#d63a3a','#2f6fd6','#2e9a5a','#f0c93a'][(i+j)%4])
    elif k=='stove': P_(p,cube,(0,0,.45),(.4,.35,.45),col,0.4); [P_(p,cyl,(x,-.05,.92),(1,1,1),'#25252e',radius=.09,depth=.03) for x in(-.18,.18)]; P_(p,cube,(0,-.36,.4),(.3,.01,.2),'#25252e',0.2)
    elif k=='door': P_(p,cube,(0,0,1.0),(.45,.05,1.0),col,0.8); P_(p,sph,(.32,-.06,1.0),(.04,.04,.04),'#d9a62b',.3)
    elif k=='window': P_(p,cube,(0,0,1.4),(.55,.04,.55),'#5a3a22'); P_(p,cube,(0,-.02,1.4),(.48,.03,.48),col,.1); P_(p,cube,(0,-.04,1.4),(.02,.03,.48),'#5a3a22'); P_(p,cube,(0,-.04,1.4),(.48,.03,.02),'#5a3a22')
    elif k=='rug': P_(p,cube,(0,0,.015),(1.0,.7,.015),col,0.95); P_(p,cube,(0,0,.03),(.8,.5,.01),'#e8c07a',0.95); P_(p,cube,(0,0,.04),(.5,.28,.01),col,0.95)

def g_vehicle2(p,c,s):
    ty=s['type']; L,W,H=s['L'],s['W'],s['H']; col=s['col']; c2=s['col2']; rg=s['rough']; tint=s['tint']
    r=min(H*s['wr'],H*.3); big=ty in('bus','truck'); r=r*(1.25 if big else 1)
    y0=-L/2; z0=r*.75
    def Y(f): return y0+L*f            # f: 0 front .. 1 back
    def box(f0,f1,za,zb,w,cl,rough=rg,**k):
        P_(p,cube,(0,(Y(f0)+Y(f1))/2,(za+zb)/2),(w/2,L*(f1-f0)/2,(zb-za)/2),cl,rough,**k)
    def glass(f0,f1,za,zb,w,front=True,back=True):
        ym=(Y(f0)+Y(f1))/2; hl=L*(f1-f0)/2; zm=(za+zb)/2; hh=(zb-za)/2
        for sx in(-1,1): P_(p,cube,(sx*(w/2+.006),ym,zm),(.012,hl*.86,hh*.7),tint,.1)
        if front: P_(p,cube,(0,Y(f0)-.006,zm),(w/2*.86,.012,hh*.7),tint,.1)
        if back: P_(p,cube,(0,Y(f1)+.006,zm),(w/2*.8,.012,hh*.6),tint,.1)
    ch=s['cabh']; cw=W*s['cabw']
    # lower body height
    bt=z0+H*(.34 if ty in('sedan','hatch','jeep','pickup') else .3)
    if ty in('sedan','hatch','taxi'):
        box(0,1,z0,bt,W,col)
        f0=s['cabx']*.55+.22; f1=min(.97,f0+.28+s['cabl']*.5) if ty!='sedan' else min(.8,f0+.3+s['cabl']*.25)
        if ty=='hatch': f1=.96
        top=bt+H*(.38+ch*.3)
        box(f0,f1,bt,top,cw,col if s['cabk']!='slant' else sh(col,1.1))
        box(f0-.02,f1+.02,top,top+.03,cw*1.03,sh(col,1.15))
        glass(f0,f1,bt+.02,top-.02,cw)
        rz=top+.03
    elif ty=='van':
        box(0,1,z0,bt,W,col); top=z0+H*.95
        box(.18,1,bt,top,W*.97,col); glass(.18,.34,bt+H*.12,top-.05,W*.97,back=False)
        for k in range(int(s['wins'])-3): glass(.4+k*.14,.5+k*.14,bt+H*.18,top-.1,W*.97,False,False)
        rz=top
    elif ty=='pickup':
        box(0,1,z0,bt,W,col); f1=.26+s['cabl']*.35; top=bt+H*(.38+ch*.2)
        box(.3,f1+.3,bt,top,cw,col); glass(.3,f1+.3,bt+.02,top-.02,cw); box(.29,f1+.31,top,top+.03,cw*1.03,sh(col,1.15)); rz=top
        bf=f1+.34
        box(bf,1,bt,bt+H*.18,W*.02,c2); 
        for sx in(-1,1): P_(p,cube,(sx*W*.49,(Y(bf)+Y(1))/2,bt+H*.09),(.025,L*(1-bf)/2,H*.09),col,rg)
        box(bf,1,bt-.01,bt+.01,W*.96,sh(col,.6))
        P_(p,cube,(0,Y(1),bt+H*.09),(W/2,.025,H*.09),col,rg)
    elif ty=='jeep':
        box(0,1,z0,bt,W,col); top=bt+H*.55; f0=.28
        box(f0,.98,bt,top,cw,sh(col,1.05)); glass(f0,.7,bt+.04,top-.04,cw,True,False)
        P_(p,cyl,(0,Y(1)+.1,z0+H*.4),(1,1,1),'#25252e',radius=r*.8,depth=.14,rot=(1.5708,0,0)); rz=top
    elif ty=='bus':
        top=z0+H*.95; box(0,1,z0,top,W,col)
        glass(.0,1,z0+H*.5,top-.08,W,True,True)
        n=int(s['wins'])+2
        for k in range(n): P_(p,cube,(0,0,0),(0,0,0),col,rg) if False else None
        for sx in(-1,1):
            for k in range(n):
                P_(p,cube,(sx*(W/2+.006),Y(.18+k*.74/n+.3/n),z0+H*.65),(.012,L*.3/n,H*.14),tint,.1)
            P_(p,cube,(sx*(W/2+.006),Y(.08),z0+H*.4),(.012,L*.04,H*.34),tint,.1)
        box(0,1,z0+H*.3,z0+H*.36,W*1.01,c2); rz=top
    elif ty=='truck':
        box(0,1,z0,z0+H*.18,W,sh(c2,.7)); fc=.3
        box(0,fc,z0+H*.18,z0+H*.95,W,col); glass(0,fc*.9,z0+H*.5,z0+H*.88,W*.96,True,False)
        box(fc+.03,1,z0+H*.2,z0+H*1.2,W*1.02,c2); rz=z0+H*1.2
    elif ty=='tractor':
        box(0,.5,z0+H*.2,z0+H*.58,W*.7,col); P_(p,cyl,(0,Y(.02),z0+H*.7),(1,1,1),sh(col,.6),radius=.04,depth=.3)
        box(.5,.95,z0+H*.2,z0+H*.5,W*.9,sh(col,.85)); top=z0+H*1.15
        for sx in(-1,1):
            for sy in(.52,.93): P_(p,cyl,(sx*W*.4,Y(sy),(z0+H*.5+top)/2),(1,1,1),'#333',radius=.025,depth=top-z0-H*.5)
        box(.5,.95,top,top+.04,W,c2); glass(.52,.93,z0+H*.5,top-.02,W*.8,True,True); rz=top
    # wheels
    n=int(s['nw']); fr=r; rr=r*(1.6 if ty=='tractor' else 1)
    ax=[.2,.8] if n<=4 else ([.18,.62,.82] if n==6 else [.18,.4,.7,.85])
    if ty=='tractor': ax=[.22,.78]
    for i,f in enumerate(ax):
        rad=rr if (ty=='tractor' and f>.5) else (r*.7 if ty=='tractor' else r)
        for sx in(-1,1):
            _wheel(p,sx*(W/2+.02),Y(f),rad,s['wcol'],s['hubr'])
            if s['fender']>.4 and ty not in('tractor',): P_(p,cyl,(sx*(W/2+.0),Y(f),rad),(1,1,1),sh(col,.8),.5,radius=rad*1.18,depth=.05,rot=(0,1.5708,0))
    # roof extras
    cy=(Y(.4)+Y(.7))/2; rf=s['roof']
    if ty in('bus','van','truck','tractor') and rf in('crate','sack'): rf='box'
    if rf=='box': P_(p,cube,(0,cy,rz+.1),(cw*.4,L*.1,.1),c2,.6)
    elif rf=='ladder':
        for sx in(-1,1): P_(p,cyl,(sx*cw*.35,cy,rz+.06),(1,1,1),'#8a8d95',radius=.015,depth=L*.3,rot=(1.5708,0,0))
        for i in range(4): P_(p,cyl,(0,cy-L*.12+i*L*.08,rz+.06),(1,1,1),'#8a8d95',radius=.012,depth=cw*.7,rot=(0,1.5708,0))
    elif rf=='lightbar': P_(p,cube,(0,cy,rz+.04),(cw*.35,.05,.04),'#d63a3a',.3); P_(p,cube,(cw*.18,cy,rz+.045),(cw*.17,.05,.04),'#2f6fd6',.3)
    elif rf=='antenna': P_(p,cyl,(cw*.3,cy+L*.1,rz+.25),(1,1,1),'#333',radius=.01,depth=.5)
    elif rf=='crate' and ty not in('bus','van','truck','tractor'): P_(p,cube,(0,cy,rz+.12),(cw*.35,L*.08,.12),'#a8683f',.8)
    if ty=='taxi': P_(p,cube,(0,cy,rz+.05),(.2,.07,.05),'#f1eee6',.3)
    # front details
    for sx in(-1,1): P_(p,sph,(sx*W*.34,y0-.01,z0+H*.2),(.07,.03,.07),s['lamp'],.2)
    P_(p,cube,(0,y0-.015,z0+H*.12),(W*.3*(.5+s['grille']),.02,.03+.05*s['grille']),'#2a2a30',.4)
    P_(p,cube,(0,y0-.02,z0-.02),(W/2,.03,.05),s['bump'],.5)
    P_(p,cube,(0,-y0+.02,z0-.02),(W/2,.03,.05),s['bump'],.5)
    if s['spoil']>.15 and ty in('sedan','hatch'): P_(p,cube,(0,Y(1),bt+H*.2),(W/2*.9,.05,.03),c2,.5)
    if s['stw']>.12 and ty in('sedan','hatch','van','jeep','pickup'): box(0,1,bt-H*.1,bt-H*.1+H*.05,W*1.005,c2)
def g_vx(p,c,s):
    ty=s['type']; L,W,H=s['L'],s['W'],s['H']; col=s['col']; c2=s['col2']; rg=s['rough']; tint=s['tint']; u=s['u']
    PI2=1.5708
    if ty=='motorbike':
        r=H*.27; yf,yb=-L*.36,L*.34
        for y in(yf,yb): P_(p,cyl,(0,y,r),(1,1,1),'#25252e',rg,radius=r,depth=.045+.02*u[0],rot=(0,PI2,0)); P_(p,cyl,(0,y,r),(1,1,1),'#cfd3dc',.3,radius=r*.45,depth=.075+.03*u[0],rot=(0,PI2,0))
        P_(p,cube,(0,L*.1,r*1.5),(.07,L*.2,.05),'#3a3a44',.5)                       # frame
        P_(p,cube,(0,-L*.02,r*2.15+u[1]*.05),(.1+.04*u[1],L*.13,.08),col,rg)         # tank
        P_(p,cube,(0,L*.17,r*2.0),(.09,L*.14,.04),'#2a2a30',.8)                       # seat
        P_(p,cube,(0,L*.02,r*1.2),(.1,.1,.09),'#6a6e78',.4)                          # engine
        P_(p,cyl,(0,yf+L*.04,r*1.5),(1,1,1),'#8a8d95',.3,radius=.02,depth=r*1.8,rot=(.35,0,0))
        P_(p,cyl,(0,yf+L*.02,r*2.45),(1,1,1),'#2a2a30',.4,radius=.015,depth=.5+.2*u[2],rot=(0,PI2,0))
        P_(p,sph,(0,yf-.02,r*2.2),(.07,.05,.07),s['lamp'],.2)
        P_(p,cyl,(.09,L*.15,r*.9),(1,1,1),'#8a8d95',.3,radius=.025,depth=L*.3,rot=(PI2,0,0))
        P_(p,cube,(0,yb+.05,r*1.45),(.05,.14,.015),col,rg)
        if u[3]>.5: P_(p,cube,(0,L*.36,r*2.1),(.12,.08,.1),c2,rg)
    elif ty=='train':
        n=int(s['n']); cl=L/n; r=H*.17; z0=r*1.4
        P_(p,cube,(0,0,.03),(W*.35,L/2+.1,.03),'#6a5a4a',.9)
        for sx in(-1,1): P_(p,cube,(sx*W*.3,0,.08),(.025,L/2+.1,.025),'#8a8d95',.3)
        for k in range(int(L*2.5)): P_(p,cube,(0,-L/2+k*.4,.045),(W*.42,.05,.015),'#4a3a2a',.9)
        for i in range(n):
            yc=-L/2+cl*(i+.5); loco=(i==0)
            bh=H*(.8 if loco else .75); cc=col if loco else c2
            P_(p,cube,(0,yc,z0+bh/2),(W/2,cl*.46,bh/2),cc,rg)
            P_(p,cube,(0,yc,z0+bh+.02),(W/2*1.03,cl*.47,.03),sh(cc,.6),rg)
            if loco:
                P_(p,cyl,(0,yc-cl*.3,z0+bh+H*.12),(1,1,1),'#2a2a30',.6,radius=.07+.03*u[0],depth=H*.25)
                P_(p,cube,(0,yc-cl*.47,z0+bh*.4),(W*.5,.05,bh*.3),'#ffcc33',.5)
                P_(p,sph,(0,yc-cl*.47,z0+bh*.75),(.07,.03,.07),s['lamp'],.2)
                for sx in(-1,1): P_(p,cube,(sx*(W/2+.006),yc+cl*.1,z0+bh*.62),(.012,cl*.16,bh*.2),tint,.1)
            else:
                for k in range(int(s['wins'])):
                    for sx in(-1,1): P_(p,cube,(sx*(W/2+.006),yc-cl*.36+k*(cl*.72/max(1,s['wins']-1)),z0+bh*.62),(.012,cl*.05,bh*.16),tint,.1)
            for yy in(yc-cl*.3,yc+cl*.3):
                for sx in(-1,1): P_(p,cyl,(sx*W*.3,yy,r),(1,1,1),'#25252e',.5,radius=r,depth=.07,rot=(0,PI2,0))
            if i<n-1: P_(p,cube,(0,yc+cl*.5,z0+bh*.2),(.03,cl*.05,.03),'#2a2a30',.5)
    elif ty=='helicopter':
        P_(p,sph,(0,0,H*.45),(W*.5,L*.28,H*.28),col,rg)
        P_(p,sph,(0,-L*.15,H*.5),(W*.4,L*.14,H*.2),tint,.1)
        P_(p,cube,(0,L*.4,H*.55),(.05+.02*u[0],L*.28,.05+.02*u[0]),col,rg)
        P_(p,cube,(0,L*.66,H*.7),(.025,.06,H*.15),c2,rg)
        P_(p,cyl,(W*.06,L*.68,H*.74),(1,1,1),'#2a2a30',.4,radius=H*.12,depth=.02,rot=(0,PI2,0))
        P_(p,cyl,(0,0,H*.78),(1,1,1),'#3a3a44',.4,radius=.03,depth=H*.15)
        nb=int(s['n'])
        for k in range(nb): P_(p,cube,(0,0,H*.87),(L*.04,L*.42,.012),'#2a2a30',.4,rot=(0,0,k*3.1416/nb))
        for sx in(-1,1):
            P_(p,cyl,(sx*W*.4,0,H*.08),(1,1,1),'#3a3a44',.4,radius=.025,depth=L*.5,rot=(PI2,0,0))
            for yy in(-L*.12,L*.12): P_(p,cyl,(sx*W*.38,yy,H*.25),(1,1,1),'#3a3a44',.4,radius=.02,depth=H*.35)
        P_(p,cube,(0,0,H*.3),(W*.3,L*.18,.02),c2,rg)
    elif ty=='bridge':
        bt=s['btype']; dz=H*.5; hw=W/2
        P_(p,cube,(0,0,dz),(hw,L/2,.06),'#6a6e78',.7); P_(p,cube,(0,0,dz+.065),(hw*.97,L/2,.01),'#3a3a44',.9)
        for sx in(-1,1): P_(p,cube,(sx*(hw-.03),0,dz+.12),(.025,L/2,.07),'#d0d4dc',.5)
        nk=int(s['n'])
        if bt=='arch':
            import math
            for k in range(0,21):
                t=k/20; y=-L/2+L*t; z=dz-.05+ (H*.5)*(4*t*(1-t))*(-1)+H*.5*4*t*(1-t)
                P_(p,cube,(0,y,dz+H*.45*4*t*(1-t)),(hw*.9,L*.03,.04),col,rg)
                if k%3==0: 
                    for sx in(-1,1): P_(p,cyl,(sx*hw*.85,y,(dz+H*.45*4*t*(1-t)+dz)/2),(1,1,1),c2,.5,radius=.02,depth=max(.02,H*.45*4*t*(1-t)))
            for y in(-L/2,L/2):
                P_(p,cube,(0,y,dz/2),(hw,.08,dz/2),'#8a8d95',.8)
        elif bt=='beam':
            for k in range(nk+1):
                y=-L/2+L*k/nk; P_(p,cube,(0,y,dz/2),(hw*.8,.07,dz/2),'#8a8d95',.8)
            P_(p,cube,(0,0,dz-.1),(hw*.9,L/2,.04),col,rg)
        else:
            for y in(-L*.28,L*.28):
                for sx in(-1,1): P_(p,cube,(sx*hw*.9,y,(dz+H*.8)/2),(.05,.05,(H*.8-dz)/2+dz/2),col,rg)
                P_(p,cube,(0,y,H*.75),(hw,.04,.03),col,rg)
                P_(p,cube,(0,y,dz/2),(hw*.9,.07,dz/2),'#8a8d95',.8) if False else None
            for sx in(-1,1):
                for k in range(0,11):
                    t=k/10; y=-L/2+L*t; zc=dz+(H*.75-dz)*(1-((y/(L*.28))**2 if abs(y)<L*.28 else (1+((abs(y)-L*.28)/(L*.22)))*0+1)) if abs(y)<=L*.28 else dz+(H*.75-dz)*(1-(abs(y)-L*.28)/(L*.22))
                    P_(p,cyl,(sx*hw*.9,y,(zc+dz)/2),(1,1,1),'#d0d4dc',.4,radius=.008,depth=max(.02,zc-dz))
    elif ty=='road':
        P_(p,cube,(0,0,.02),(W/2,L/2,.02),'#3a3a40',.9)
        for k in range(int(L*2)): P_(p,cube,(0,-L/2+.25+k*.5,.045),(.03,.12,.005),'#f1eee6',.8)
        for sx in(-1,1):
            P_(p,cube,(sx*(W/2+.15),0,.04),(.15,L/2,.04),'#b8b2a4',.9); P_(p,cube,(sx*(W/2-.02),0,.025),(.01,L/2,.01),'#f1eee6',.8)
            for k in range(int(s['n'])):
                y=-L/2+L*(k+.5)/s['n']; P_(p,cyl,(sx*(W/2+.2),y,.6),(1,1,1),'#3a3a44',.4,radius=.015,depth=1.1); P_(p,sph,(sx*(W/2+.1),y,1.12),(.05,.05,.04),s['lamp'],.2)
        if u[0]>.5:
            for k in range(6): P_(p,cube,(0,-W*.4+k*W*.16,.05),(W*.05,.04+.01*u[1],.005),'#f1eee6',.8) if False else None
            for k in range(7): P_(p,cube,(-W*.45+k*W*.15,0,.046),(W*.045,.12,.004),'#f1eee6',.8)
def g_ox(p,c,s):
    ty=s['type']; W,D,H=s['W'],s['D'],s['H']; col=s['col']; c2=s['col2']; rg=s['rough']; u=s['u']; dk=sh(col,.7); gold='#d9a62b'; PI2=1.5708
    def B(x,y,z,w,d,h,cl=col,r=rg,**k): P_(p,cube,(x,y,z),(w/2,d/2,h/2),cl,r,**k)
    if ty=='sofa':
        sh_=H*.45; B(0,0,sh_/2+.08,W*.97,D*.96,sh_,col)                                  # base
        B(0,D*.36,H*.7,W,D*.28,H*.6,sh(col,1.08))                                   # back
        aw=W*(.08+.08*u[0])
        ah=H*(.5+.2*u[1])
        for sx in(-1,1): B(sx*(W/2-aw/2),0,.08+ah/2,aw,D*1.03,ah,dk)         # arms
        n=2+int(u[2]*2)
        for i in range(n): B(-W/2+aw+(W-2*aw)*(i+.5)/n,-D*.06,sh_+.08+.04,(W-2*aw)/n*.96,D*.7,.09,sh(col,1.18),.95)
        for sx in(-1,1):
            for sy in(-1,1): B(sx*(W/2-.06),sy*(D/2-.06),.04,.07,.07,.08,'#3a2a1a',.6)
    elif ty=='bed':
        B(0,0,H*.22,W,D,H*.3,'#a8683f',.7); B(0,-0.02,H*.42,W*.96,D*.94,H*.14,'#f1eee6',.95)
        B(0,D*.15,H*.52,W*.97,D*.64,H*.08,col,.95)
        for sx in(-1,1): P_(p,sph,(sx*W*.24,-D*.38,H*.56),(W*.2,D*.1,H*.08),'#fbfaf4',.95)
        B(0,D/2-.03,H*.55+u[0]*H*.3,W,.07,H*.9+u[0]*H*.5-H*.3 if False else H*.5+u[0]*H*.5,'#8a5a35',.7)
        if u[1]>.5: B(0,-D/2-.01,H*.5,W*1.01,.05,H*.5,'#8a5a35',.7)
    elif ty=='wardrobe':
        B(0,0,H/2,W,D,H,col,.8); n=2+int(u[0]*2)
        for i in range(n):
            x=-W/2+W*(i+.5)/n; B(x,-D/2-.008,H*.5,W/n*.92,.015,H*.9,dk,.8)
            P_(p,sph,(x+(W/n*.38)*(1 if i%2==0 else -1),-D/2-.03,H*.5),(.025,.025,.025),gold,.3)
        B(0,0,H+.03,W*1.04,D*1.04,.06,sh(col,.8),.8)
        if u[1]>.5: B(0,-D/2-.01,H*.1,W,.02,.2,sh(col,.6))
    elif ty=='shelf':
        B(0,D/2-.015,H/2,W,.03,H,col,.8)
        for sx in(-1,1): B(sx*(W/2-.015),0,H/2,.03,D,H,col,.8)
        ns=3+int(u[0]*3)
        for i in range(ns+1): B(0,0,H*i/ns+.015,W*.97,D,.03,dk)
        pal=['#d63a3a','#2f6fd6','#2e9a5a','#f0c93a','#7a4cc2','#e8884a']
        for i in range(ns):
            x=-W/2+.06; k=0
            while x<W/2-.1:
                bw=.04+((i*7+k*3)%5)*.012; bh=H/ns*(.55+((i+k)%4)*.1)
                B(x+bw/2,D*.05,H*i/ns+.03+bh/2,bw,D*.7,bh,pal[(i+k)%6],.8); x+=bw+.005; k+=1
                if (i+k)%7==0: x+=W*.12
    elif ty=='stove':
        B(0,0,H/2,W,D,H,col,.4); nb=2+int(u[0]*2)
        for i in range(nb): P_(p,cyl,(-W*.25+W*.5*(i%2),-D*.15+D*.3*(i//2),H+.01),(1,1,1),'#25252e',.4,radius=.07+.02*u[1],depth=.025)
        B(0,-D/2-.005,H*.42,W*.8,.015,H*.45,'#25252e',.2); B(0,-D/2-.03,H*.7,W*.7,.02,.025,'#d0d4dc',.2)
        for i in range(3): P_(p,sph,(-W*.25+i*W*.25,-D/2-.01,H*.9),(.025,.015,.025),'#d0d4dc',.3)
    elif ty=='fridge':
        B(0,0,H/2,W,D,H,col,.3); sp=H*(.35+.2*u[0]); B(0,-D/2-.006,sp,W,.012,.015,'#2a2a30',.5)
        for z in(sp+.15,sp-.15): B(W*.38,-D/2-.025,z,.025,.03,.25,'#d0d4dc',.2)
    elif ty=='tv':
        B(0,0,H*.55,W,D*.3,H*.7,'#1a1a20',.3); B(0,-D*.16,H*.56,W*.92,.01,H*.62,s['tint'],.05)
        B(0,0,H*.08,W*.3,D,.04,'#3a3a44',.4); B(0,0,H*.03,W*.5,D*.9,.02,'#3a3a44',.4)
    elif ty=='desk':
        B(0,0,H-.025,W,D,.05,col,.7)
        for sx in(-1,1):
            for sy in(-1,1): B(sx*(W/2-.04),sy*(D/2-.04),H/2,.05,.05,H,dk,.7)
        if u[0]>.4: B(W*.28,0,H*.62,W*.36,D*.9,H*.7,dk,.7); [B(W*.28,-D*.46,H*.35+i*H*.22,W*.32,.01,H*.18,sh(col,1.2)) for i in range(3)]
        B(-W*.15,0,H+.12,.35,.02,.25,'#1a1a20',.3,rot=(.0,0,0)); B(-W*.15,-.02,H+.1,.3,.01,.2,s['tint'],.05)
    elif ty=='sink':
        P_(p,cyl,(0,0,H*.4),(1,1,1),col,.3,radius=W*.12,depth=H*.8); B(0,D*.3,H*.45,W*.5,D*.2,H*.9,col,.3) if u[0]>.6 else None
        B(0,0,H*.88,W,D,H*.1,col,.2); B(0,-D*.04,H*.935,W*.7,D*.6,.03,s['tint'],.05)
        P_(p,cyl,(0,D*.38,H*1.0),(1,1,1),'#c0c4cc',.2,radius=.02,depth=.2); B(0,D*.28,H*1.1,.02,D*.25,.02,'#c0c4cc',.2)
        B(0,D*.46,H*1.15,W,.03,H*.5,'#d9d6cc',.6)
    elif ty=='bathtub':
        B(0,0,H*.45,W,D,H*.9,col,.2); B(0,0,H*.9,W*.86,D*.8,.03,s['tint'],.05)
        for sx in(-1,1):
            for sy in(-1,1): B(sx*(W/2-.1),sy*(D/2-.1),.03,.1,.1,.06,'#c0c4cc',.3)
        P_(p,cyl,(-W*.45,0,H+.1),(1,1,1),'#c0c4cc',.2,radius=.02,depth=.22)
    elif ty=='bucket':
        P_(p,cone,(0,0,H/2),(1,1,1),col,.4,radius1=W*.5,radius2=W*.36,depth=H,vertices=20)
        P_(p,cyl,(0,0,H),(1,1,1),dk,.5,radius=W*.5,depth=.02,vertices=20); P_(p,cyl,(0,0,H+.001),(1,1,1),'#3a2a1a',.9,radius=W*.45,depth=.02,vertices=20)
        P_(p,tor,(0,0,H+.05),(1,1,1),'#8a8d95',.3,major_radius=W*.45,minor_radius=.012,rot=(PI2,0,0))
        if u[0]>.5: P_(p,cyl,(0,0,H*.6),(1,1,1),c2,.5,radius=W*.5*.88,depth=.05,vertices=20)
    elif ty=='ladder':
        n=int(4+u[0]*6)
        for sx in(-1,1): B(sx*W*.45,0,H/2,.05,.04,H,col,.7)
        for i in range(n): B(0,0,H*(i+.8)/(n+.4),W*.9,.04,.03,dk,.7)
    elif ty=='clock':
        P_(p,cyl,(0,0,H/2),(1,1,1),col,.4,radius=W*.5,depth=D,vertices=24,rot=(PI2,0,0)); P_(p,cyl,(0,-D/2-.003,H/2),(1,1,1),'#f1eee6',.5,radius=W*.44,depth=.01,vertices=24,rot=(PI2,0,0))
        B(0,-D/2-.01,H/2+W*.12,.015,.008,W*.26,'#1a1a20',.3); B(W*.07,-D/2-.011,H/2,W*.18,.008,.015,'#1a1a20',.3)
        for k in range(12): a=k*.5236; P_(p,cube,(math.sin(a)*W*.38,-D/2-.008,H/2+math.cos(a)*W*.38),(.008,.004,.008),'#1a1a20',.3)
    elif ty=='piano':
        B(0,0,H*.55,W,D,H*.7,col,.3); B(0,-D*.6,H*.5,W,D*.3,.05,col,.3)
        for i in range(int(W/.07)): B(-W/2+.035+i*.07,-D/2-.12,H*.56,.06,.2,.02,'#f1eee6',.4)
        for sx in(-1,1): B(sx*(W/2-.05),-D*.75,H*.25,.06,.06,H*.5,dk,.4)
        B(0,D*.1,H*.95,W,D*.8,.03,sh(col,1.1),.3,rot=(-.35 if u[0]>.5 else 0,0,0))
    elif ty=='table2':
        pass
def g_obj2(p,c,s):
    col=s['col']; c2=s['col2']; rg=s['rough']; z=s.get('legl',0)
    tilt=s['wear']*.18
    if s['legs']:
        n=int(s['legs']); R=s['tr'][0]*.85
        for i in range(n):
            a=i*6.2832/n+.4; P_(p,cyl,(math.cos(a)*R*s['splay'],math.sin(a)*R*s['splay'],z/2),(1,1,1),c2,radius=.04+s['leg_t']*.04,depth=z+.05,rot=(math.sin(a)*s['splay']*.25,-math.cos(a)*s['splay']*.25,0))
    for i in range(int(s['nt'])):
        sp,r,h=s['tsh'][i],s['tr'][i],s['th'][i]
        if sp=='cyl': P_(p,cyl,(0,0,z+h/2),(1,1,1),col if i%2==0 else c2,rg,radius=r,depth=h,vertices=24)
        elif sp=='box': P_(p,cube,(0,0,z+h/2),(r,r*s['asp'],h/2),col if i%2==0 else c2,rg,rot=(0,0,tilt*i))
        elif sp=='sph': P_(p,sph,(0,0,z+h/2),(r,r,h/2*1.1),col if i%2==0 else c2,rg)
        else: P_(p,cone,(0,0,z+h/2),(1,1,1),col if i%2==0 else c2,rg,radius1=r,depth=h,vertices=24)
        z+=h*.96
    if s.get('base_w'): P_(p,cyl,(0,0,.02),(1,1,1),s.get('col3',c2),.8,radius=s['tr'][0]*s['base_w'],depth=.04,vertices=24)
    top=z
    o=s['orn']
    os_=s.get('orn_s',1)
    if o=='finial': P_(p,sph,(0,0,top+.08*os_),(.08*os_,.08*os_,.1*os_),s.get('col3',c2),.3); P_(p,cone,(0,0,top+.2*os_),(1,1,1),s.get('col3',c2),.3,radius1=.05*os_,depth=.2*os_)
    elif o=='band': P_(p,tor,(0,0,top*.5),(1,1,1),c2,.4,major_radius=s['tr'][0]*1.02,minor_radius=.04)
    elif o=='knobs':
        for sx in(-1,1): P_(p,sph,(sx*s['tr'][0],0,top*.55),(.06,.06,.06),c2,.3)
    elif o=='ring': P_(p,tor,(0,0,top+.03),(1,1,1),c2,.3,major_radius=s['tr'][-1]*.7,minor_radius=.03)
    elif o=='studs':
        for i in range(8): a=i*.785; P_(p,sph,(math.cos(a)*s['tr'][0]*1.0,math.sin(a)*s['tr'][0]*1.0,top*.3),(.04,.04,.04),c2,.2)
    if s['handle']: P_(p,tor,(s['tr'][0]*1.0,0,top*s.get('hz',.6)),(1,1,1),s.get('col3',c2),.4,major_radius=.14*s.get('hw',1),minor_radius=.03,rot=(0,1.5708,0))
    if s['wear']>.5: P_(p,sph,(s['tr'][0]*.6,-s['tr'][0]*.8,top*.3),(.12,.05,.1),sh(col,.6),.95)

def prism(p,w,d,rh,z0,col,r=.9):
    me=bpy.data.meshes.new('prism'); a,b=-d/2,d/2
    V=[(-w/2,a,z0),(w/2,a,z0),(0,a,z0+rh),(-w/2,b,z0),(w/2,b,z0),(0,b,z0+rh)]
    me.from_pydata(V,[],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); me.update()
    o=bpy.data.objects.new('prism',me); bpy.context.collection.objects.link(o); o.data.materials.append(mat(col,r)); o.parent=p; return o
def bx(p,x,y,z,w,d,h,col,r=.7,rot=(0,0,0)): return P_(p,cube,(x,y,z),(w/2,d/2,h/2),col,r,rot=rot)
def lg(p,x,y,z0,z1,rad,col,r=.7,spl=0,sx=0,sy=0):
    return P_(p,cyl,((x+sx*spl*(z1-z0)*.5),(y+sy*spl*(z1-z0)*.5),(z0+z1)/2),(1,1,1),col,r,radius=rad,depth=(z1-z0)*(1+spl*.3),rot=(sy*spl*.9,-sx*spl*.9,0))
def lgs(p,x,y,z0,z1,rad,col,r,spl,sx,sy,shape):
    if shape=='square':
        return bx(p,x,y,(z0+z1)/2,rad*2,rad*2,z1-z0,col,r)
    if shape=='tapered':
        return P_(p,cone,(x,y,(z0+z1)/2),(1,1,1),col,r,radius1=rad*.6,radius2=rad*1.6,depth=z1-z0,vertices=16)
    if shape=='turned':
        h=z1-z0; P_(p,cyl,(x,y,z0+h*.5),(1,1,1),col,r,radius=rad*.8,depth=h)
        for f_ in(.25,.6): P_(p,sph,(x,y,z0+h*f_),(rad*1.5,rad*1.5,rad*1.5),col,r)
        return P_(p,cyl,(x,y,z0+.01),(1,1,1),col,r,radius=rad*1.5,depth=.02)
    return lg(p,x,y,z0,z1,rad,col,r,spl,sx,sy)
def g_furn(p,c,s):
    f=s['fam']; col=s['col']; c2=s['col2']; r=s['rough']; dk=sh(col,.7)
    if f in('chair','stool','bench'):
        sw,sd,sh_,t=s['sw'],s['sd'],s['sh'],s['legt']; th=s['seat_t']; lt=s['legtype']
        if s['round']: P_(p,cyl,(0,0,sh_),(1,1,1),col,r,radius=sw/2,depth=th,vertices=24)
        else: bx(p,0,0,sh_,sw,sd,th,col,r)
        zb=sh_-th/2; dkc=dk if s['legc'] else col
        if lt=='sled':
            for sx in(-1,1):
                bx(p,sx*(sw/2-t*1.2),0,t*.7,t*1.6,sd*1.15,t*1.4,dkc,.4); lg(p,sx*(sw/2-t*1.2),-sd*.38,0,zb,t,dkc,r); lg(p,sx*(sw/2-t*1.2),sd*.38,0,zb,t,dkc,r)
        elif lt=='pedestal':
            lg(p,0,0,0,zb,t*1.8,dkc,r); P_(p,cyl,(0,0,.025),(1,1,1),dkc,r,radius=sw*.42,depth=.05,vertices=24)
            for a in range(5): bx(p,math.cos(a*1.2566)*sw*.3,math.sin(a*1.2566)*sw*.3,.04,sw*.3,t*1.5,.04,dkc,r,rot=(0,0,a*1.2566))
        else:
            pts=[(sx*(sw/2-t*1.5),sy*(sd/2-t*1.5),sx,sy) for sx in(-1,1) for sy in(-1,1)] if s['nlegs']==4 else [(math.cos(a)*sw*.38,math.sin(a)*sw*.38,math.cos(a),math.sin(a)) for a in(1.57,3.67,5.76)]
            for x,y,ux,uy in pts:
                lg(p,x,y,0,zb,t,dkc,r,(s['splay'] if lt=='splay' else 0),ux,uy)
                if lt=='turned':
                    P_(p,sph,(x,y,zb*.5),(t*1.3,t*1.3,t*1.6),dkc,r)
            if s['rung']: P_(p,tor,(0,0,sh_*.4),(1,1,1),dk,.5,major_radius=sw*.38,minor_radius=t*.6)
        if f=='stool':
            br_=s.get('brace','none')
            if br_=='cross':
                bx(p,0,0,sh_*.35,sw*.8,t*.8,t*.8,dk,r,rot=(0,0,.78)); bx(p,0,0,sh_*.35,sw*.8,t*.8,t*.8,dk,r,rot=(0,0,-.78))
            elif br_=='bar': bx(p,0,0,sh_*.3,sw*.8,t*.9,t*.9,dk,r)
            sp_=s.get('seatprof','flat')
            if sp_=='rim': P_(p,tor,(0,0,sh_+th/2),(1,1,1),c2,.4,major_radius=sw/2,minor_radius=.015)
            elif sp_=='dished': P_(p,sph,(0,0,sh_+th*.3),(sw*.5,sw*.5,th*.9),c2,.9)
        if s['cush']>.01:
            if s['round']: P_(p,cyl,(0,0,sh_+th/2+s['cush']/2),(1,1,1),c2,.95,radius=sw*.46,depth=s['cush'],vertices=24)
            else: bx(p,0,0,sh_+th/2+s['cush']/2,sw*.92,sd*.92,s['cush'],c2,.95)
        bs=s.get('bstyle','none')
        if f in('chair','bench') and bs!='none':
            bh=s['bh']; ang=s['bang']; yb=sd/2-t; sn=math.sin(ang)
            def pt(u): return yb+u*sn, sh_+th/2+u*math.cos(ang)
            for sx in(-1,1):
                y_,z_=pt(bh/2); bx(p,sx*(sw/2-t),y_,z_,t*2,t*2,bh,dk,r,rot=(-ang,0,0))
            if bs=='solid': y_,z_=pt(bh/2); bx(p,0,y_,z_,sw-t,t*1.6,bh*.9,col,r,rot=(-ang,0,0))
            elif bs=='slat':
                for u in(.35,.6,.85): y_,z_=pt(bh*u); bx(p,0,y_,z_,sw-t*2,t*1.2,bh*.14,col,r,rot=(-ang,0,0))
            elif bs=='ladder':
                for u in(.25,.5,.75,.97): y_,z_=pt(bh*u); bx(p,0,y_,z_,sw-t*2,t*1.4,bh*.07,col,r,rot=(-ang,0,0))
            elif bs=='spindle':
                y_,z_=pt(bh*.97); bx(p,0,y_,z_,sw,t*1.6,bh*.07,col,r,rot=(-ang,0,0))
                for j in range(6):
                    y_,z_=pt(bh*.5); P_(p,cyl,(-sw*.4+j*sw*.16,y_,z_),(1,1,1),col,r,radius=t*.4,depth=bh*.9,rot=(-ang,0,0))
            else:
                y_,z_=pt(bh*.5); bx(p,0,y_,z_,sw-t*3,t*3.2,bh*.85,c2,.95,rot=(-ang,0,0))
        if f=='chair' and s['arms']!='none':
            for sx in(-1,1):
                if s['arms']=='post': lg(p,sx*(sw/2),-sd*.2,sh_,sh_+s['arm_h'],t*.9,dk,r); bx(p,sx*sw/2,0,sh_+s['arm_h'],t*2.4,sd*.8,t*1.4,col,r)
                else: bx(p,sx*(sw/2+t),0,sh_+s['arm_h']/2,t*2,sd*.95,s['arm_h'],c2,r)
    elif f=='table':
        tw,td,th_,t=s['tw'],s['td'],s['th'],s['legt']; tt=s['top_t']; ts=s['topshape']; lc=s['legcfg']
        if ts=='round': P_(p,cyl,(0,0,th_),(1,1,1),col,r,radius=tw/2,depth=tt,vertices=32); hx=hy=tw/2*.75
        elif ts=='oval': P_(p,cyl,(0,0,th_),(tw/2,td/2,1),col,r,radius=1,depth=tt,vertices=32); hx,hy=tw/2*.75,td/2*.75
        elif ts=='hex': P_(p,cyl,(0,0,th_),(1,1,1),col,r,radius=tw/2,depth=tt,vertices=6); hx=hy=tw/2*.6
        else: bx(p,0,0,th_,tw,td,tt,col,r); hx,hy=tw/2-t*2.2,td/2-t*2.2
        zt=th_-tt/2
        tp=s['topdeco']
        if tp=='inlay': bx(p,0,0,th_+tt/2,tw*.7,td*.7,.008,c2,.4) if ts in('rect',) else P_(p,cyl,(0,0,th_+tt/2),(1,1,1),c2,.4,radius=tw*.3,depth=.008,vertices=32)
        elif tp=='ends' and ts=='rect':
            for sx in(-1,1): bx(p,sx*(tw/2-.04),0,th_,.08,td*1.02,tt*1.3,dk,r)
        elif tp=='bowl': P_(p,cyl,(0,0,th_+tt/2+.03),(1,1,1),c2,.4,radius=min(tw,td)*.18,depth=.06,vertices=24)
        if s['edge']=='rim': P_(p,tor,(0,0,th_+tt/2),(tw/2*.98,td/2*.98,1) if ts in('round','oval') else (1,1,1),c2,.4,major_radius=1 if ts in('round','oval') else .01,minor_radius=.012) if ts in('round','oval') else bx(p,0,0,th_+tt/2,tw*1.01,td*1.01,.012,c2,.4)
        elif s['edge']=='apron2': bx(p,0,0,th_-tt*.8,tw*.9,td*.9,.02,dk,r)
        if s['stretch'] and lc in('legs4',): bx(p,0,hy,zt*.3,hx*2,t*.7,t*.7,dk,r); bx(p,0,-hy,zt*.3,hx*2,t*.7,t*.7,dk,r)
        if lc=='pedestal':
            P_(p,cyl,(0,0,zt/2),(1,1,1),dk,r,radius=t*1.8,depth=zt); P_(p,cyl,(0,0,.03),(1,1,1),dk,r,radius=min(tw,td)*.3,depth=.06,vertices=24)
        elif lc=='trestle':
            for sx in(-1,1): bx(p,sx*hx*.8,0,zt/2,t*1.5,td*.7,zt,dk,r); bx(p,sx*hx*.8,0,.03,t*2.5,td*.85,.06,dk,r)
            bx(p,0,0,zt*.75,hx*1.6,t,t*2,dk,r)
        elif lc=='panel':
            for sx in(-1,1): bx(p,sx*hx,0,zt/2,t*.8,td*.8,zt,dk,r)
            bx(p,0,td*.38,zt*.5,hx*2,t*.6,zt*.9,dk,r)
        elif lc=='tripod':
            for a in(1.57,3.67,5.76): lgs(p,math.cos(a)*hx*.8,math.sin(a)*hx*.8,0,zt,t,dk,r,s['splay'],math.cos(a),math.sin(a),s['legshape'])
        else:
            for sx in(-1,1):
                for sy in(-1,1): lgs(p,sx*hx,sy*hy,0,zt,t,dk,r,s['splay'],sx,sy,s['legshape'])
            if ts=='rect':
                bx(p,0,hy,zt-s['apron']/2,hx*2-t,t,s['apron'],col,r); bx(p,0,-hy,zt-s['apron']/2,hx*2-t,t,s['apron'],col,r)
                for sx in(-1,1): bx(p,sx*hx,0,zt-s['apron']/2,t,hy*2-t,s['apron'],col,r)
            if s['shelf']: bx(p,0,0,zt*.3,hx*2,hy*2,t*.8,c2,r)
        if s['drawer'] and ts=='rect' and lc=='legs4':
            bx(p,tw*.2,-td/2+.01,zt-s['apron']/2,tw*.3,.02,s['apron']*.7,c2,r); P_(p,sph,(tw*.2,-td/2-.01,zt-s['apron']/2),(.02,.02,.02),'#d9a62b',.3)
    elif f=='lamp':
        ox=0; H=s['lh']; sd_=s['shade_r']; sh_=s['shade_h']; st=s['stem']; sk=s['shade_type']; mt=s['mount']
        if mt=='wall':
            bx(p,0,.12,H*.5,max(.3,sd_*1.8),.02,max(.4,H*.45),c2,.9); bx(p,0,.08,H*.5,.16,.05,.28,col,r)
            for sy_ in(-1,1): P_(p,sph,(0,.1,H*.5+sy_*.2),(.015,.015,.015),dk,.3)
            zt=H*.5; P_(p,cyl,(0,-.02,zt),(1,1,1),dk,r,radius=.02,depth=.3,rot=(1.5708,0,0)); oy=-.2
        elif mt=='pendant':
            zt=H*.9; P_(p,cyl,(0,0,zt+H*.3),(1,1,1),dk,r,radius=.01,depth=H*.6); P_(p,cyl,(0,0,zt+H*.6),(1,1,1),c2,.5,radius=.1,depth=.04,vertices=24); P_(p,cyl,(0,0,zt+H*.6+.03),(1,1,1),col,.5,radius=.18,depth=.02,vertices=24); oy=0
        elif mt=='table':
            P_(p,sph,(0,0,H*.18),(s['base_r'],s['base_r'],H*.2),col,r); zt=H*.55; oy=0
        else:
            bt=s['base_t']; br_=s['base_r']
            if bt=='square': bx(p,0,0,.02,br_*1.8,br_*1.8,.04,col,r)
            elif bt=='stepped': P_(p,cyl,(0,0,.02),(1,1,1),col,r,radius=br_,depth=.04,vertices=24); P_(p,cyl,(0,0,.06),(1,1,1),c2,r,radius=br_*.6,depth=.04,vertices=24)
            elif bt=='tripod':
                for a_ in(1.57,3.67,5.76): lg(p,math.cos(a_)*br_*.7,math.sin(a_)*br_*.7,0,.05,.02,col,r)
            else: P_(p,cyl,(0,0,.02),(1,1,1),col,r,radius=br_,depth=.04,vertices=24)
            zt=H*.82; oy=0
        if mt in('table','floor'):
            if st=='plain': P_(p,cyl,(0,0,zt/2+.02),(1,1,1),dk,r,radius=.02,depth=zt)
            elif st=='turned':
                P_(p,cyl,(0,0,zt/2+.02),(1,1,1),dk,r,radius=.014,depth=zt)
                for u in(.15,.45,.75): P_(p,sph,(0,0,zt*u+.04),(.04,.04,.05),dk,r)
            elif st=='tripod':
                for a_ in(1.57,3.67,5.76): lg(p,math.cos(a_)*.1,math.sin(a_)*.1,0,zt,.015,dk,r,.4,math.cos(a_),math.sin(a_))
            elif st=='arc':
                R=max(.25,H*.3); Hs=zt*.62
                P_(p,cyl,(0,0,.03),(1,1,1),col,r,radius=.16,depth=.06,vertices=24); P_(p,cyl,(0,0,Hs/2),(1,1,1),dk,r,radius=.02,depth=Hs)
                pts=[(R-R*math.cos(i/8*2.356),Hs+R*math.sin(i/8*2.356)) for i in range(9)]
                for (x0,z0),(x1,z1) in zip(pts[:-1],pts[1:]):
                    P_(p,cyl,((x0+x1)/2,0,(z0+z1)/2),(1,1,1),dk,r,radius=.02,depth=math.hypot(x1-x0,z1-z0)+.012,rot=(0,math.atan2(x1-x0,z1-z0),0))
                ox=pts[-1][0]; zt=pts[-1][1]-sh_*.95
                P_(p,cyl,(ox,0,pts[-1][1]-sh_*.5),(1,1,1),dk,r,radius=.01,depth=sh_*.5)
            else:
                for dx_ in(-.03,0,.03): P_(p,cyl,(dx_,dx_*.5,zt/2+.02),(1,1,1),dk,r,radius=.008,depth=zt*(1-abs(dx_)*3))
        P_(p,sph,(ox,oy,zt+sh_*.4),(.05,.05,.06),'#fff2b0',.1)
        zc=zt+sh_*.5
        if sk=='cone': P_(p,cone,(ox,oy,zc),(1,1,1),c2,.9,radius1=sd_,radius2=sd_*s['shade_top'],depth=sh_,vertices=24)
        elif sk=='drum': P_(p,cyl,(ox,oy,zc),(1,1,1),c2,.9,radius=sd_,depth=sh_,vertices=24)
        elif sk=='dome':
            hh=max(sh_,sd_*.9); P_(p,sph,(ox,oy,zt+hh*.3),(sd_,sd_,hh),c2,.9); P_(p,cyl,(ox,oy,zt+hh*.3-.01),(1,1,1),dk,.9,radius=sd_*.98,depth=.02,vertices=24)
        elif sk=='square': bx(p,ox,oy,zc,sd_*1.8,sd_*1.8,sh_,c2,.9)
        elif sk=='globe': P_(p,sph,(ox,oy,zt+sd_*.9),(sd_*.95,sd_*.95,sd_*.95),'#f4efe0',.1)
        elif sk=='lantern':
            for sx in(-1,1):
                for sy in(-1,1): P_(p,cyl,(ox+sx*sd_*.8,oy+sy*sd_*.8,zc),(1,1,1),dk,.4,radius=.012,depth=sh_*1.3)
            bx(p,ox,oy,zc,sd_*1.5,sd_*1.5,sh_*1.2,'#f4e8b8',.1); P_(p,cone,(ox,oy,zc+sh_*.8),(1,1,1),c2,.5,radius1=sd_*1.3,radius2=.01,depth=sh_*.4,vertices=4); bx(p,ox,oy,zc-sh_*.65,sd_*1.9,sd_*1.9,.025,dk,.4)
        else:
            for i,u in enumerate((0,.35,.7)): P_(p,cone,(ox,oy,zt+sh_*(.2+u*.8)),(1,1,1),c2 if i%2==0 else sh(c2,.8),.9,radius1=sd_*(1-.2*i),radius2=sd_*(.8-.2*i),depth=sh_*.4,vertices=24)
        if s['fin']: P_(p,sph,(ox,oy,zc+sh_*.55),(.03,.03,.05),dk,.3)
        if s['pull']: P_(p,cyl,(sd_*.5+ox,oy,zc-sh_*.6),(1,1,1),'#d9a62b',.3,radius=.004,depth=.2)
    elif f=='vase':
        H=s['vh']; br=s['body_r']; nr=s['neck_r']; nh=s['neck_h']; vt=s['vtype']
        fo=s['foot_t']
        if fo=='disc': P_(p,cyl,(0,0,.02),(1,1,1),dk,r,radius=br*s['foot'],depth=.04,vertices=24)
        elif fo=='ring': P_(p,tor,(0,0,.02),(1,1,1),dk,r,major_radius=br*s['foot'],minor_radius=.02)
        elif fo=='stem':
            P_(p,cyl,(0,0,.06),(1,1,1),dk,r,radius=br*.18,depth=.12); P_(p,cyl,(0,0,.01),(1,1,1),dk,r,radius=br*.6,depth=.02,vertices=24)
        elif fo=='square': bx(p,0,0,.025,br*s['foot']*1.8,br*s['foot']*1.8,.05,dk,r)
        if vt=='amphora':
            P_(p,sph,(0,0,.04+H*(1-nh)*.5),(br,br,H*(1-nh)*.5*s['belly']),col,r); P_(p,cyl,(0,0,H*(1-nh)+H*nh*.4),(1,1,1),col,r,radius=nr,depth=H*nh,vertices=24); zl=H*(1-nh)+H*nh*.9; rl=nr
        elif vt=='bottle':
            P_(p,cyl,(0,0,H*.3),(1,1,1),col,r,radius=br*.8,depth=H*.6,vertices=24); P_(p,cone,(0,0,H*.65),(1,1,1),col,r,radius1=br*.8,radius2=nr*.7,depth=H*.12,vertices=24); P_(p,cyl,(0,0,H*.85),(1,1,1),col,r,radius=nr*.7,depth=H*.3,vertices=24); zl=H; rl=nr*.8
        elif vt=='bowl':
            P_(p,sph,(0,0,H*.35),(br*1.6,br*1.6,H*.35),col,r); P_(p,cyl,(0,0,H*.62),(1,1,1),c2,.2,radius=br*1.35,depth=.02,vertices=24); zl=H*.6; rl=br*1.5
        elif vt=='cylinder':
            P_(p,cyl,(0,0,H*.5),(1,1,1),col,r,radius=br*.75,depth=H,vertices=24); zl=H; rl=br*.75
        elif vt=='urn':
            P_(p,cyl,(0,0,H*.12),(1,1,1),dk,r,radius=br*.35,depth=H*.2,vertices=24); P_(p,sph,(0,0,H*.5),(br*1.1,br*1.1,H*.28),col,r); P_(p,cone,(0,0,H*.82),(1,1,1),col,r,radius1=br*.8,radius2=nr*1.3,depth=H*.16,vertices=24); zl=H*.9; rl=nr*1.4
        else:
            P_(p,sph,(0,0,H*.35),(br*1.1,br*1.1,H*.33),col,r); P_(p,cyl,(0,0,H*.7),(1,1,1),col,r,radius=nr*1.4,depth=H*.3,vertices=24); P_(p,tor,(br*1.05,0,H*.5),(1,1,1),c2,.4,major_radius=H*.15,minor_radius=.025,rot=(1.5708,0,0)); zl=H*.85; rl=nr*1.5
        if vt=='bowl': s=dict(s,lip='none',band=False,stripes=False)
        if s['lip']=='torus': P_(p,tor,(0,0,zl),(1,1,1),c2,.4,major_radius=rl*1.05,minor_radius=rl*.18)
        elif s['lip']=='flare': P_(p,cone,(0,0,zl),(1,1,1),c2,.4,radius1=rl*1.6,radius2=rl*.9,depth=H*.06,vertices=24)
        if s['handles'] and vt in('amphora','urn'):
            for sx in(-1,1): P_(p,tor,(sx*br*.9,0,H*(1-nh)),(1,1,1),c2,.4,major_radius=H*.12,minor_radius=.02,rot=(1.5708,0,0))
        if s['vlid'] and vt in('amphora','jug','urn','cylinder'): P_(p,cone,(0,0,zl+H*.06),(1,1,1),c2,.4,radius1=rl*1.1,radius2=.01,depth=H*.12,vertices=24)
        if s['stripes']:
            for z in(.2,.4): P_(p,tor,(0,0,H*z),(1,1,1),c2,.4,major_radius=br*(1.0 if vt!='bottle' else .8)*(1.0-.0*z),minor_radius=.012)
        if s['band']: P_(p,tor,(0,0,H*.3),(1,1,1),c2,.4,major_radius=br*(1.0 if vt!='bottle' else .8),minor_radius=.02)
    elif f=='cabinet':
        w,d,h,t=s['cw'],s['cd'],s['ch'],s['legt']*.8+.02; n=int(s['nshelf']); ft=s['feet']; pl=s['plinth'] if ft!='none' else 0
        if ft=='legs':
            for sx in(-1,1):
                for sy in(-1,1): lg(p,sx*(w/2-t),sy*(d/2-t),0,pl+.08,t*.8,dk,r)
            pl=pl+.08
        for sx in(-1,1): bx(p,sx*(w/2-t/2),0,(h+pl)/2,t,d,h-pl,col,r)
        bx(p,0,0,h-t/2,w-t*2,d,t,sh(col,1.05),r); bx(p,0,0,pl+t/2,w-t*2,d,t,col,r); bx(p,0,d/2-.02,(h+pl)/2,w-t*2,.02,h-pl-t*2,dk,r)
        lay=s['layout']; nd=int(s['ndoor']); zi=pl+t; zh=h-pl-t*2
        if lay=='shelves':
            for i in range(n): bx(p,0,0,pl+(h-pl)*(i+1)/(n+1),w-t*2,d-.04,t*.7,col,r)
        elif lay=='drawers':
            nn=n+1
            for i in range(nn):
                bx(p,0,-d/2-.005,zi+zh*(i+.5)/nn,w-t*2.5,.025,zh/nn-.02,c2,r); P_(p,sph,(0,-d/2-.025,zi+zh*(i+.5)/nn),(.025,.025,.025),'#d9a62b',.3)
        elif lay=='cubby':
            for i in range(2): bx(p,0,0,pl+(h-pl)*(i+1)/3,w-t*2,d-.04,t*.7,col,r)
            bx(p,0,0,(h+pl)/2,t*.7,d-.04,h-pl-t*2,col,r)
        else:
            for i in range(n): bx(p,0,0,pl+(h-pl)*(i+1)/(n+1),w-t*2,d-.04,t*.7,col,r)
            for i in range(nd): bx(p,-w/2+t+(w-t*2)*(i+.5)/nd,-d/2-.01,zi+zh/2,(w-t*2)/nd-.01,.02,zh,'#9ac8dc',.1)
        if lay in('shelves','cubby') and s['books']:
            for i in range(n+1):
                zb=pl+(h-pl)*(i)/(n+1)+t
                for j in range(4): bx(p,-w*.3+j*w*.2,0,zb+.1,w*.1,d*.6,.2+.04*((i+j)%3),['#d63a3a','#2f6fd6','#2e9a5a','#f0c93a'][(i+j)%4],.8)
        if lay in('shelves','glass','solid') and nd>0 and lay!='shelves':
            pass
        if s['doors'] and lay in('shelves','solid') and nd>0 and not s['books']:
            for i in range(nd): bx(p,-w/2+t+(w-t*2)*(i+.5)/nd,-d/2-.01,zi+zh/2,(w-t*2)/nd-.01,.02,zh,c2,r); P_(p,sph,(-w/2+t+(w-t*2)*(i+.5)/nd+(w/nd)*.35,-d/2-.03,zi+zh/2),(.02,.02,.02),'#d9a62b',.3)
    elif f=='door':
        w,h,t=s['dw'],s['dh'],.05; fr=s['frame']; fs=s['fstyle']
        bx(p,0,.01,h/2,w+fr*2,t*1.2,h+fr,sh(col,.85),r)
        bx(p,0,-.01,h/2,w,t,h,col,r)
        np_=int(s['npanel']); cols=2 if fs!='double' else 1
        if fs=='glazed': bx(p,0,-t*.7,h*.78,w*.7,.02,h*.28,'#9ac8dc',.1); bx(p,0,-t*.75,h*.78,.025,.025,h*.28,dk,r); bx(p,0,-t*.75,h*.78,w*.7,.025,.025,dk,r)
        zs=(h*.2,h*.62) if fs=='glazed' else (h*.12,h*.88)
        for i in range(np_):
            zc=zs[0]+(zs[1]-zs[0])*(i+.5)/np_; hh=(zs[1]-zs[0])/np_-.05
            for j in range(cols):
                xx=(j-.5)*w*.46 if cols==2 else 0
                bx(p,xx,-t*.7,zc,w*.38 if cols==2 else w*.7,.02,hh,c2,r)
        if fs=='double':
            for sx in(-1,1): bx(p,sx*w*.003,-t*.8,h/2,.02,.02,h,dk,r)
        hx=w*.38; hs_=s['hstyle']
        if hs_=='knob': P_(p,sph,(hx,-t*1.3,h*.48),(.035,.035,.035),'#d9a62b',.25)
        elif hs_=='lever': bx(p,hx-.05,-t*1.5,h*.48,.12,.02,.025,'#d9a62b',.25); P_(p,sph,(hx,-t*1.3,h*.48),(.025,.025,.025),'#d9a62b',.25)
        else: P_(p,tor,(hx,-t*1.4,h*.48),(1,1,1),'#d9a62b',.25,major_radius=.04,minor_radius=.01,rot=(1.5708,0,0))
        for z in [h*(.12+.76*i/(int(s['nhinge'])-1)) for i in range(int(s['nhinge']))]: P_(p,cyl,(-w*.5,-t*.2,z),(1,1,1),'#8a8d95',.3,radius=.02,depth=.1)
        if s['kick']: bx(p,0,-t*.7,.12,w*.9,.02,.2,'#d9a62b',.25)
        if s['peep']: P_(p,sph,(0,-t*.8,h*.72),(.02,.02,.01),'#d9a62b',.2)
        if s['trans']: bx(p,0,0,h+fr*.5+.12,w+fr*2,t,.24,sh(col,.85),r); bx(p,0,-t*.5,h+fr*.5+.12,w*.9,.02,.18,'#9ac8dc',.1)
        if fs=='arch': P_(p,cyl,(0,0,h),(1,1,1),col,r,radius=w/2,depth=t,rot=(1.5708,0,0))
    elif f=='barrel':
        H=s['bh_']; R=s['br']; bv=s['bvar']
        if bv=='barrel':
            bg=s['bulge']; P_(p,sph,(0,0,H/2),(R*bg,R*bg,H/2*1.05),col,r); P_(p,cyl,(0,0,H/2),(1,1,1),col,r,radius=R*.95,depth=H*.9,vertices=24)
            for z in [(.12+.76*i/(int(s['nhoop'])-1)) for i in range(int(s['nhoop']))]: P_(p,tor,(0,0,H*z),(1,1,1),dk,.3,major_radius=R*(1.0-.12*abs(z-.5)),minor_radius=.018+.01*s['hoop'])
        elif bv=='bucket':
            P_(p,cone,(0,0,H/2),(1,1,1),col,.4,radius1=R*.75,radius2=R,depth=H,vertices=24); P_(p,tor,(0,0,H),(1,1,1),dk,.3,major_radius=R,minor_radius=.02)
            P_(p,tor,(0,0,H),(1,1,1),dk,.3,major_radius=R,minor_radius=.015,rot=(1.5708,0,0))
        elif bv=='crate':
            bx(p,0,0,H/2,R*2,R*2,H,col,r)
            for sx in(-1,1):
                for sy in(-1,1): bx(p,sx*R,sy*R,H/2,.05,.05,H*1.02,dk,r)
            for z in(.5,): bx(p,0,-R-.005,H*z,R*2,.012,H*.08,dk,r)
        elif bv=='keg':
            P_(p,sph,(0,0,H/2),(R,R*.9,H/2),col,r); P_(p,cyl,(0,-R*.9,H*.4),(1,1,1),'#d9a62b',.3,radius=.03,depth=.15,rot=(1.5708,0,0))
            P_(p,tor,(0,0,H/2),(1,1,1),dk,.3,major_radius=R*.98,minor_radius=.02)
        else:
            P_(p,cyl,(0,0,H/2),(1,1,1),col,.4,radius=R,depth=H,vertices=24)
            for z in(.15,.5,.85): P_(p,tor,(0,0,H*z),(1,1,1),c2,.3,major_radius=R,minor_radius=.02)
        if s['spigot']: P_(p,cyl,(0,-R*1.0,H*.25),(1,1,1),'#d9a62b',.3,radius=.03,depth=.14,rot=(1.5708,0,0))
        if s['hbar']: P_(p,tor,(0,0,H+.02),(1,1,1),dk,.4,major_radius=R*.8,minor_radius=.015,rot=(1.5708,0,0))
        if s['bfoot']=='ring': P_(p,tor,(0,0,.02),(1,1,1),dk,.3,major_radius=R*.95,minor_radius=.025)
        elif s['bfoot']=='feet':
            for a in range(4): P_(p,sph,(math.cos(a*1.57)*R*.8,math.sin(a*1.57)*R*.8,.02),(.04,.04,.04),dk,r)
        lid=s['lid']
        if lid=='flat': P_(p,cyl,(0,0,H),(1,1,1),c2,r,radius=R*.9,depth=.03,vertices=24)
        elif lid=='domed': P_(p,sph,(0,0,H),(R*.92,R*.92,R*.4),c2,r)
    elif f=='chest':
        w,d,h=s['cw'],s['cd'],s['ch']; cv=s['cvar']; ft=s['cfeet']
        z0=.06 if ft!='none' else 0
        gold='#d9a62b'
        if cv=='plank':
            for i in range(4): bx(p,0,-d/2,z0+h*(.1+.2*i),w,.02,h*.19,col if i%2==0 else sh(col,.9),r)
            bx(p,0,0,z0+h*.4,w-.02,d-.02,h*.8,sh(col,.8),r); bx(p,0,0,z0+h*.86,w*1.02,d*1.02,h*.14,c2,r)
        elif cv=='trunk':
            bx(p,0,0,z0+h*.4,w,d,h*.8,col,r); P_(p,cyl,(0,0,z0+h*.8),(1,1,1),c2,r,radius=d/2,depth=w,rot=(0,1.5708,0),vertices=24)
            for sx in(-.4,0,.4): P_(p,cyl,(sx*w,0,z0+h*.8),(1,1,1),dk,.4,radius=d/2+.01,depth=.04,rot=(0,1.5708,0),vertices=24)
        elif cv=='footlocker':
            bx(p,0,0,z0+h*.45,w,d,h*.9,col,r); bx(p,0,0,z0+h*.92,w*1.02,d*1.02,.03,dk,.4)
            for sx in(-1,1):
                for sy in(-1,1):
                    for zz in(.02,.88): bx(p,sx*(w/2),sy*(d/2),z0+h*zz,.07,.07,.07,gold,.3)
            for sx in(-1,1): P_(p,tor,(sx*(w/2+.01),0,z0+h*.55),(1,1,1),dk,.3,major_radius=.05,minor_radius=.012,rot=(0,1.5708,0))
        elif cv=='crate':
            bx(p,0,0,z0+h*.5,w,d,h,col,r)
            for sx in(-1,1):
                for sy in(-1,1): bx(p,sx*w/2,sy*d/2,z0+h*.5,.05,.05,h*1.02,dk,r)
            for z in(.15,.5,.85): bx(p,0,-d/2-.005,z0+h*z,w,.012,.05,dk,r)
        elif cv=='hope':
            bx(p,0,0,z0+h*.4,w,d,h*.8,col,r); bx(p,0,0,z0+h*.86,w*1.04,d*1.04,h*.12,c2,r)
            for sx in(-.28,0,.28): bx(p,sx*w,-d/2-.008,z0+h*.42,w*.24,.015,h*.55,sh(col,1.2),r)
        else:
            bx(p,0,0,z0+h*.3,w,d,h*.6,col,r); bx(p,0,0,z0+h*.64,w*.96,d*.9,.03,c2,r)
            P_(p,tor,(0,0,z0+h*.8),(1,1,1),dk,.3,major_radius=w*.28,minor_radius=.02,rot=(1.5708,0,0))
            bx(p,0,0,z0+h*.66,w*.9,d*.15,.04,dk,.4)
        if s['shandle'] and cv!='footlocker':
            for sx in(-1,1): P_(p,tor,(sx*(w/2+.01),0,z0+h*.55),(1,1,1),dk,.3,major_radius=.05,minor_radius=.012,rot=(0,1.5708,0))
        if s['band2'] and cv in('plank','trunk','hope'): bx(p,0,-d/2-.01,z0+h*.1,w*1.01,.012,.04,c2,.4)
        for i in range(int(s['nstrap'])):
            if cv in('plank','hope','footlocker'): bx(p,-w*.35+w*.7*i/max(1,int(s['nstrap'])-1),-d/2-.012,z0+h*.5,.045,.012,h*.85,dk,.4)
        lk=s['lock']
        if lk=='clasp': bx(p,0,-d/2-.012,z0+h*.78,.06,.02,.08,gold,.25)
        elif lk=='plate': bx(p,0,-d/2-.012,z0+h*.68,.14,.02,.12,gold,.25)
        if ft=='block':
            for sx in(-1,1):
                for sy in(-1,1): bx(p,sx*(w/2-.04),sy*(d/2-.04),.03,.07,.07,.06,dk,r)
        elif ft=='ball':
            for sx in(-1,1):
                for sy in(-1,1): P_(p,sph,(sx*(w/2-.05),sy*(d/2-.05),.035),(.04,.04,.04),dk,r)

GEN={'furn':g_furn,'vehicle2':g_vehicle2,'vx':g_vx,'ox':g_ox,'object2':g_obj2,'quad':g_quad,'bird':g_bird,'building':g_building,'vehicle':g_vehicle,'bike':g_bike,'boat':g_boat,'plane':g_plane,'cart':g_cart,'nature':g_nature,'interior':g_interior}
def _mkbuilder(spec):
    def fn(p,c):
        s=dict(spec); s['col']=c or spec['col']
        s['gen']=spec['gen'] if spec['cat'] in('nature','interior') else spec['gen']
        # nature/interior use their own gen name as sub-kind; map to builder
        g=GEN['nature'] if spec['cat']=='nature' else GEN['interior'] if spec['cat']=='interior' else GEN[spec['gen']]
        g(p,c,s)
    return fn
# Parametric kits are DATA, passed by the caller as a JSON file: kits=FILE  ({"camel": {...recipe...}, ...}).
# This file imports nothing from the calling program. Without kits=, only the built-in b_* props exist.
_kp=args.get('kits')
if _kp and __import__('os').path.exists(_kp):
    for _k,_v in json.load(open(_kp,encoding='utf-8')).items(): BUILD[_k]=_mkbuilder(_v)
