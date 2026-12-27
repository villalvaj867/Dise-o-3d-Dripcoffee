"""Soporte solo detrás de la espalda (z ≤ −2,6) y junto a los dos anclajes."""
import re, trimesh, numpy as np
from pathlib import Path
D=Path(__file__).parent; m=trimesh.load(D/"stl/M_molino_m01.stl",process=False); c=m.bounds.mean(0); typ="";z=x=y=0;S=[]
for l in open(D/"gcode/HexaOrden-Molino-M01-v3-PLA-CC2.gcode"):
    if l.startswith(";TYPE:"): typ=l[6:]
    elif l.startswith(";Z:"): z=float(l[3:])
    elif l[:3] in("G1 ","G2 ","G3 "):
        a=dict(re.findall(r"([XYE])(-?[\d.]+)",l.split(";")[0])); X,Y=float(a.get("X",x)),float(a.get("Y",y))
        if "upport" in typ and float(a.get("E",0))>0 and("X" in a or "Y" in a): S.append((X-128+c[0],-(Y-128+c[1]),z+m.bounds[0,2]))
        x,y=X,Y
S=np.array(S); d=np.min([abs(S[:,0]-a) for a in(-21.65,21.65)],axis=0)
print("soporte:",len(S),"puntos, z máx",S[:,1].max().round(2),"· fuera de sitio",((S[:,1]>-2.6)|(d>12)).sum())
