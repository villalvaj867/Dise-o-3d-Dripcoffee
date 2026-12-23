#!/usr/bin/env bash
# Hoja de revisión de cada placa y montaje 2 × 2 (hoja_impresion_juego.png)
cd "$(dirname "$0")"; t=$(mktemp -d)
C=$'# Común\nPerfil de la cuna ya impresa, sin cambios\nSoporte solo detrás, bajo las uñas\n# Qué vigilar\n'
n1=$'J y clavijas: punta limpia, sin pelillos\nBalanza mini: suelo plano, la balanza entra\nEmpezar por esta placa'
n2=$'Medir antes la balanza y las cucharas\nHueco balanza 164 × 33 · ranura cuchara 9,5\nLa más larga: revisar la 1.ª capa'
n3=$'Medir antes la pila de filtros\nAro a 150 mm de la pared: no apoyar peso'
n4=$'Canal de 12 mm: sin hilos dentro\nLa bolsa enrollada entra por la derecha'
T=(- "1 · Ganchos y balanza mini" "2 · Balanza normal y cucharas" "3 · Filtros de cesta" "4 · Bolsa de café")
for k in 1 2 3 4; do n=n$k; printf '%s%s\n' "$C" "${!n}" > $t/$k.txt
  python3 ../../herramientas/hoja_impresion.py gcode/HexaOrden-Placa$k-*.gcode $t/$k.png --titulo "Placa ${T[$k]}" --notas $t/$k.txt >/dev/null & done; wait
python3 -c "
from PIL import Image
i=[Image.open(f'$t/{k}.png').convert('RGB') for k in (1,2,3,4)]; w,h=i[0].size; m=Image.new('RGB',(2*w,2*h))
[m.paste(a,((k%2)*w,(k//2)*h)) for k,a in enumerate(i)]; m.save('hoja_impresion_juego.png')"; rm -rf $t
