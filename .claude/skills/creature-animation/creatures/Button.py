"""Button the clownfish, from docs/concept_art/fish/01-Coral-Reef-0m/01-03.png.

Outlines are traced from the sheet in pixels, then filled with square blocks.
Run after stud_blocks.py, with OUT set to the folder to save in. Leaves the model in `m`.
"""
m=StudModel("Button",[("Orange","FE7702",True),("OrangeDeep","EE6A00",True),("Cream","FEECCE",True),("Blue","1376F9",True),("BlueDeep","0F68E0",True),("LightBlue","76CCFC",True),("LightBlueDeep","62BCF2",True),("White","FFFFFF",False),("Ink","14183A",False)],OUT)
c=.25; K=1.6
Y=lambda j:(320-100*(j+.5)*c/K); Z=lambda k:(560-100*(k+.5)*c/K)      # cell -> sheet pixels
P=[(183,540,596),(186,530,604),(195,514,615),(220,494,630),(250,478,641),(275,470,648),(305,466,651),(335,467,651),(360,473,648),(385,482,640),(410,494,628),(440,512,613),(466,526,602)]
def prof(px):
    if not P[0][0]<=px<=P[-1][0]: return None
    for a,b in zip(P,P[1:]):
        if a[0]<=px<=b[0]:
            t=(px-a[0])/(b[0]-a[0]); return a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t
m.part("Head",(0,.35,0)); m.part("Torso",(0,0,0)); m.part("Tail",(0,-2.2,0)); m.part("DorsalFin",(0,-.5,1.35)); m.part("BellyFin",(0,-.35,-1.35)); m.part("LeftFin",(-1.25,.15,-.45)); m.part("RightFin",(1.25,.15,-.45))
head,torso={},{}
for j in range(-16,14):
    px=Y(j); q=prof(px)
    if not q: continue
    h=(q[1]-q[0])/2; mid=(q[0]+q[1])/2
    for i in range(-10,10):
        for k in range(-10,10):
            x=abs((i+.5)*c/K*100)/(.93*h); z=abs(mid-Z(k))/h
            if x**3.6+z**3.6>1: continue
            s=32*min(1,x)**2; f=275+s; b=340+s*.65
            if px<f: head[i,j,k]="Orange"
            elif px<b: torso[i,j,k]="Cream"
            else: torso[i,j,k]="OrangeDeep" if (j%3==0 and (k+(j//3)%2*2)%4==0) else "Orange"
m.grid("Head",head,(c,c,c)); m.grid("Torso",torso,(c,c,c))
def sprite(name,poly,tip,base,tipc,origin,step,js,ks):
    on={(j,k) for j in js for k in ks if in_polygon((Y(j),Z(k)),poly)}; cells={}
    for (j,k) in on:
        inner=all((j+a,k+b) in on for a,b in ((1,0),(-1,0),(0,1),(0,-1)))
        col=tipc if tip(Y(j),Z(k)) else base
        ang=math.degrees(math.atan2(Z(k)-origin[1],Y(j)-origin[0]))
        if int(ang//step)%2: col+="Deep"
        for i in range(-2,2) if inner else range(-1,1): cells[i,j,k]=col
    m.grid(name,cells,(c,c,c))
J=range(-24,12); KK=range(-14,16)
sprite("Tail",[(452,527),(480,503),(508,482),(530,488),(545,518),(548,560),(545,602),(530,632),(508,638),(480,617),(452,593)],lambda x,y:x>527-28*((y-560)/75)**2,"LightBlue","Blue",(425,560),12,J,KK)
sprite("DorsalFin",[(303,480),(318,440),(345,418),(375,415),(405,430),(423,457),(424,475),(413,505),(340,500)],lambda x,y:not in_polygon((x,y),[(290,520),(322,449),(345,437),(375,435),(396,449),(408,475),(406,520)]),"Orange","Blue",(345,545),15,J,KK)
sprite("BellyFin",[(297,630),(302,668),(320,692),(345,696),(370,687),(382,665),(374,630)],lambda x,y:y>674-.0045*(x-335)**2,"Orange","Blue",(338,600),20,J,KK)
# side fins: drawn flat, then turned out and back
fp=[(0,-.12),(.0,.12),(.5,.5),(1.15,.72),(1.65,.66),(1.95,.3),(1.95,-.2),(1.65,-.62),(1.2,-.7),(.5,-.42)]
cells={}; on={(i,j) for i in range(0,10) for j in range(-5,5) if in_polygon(((i+.5)*c,(j+.5)*c),fp)}
for (i,j) in on:
    x,y=(i+.5)*c,(j+.5)*c; inner=all((i+a,j+b) in on for a,b in ((1,0),(-1,0),(0,1),(0,-1)))
    col="Blue" if x>1.5-.35*(y/.7)**2 else "LightBlue"
    if int(math.degrees(math.atan2(y,x+.35))//14)%2: col+="Deep"
    for k in range(-2,1) if inner else range(-1,1): cells[i,j,k]=col
def fr(s):
    X=Vector((.74,-.67,.0)).normalized(); W=Vector((-.30,-.34,1)); W=(W-X*W.dot(X)).normalized(); T=X.cross(W)
    f=Matrix((X,W,T)).transposed().to_4x4(); f.translation=Vector((1.0,.22,-.5)); return Matrix.Diagonal((s,1,1,1))@f
m.grid("RightFin",cells,(c,c,c*.8),fr(1)); m.grid("LeftFin",cells,(c,c,c*.8),fr(-1))
# eyes: a flat square-block disc turned to face forward and out
E=[". . W W W . .",". W I I I W .","W I I I I I W","W I G G I I W","W I G G I I W","W I I I I I W","W I I I I I W",". W I I I W .",". . W W W . ."]
e=.135; cells={}
for r,row in enumerate(E):
    for i,ch in enumerate(row.split()):
        if ch!=".":
            for k in range(-3,1): cells[i-3,4-r,k]={"W":"White","I":"Ink","G":"White"}[ch]
n=Vector((.80,.60,0)).normalized(); X=Vector((-n.y,n.x,0)); ec=Vector((1.02,1.42,.2))
corners=lambda i,j,k:[Vector((i+(q&1),j+(q>>1&1),k+(q>>2)))*c-ec for q in range(8)]
# sit the plate just clear of the head, then trim the blocks that would poke over its rim (both sides)
reach=max(d.dot(n) for b in head for d in corners(*b) if abs(d.dot(X))<.45 and abs(d.z)<.6)
for b in [b for b in head if any(abs(d.dot(X))<.6 and abs(d.z)<.8 and d.dot(n)>reach-.12 for d in corners(*b))]:
    del head[b]; del head[-1-b[0],b[1],b[2]]
f=Matrix((X,Vector((0,0,1)),n)).transposed().to_4x4(); f.translation=ec+n*(reach-.11)-X*e*.5-Vector((0,0,1))*e*.5
for s in (1,-1): m.grid("Head",cells,(e,e,.14),Matrix.Diagonal((s,1,1,1))@f)
front=(max(j for _,j,_ in head)+1)*c; a=.11
m.grid("Head",{(i,0,2-r):"Ink" for r,row in enumerate(["X......X","XX....XX",".XXXXXX."]) for i,ch in enumerate(row,-4) if ch=="X"},(a,.09,a),Matrix.Translation((0,front-.02,-.46)))
KIND="Fish"
