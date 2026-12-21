# Metalista 2026

Los discos iberoamericanos del año según la crítica: ranking agregado de las listas de fin de año, con el desglose de cada disco por lista. https://www.metalista.org/

## Cómo se suman los puntos

- Cada aparición vale 3 puntos de base y el puesto suma un bono. Listas con orden, de cualquier largo: 1° = 8 puntos, 2° a 5° = 6, 6° a 10° = 4, del 11 en adelante = 3, mención de honor = 2.
- Listas sin orden: 25 discos o menos = 4 puntos cada uno; más de 25 = 3.
- Empates: más listas, después más primeros puestos.

## Cómo agregar una lista

1. Crear un archivo en `data/listas/` con la cabecera (`# medio:`, `# titulo:`, `# region:`, `# url:`, `# tipo: ranked|unranked`) y una línea por disco: `N. Artista - Disco || Sello` (sello opcional; sin número en listas sin orden).
2. Si el mismo disco aparece escrito distinto, sumarlo a `data/alias.txt`.
3. Géneros a mano en `data/discos.txt`.
4. Correr `python3 scripts/build.py`, que regenera `data/ranking.json` y, con `scripts/prerender.py`, la versión estática del top 25 dentro de `index.html` (para buscadores y vistas previas) y `sitemap.xml`. No editar a mano lo que está entre los marcadores `<!--pre-->`, `<!--pre3-->`, `<!--srcs-->`, `<!--upd-->` y `<!--ld-->`.

Diseño: "Vinilo de noche" (azul cobalto y rosa, Instrument Serif + Geist).

## Seguridad

- El JavaScript de la página está en `app.js` (no en `index.html`): la política de seguridad (CSP en `vercel.json`) no permite scripts en línea.
- Las tipografías están en `fonts/` (sin Google Fonts): la página no carga nada de otros sitios. Si se suma un recurso externo, hay que agregarlo a la CSP.
