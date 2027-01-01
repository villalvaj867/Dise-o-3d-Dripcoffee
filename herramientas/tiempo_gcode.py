"""Dónde se va el tiempo de un G-code, por tipo de trazo, incluidos los viajes (planificador trapezoidal con jerk 9, como el laminador).  python3 herramientas/tiempo_gcode.py pieza.gcode"""
import re,sys,math,collections
def moves(fn):
    x=y=z=0.;F=60.;acc=5000.;f='?';out=[];cool=0
    for l in open(fn):
        if l[0]==';':
            if l.startswith(';TYPE:'): f=l[6:].strip()
            continue
        if l.startswith('SET_VELOCITY_LIMIT'):
            m=re.search(r'ACCEL=(\d+)',l); acc=float(m[1]) if m else acc; continue
        if l[:3] not in('G1 ','G0 '): continue
        nx,ny,nz,e=x,y,z,0.
        for t in l.split(';')[0].split()[1:]:
            c=t[0]; v=float(t[1:])
            if c=='X': nx=v
            elif c=='Y': ny=v
            elif c=='Z': nz=v
            elif c=='E': e=v
            elif c=='F': F=v/60
        d=math.hypot(nx-x,ny-y); dz=abs(nz-z)
        if d>1e-6: out.append((d,(nx-x)/d,(ny-y)/d,F,acc,f if e>0 else 'viaje',z))
        elif e or dz: out.append((max(abs(e),dz),0.,0.,min(F,30 if e else F),acc,'retr/z',z))
        x,y,z=nx,ny,nz
    return out
def plan(M,J=9.):
    n=len(M); vj=[0.]*(n+1)
    for i in range(1,n):
        a,b=M[i-1],M[i]; v=min(a[3],b[3]); dj=max(abs(b[1]-a[1]),abs(b[2]-a[2]))
        vj[i]=0. if 'retr/z' in(a[5],b[5]) else (v if dj*v<=J else J/dj)
    for i in range(n-1,-1,-1): d,_,_,F,a,_,_=M[i]; vj[i]=min(vj[i],math.sqrt(vj[i+1]**2+2*a*d))
    T=collections.Counter(); L=collections.Counter()
    for i in range(n):
        d,_,_,F,a,k,z=M[i]; v0=vj[i]; v1=min(vj[i+1],math.sqrt(v0*v0+2*a*d)); vj[i+1]=v1
        vp=min(F,math.sqrt((2*a*d+v0*v0+v1*v1)/2)); t=(2*vp-v0-v1)/a+max(0,d-(2*vp*vp-v0*v0-v1*v1)/(2*a))/max(vp,1e-6); T[k]+=t; L[k]+=d
    return T,L
if __name__=='__main__':
    M=moves(sys.argv[1]); T,L=plan(M); print(f"{sum(T.values())/3600:.2f} h  {sys.argv[1][-45:]}")
    for k,t in T.most_common(): print(f"  {k:22}{t/3600:6.2f} h {L[k]/1000:7.0f} m {L[k]/t:6.0f} mm/s reales")
