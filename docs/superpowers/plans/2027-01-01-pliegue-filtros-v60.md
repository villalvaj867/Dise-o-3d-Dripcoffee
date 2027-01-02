# Pliegue · plan

> Movido a `disenos-aprobados/pliegue/` el 2027-01-02.

**Meta:** soporte de mesa plisado para filtros V60, tallas 01 y 02, según `docs/superpowers/specs/2027-01-01-pliegue-filtros-v60-design.md`.
**Cómo:** una lámina de 2 líneas de impresión que recorre el contorno plisado; se inclina y se corta con una superficie curva. La altura del borde tiene un solo máximo y un solo mínimo en el contorno: cada capa es una sola isla, sin saltos.
**Ejecución:** en esta sesión, sin subagentes (decisión propia: pieza única y tareas encadenadas).

Comprobaciones (fallan el script): estanca, 1 cuerpo, 0 no-manifold, voladizo > 45° = 0, 1 isla en cada capa, papel sin choque, no vuelca con 0, 10, 50 y 100 filtros.

- [x] **1. Modelo** `pliegue/pliegue.py [01|02]` → `stl/pliegue_{01,02}.stl`, `stl/uso/*`; las comprobaciones de arriba, `check_pieza.py` y `check_limpieza.py`.
- [x] **2. Tiempos reales** `pliegue/construir.sh` en PETG (perfil rápido de la Órbita) y PLA (`perfil_pla.py`). Meta PETG: 01 ≤ 1 h 15, 02 ≤ 1 h 45. Si no llega, ajustar y repetir.
- [x] **3. Imágenes** `pliegue/render_fotos.sh` + `lamina.py` → `lamina_pliegue.png`. Mirarlas. **Parar aquí: el usuario aprueba la forma.**
- [x] **4. Entrega de impresión** (textura elegida: Moleteado, 2027-01-02; la medida del papel sigue pendiente): G-code, 3MF laminado, `hoja_impresion.py`, CLAUDE.md, qué vigilar y cómo imprimir en el chat.

**Casos que nadie pidió pero muerden:** papel más ancho de lo previsto (128 en la 02, 107 en la 01 deben entrar); último filtro solo (no se escurre ni vuelca); pieza vacía empujada con el dedo; borde fino que corte o se rompa; filtros que se enganchen en los pliegues al salir.
