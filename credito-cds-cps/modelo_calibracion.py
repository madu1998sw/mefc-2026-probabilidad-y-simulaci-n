import datetime as dt, math
from bisect import bisect_right

FV = dt.date(2024,12,31)
curve = [
(dt.date(2024,12,31),1.0),(dt.date(2025,1,6),0.999516),(dt.date(2025,1,10),0.999192),
(dt.date(2025,1,17),0.998626),(dt.date(2025,2,3),0.997255),(dt.date(2025,3,3),0.995199),
(dt.date(2025,4,3),0.993140),(dt.date(2025,5,5),0.991182),(dt.date(2025,6,3),0.989529),
(dt.date(2025,7,3),0.987915),(dt.date(2025,8,4),0.986231),(dt.date(2025,9,3),0.984684),
(dt.date(2025,10,3),0.983171),(dt.date(2025,11,3),0.981661),(dt.date(2025,12,3),0.980203),
(dt.date(2026,1,5),0.978596),(dt.date(2026,7,3),0.969929),(dt.date(2027,1,4),0.960734),
(dt.date(2028,1,3),0.941642),(dt.date(2029,1,3),0.921557),(dt.date(2030,1,3),0.901559),
(dt.date(2031,1,3),0.881110),(dt.date(2032,1,5),0.860384),(dt.date(2033,1,3),0.840072),
(dt.date(2034,1,3),0.820523),(dt.date(2035,1,3),0.798701),(dt.date(2036,1,3),0.778146),
(dt.date(2037,1,5),0.757801),(dt.date(2040,1,3),0.700782),(dt.date(2045,1,3),0.626543),
(dt.date(2050,1,3),0.571590),(dt.date(2055,1,4),0.527079),(dt.date(2065,1,5),0.456181),
(dt.date(2075,1,3),0.401673)]
cd=[c[0] for c in curve]; cv=[c[1] for c in curve]

def DF(d):
    """log-linear interpolation, same as InterPol modo 0"""
    if d<=cd[0]: return cv[0]
    i=bisect_right(cd,d)-1
    if i>=len(cd)-1: i=len(cd)-2
    a,b=i,i+1
    w=(d-cd[a]).days/(cd[b]-cd[a]).days
    return math.exp(math.log(cv[a])+(math.log(cv[b])-math.log(cv[a]))*w)

def DFmid(d1,d2):
    """DF at midpoint; midpoint may be half a day -> use fractional days"""
    n=(d2-d1).days
    # midpoint as fractional date
    mid_days=(d1-cd[0]).days + n/2.0
    # interpolate with fractional day support
    x=mid_days
    xs=[(c-cd[0]).days for c in cd]
    i=bisect_right(xs,x)-1
    if i>=len(xs)-1: i=len(xs)-2
    a,b=i,i+1
    w=(x-xs[a])/(xs[b]-xs[a])
    return math.exp(math.log(cv[a])+(math.log(cv[b])-math.log(cv[a]))*w), mid_days

tenors=[1,3,5,7,10,15,20,30]
spreads=[0.002736,0.0048215,0.0072125,0.0095535,0.011474,0.0127105,0.013264,0.013708]
mats=[dt.date(2024+t,12,20) for t in tenors]
R=0.40

# quarterly CDS grid 20/03,20/06,20/09,20/12 from FV to 20/12/2054
grid=[FV]
for y in range(2025,2055):
    for m in (3,6,9,12):
        grid.append(dt.date(y,m,20))
assert grid[-1]==dt.date(2054,12,20), grid[-1]
print("nodos grid:",len(grid), grid[1], grid[-1])

def H(d,lam):
    h=0.0; prev=FV
    for k,T in enumerate(mats):
        end=min(d,T)
        if end>prev: h+=lam[k]*(end-prev).days/365.0
        prev=T
        if d<=T: break
    if d>mats[-1]:
        h+=lam[-1]*(d-mats[-1]).days/365.0
    return h
def S(d,lam): return math.exp(-H(d,lam))

