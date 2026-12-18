# Los discos de 2026 según la crítica

Ranking agregado de las listas de fin de año de discos de 2026, con el desglose de cada disco por lista.

## Cómo se suman los puntos

- Listas con orden, de cualquier largo: 1° = 10 puntos, 2° a 5° = 5, 6° a 10° = 2, del 11 en adelante = 1.
- Listas sin orden: 25 discos o menos = 3 puntos cada uno; más de 25 = 1.
- Empates: más listas, después más primeros puestos.

## Cómo agregar una lista

1. Crear un archivo en `data/listas/` con la cabecera (`# medio:`, `# titulo:`, `# region:`, `# url:`, `# tipo: ranked|unranked`) y una línea por disco: `N. Artista - Disco || Sello` (sello opcional; sin número en listas sin orden).
2. Si el mismo disco aparece escrito distinto, sumarlo a `data/alias.txt`.
3. Géneros a mano en `data/discos.txt`.
4. Correr `python3 scripts/build.py`, que regenera `data/ranking.json`.

Diseño: tema Ribbon de [Hallmark](https://github.com/nutlope/hallmark).