def legs(lam,mat):
    """return (annuity_total, protection) for a CDS maturing at mat"""
    ann=0.0; prot=0.0
    for i in range(1,len(grid)):
        d0,d1=grid[i-1],grid[i]
        if d0>=mat: break
        delta=(d1-d0).days/360.0
        s0,s1=S(d0,lam),S(d1,lam)
        dpd=s0-s1
        dfm,_=DFmid(d0,d1)
        ann += delta*DF(d1)*s1 + delta/2.0*dfm*dpd
        prot += (1-R)*dfm*dpd
    return ann,prot

# bootstrap
lam=[0.01]*8
for k in range(8):
    lo,hi=1e-8,2.0
    for _ in range(200):
        mid=(lo+hi)/2
        lam[k]=mid
        a,p=legs(lam,mats[k])
        v=spreads[k]*a-p     # value of protection buyer position = -(prem-prot); sign irrelevant for root
        if v>0: lo=mid
        else: hi=mid
    lam[k]=(lo+hi)/2

print("\nLambdas calibradas (ACT/365F):")
for k in range(8):
    a,p=legs(lam,mats[k])
    print(f"  {tenors[k]:>2}Y  mat={mats[k]}  lambda={lam[k]:.10f}  ann={a:.8f}  prot={p:.8f}  spread_modelo={p/a:.8f}  err_pb={(p/a-spreads[k])*1e4:.6f}  S(T)={S(mats[k],lam):.6%}")

print("\n=== BONO BBVA XS2101349723  0,50% 14/01/2027 ===")
flows=[(dt.date(2025,1,14),0.5,0.0),(dt.date(2026,1,14),0.5,0.0),(dt.date(2027,1,14),0.5,100.0)]
A=0.0
for d,c,p in flows:
    cf=c+p; df=DF(d); s=S(d,lam)
    A+=cf*df*s
    print(f"  {d}  CF={cf:10.6f}  DF={df:.6f}  PS={s:.6%}  VA sin credito={cf*df:12.6f}  VA con PS={cf*df*s:12.6f}")
print(f"  A = VA flujos si se pagan          = {A:.6f}")

# recovery leg on quarterly CPS mesh, last interval closed at bond maturity
bmat=dt.date(2027,1,14)
mesh=[FV]
for g in grid[1:]:
    if g<bmat: mesh.append(g)
mesh.append(bmat)
B=0.0
print("  Recuperacion (100% nominal):")
for i in range(1,len(mesh)):
    d0,d1=mesh[i-1],mesh[i]
    s0,s1=S(d0,lam),S(d1,lam)
    dpd=s0-s1; dfm,md=DFmid(d0,d1)
    B+=100*dfm*dpd
    print(f"    {d0} -> {d1}  PS0={s0:.6%} PS1={s1:.6%} dPD={dpd:.6%} DFmid={dfm:.6f}  VA100={100*dfm*dpd:.6f}")
print(f"  B = VA recovery al 100%            = {B:.6f}")
print(f"  suma dPD = {1-S(bmat,lam):.8f}  vs 1-S(T) = {1-S(bmat,lam):.8f}")
P40=A+0.40*B
Pnc=sum((c+p)*DF(d) for d,c,p in flows)
print(f"\n  MtM (R=40%)                        = {P40:.6f}")
print(f"  Precio sin riesgo de credito       = {Pnc:.6f}")
print(f"  Coste del credito                  = {Pnc-P40:.6f}")
# accrued ACT/ACT from 14/01/2024 to 31/12/2024
acc=0.5*(FV-dt.date(2024,1,14)).days/(dt.date(2025,1,14)-dt.date(2024,1,14)).days
print(f"  Cupon corrido ACT/ACT              = {acc:.6f}  ({(FV-dt.date(2024,1,14)).days}/{(dt.date(2025,1,14)-dt.date(2024,1,14)).days})")
print(f"  MtM limpio                         = {P40-acc:.6f}   (mercado limpio 95.886 -> dif {P40-acc-95.886:+.6f})")
mktdirty=95.886+acc
print(f"  Mercado sucio                      = {mktdirty:.6f}")
print(f"  Recovery implicito R*              = {(mktdirty-A)/B:.6%}")
print(f"  dR por +0.10 de precio             = {0.10/B*100:.4f} pp")
for tgt in (96.056,):
    print(f"  [ref compañero] objetivo {tgt}: R*={(tgt-A)/B:.6%}")
