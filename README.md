# Los discos de 2026 según la crítica

Ranking agregado de las listas de fin de año de discos de 2026, con el desglose de cada disco por lista.

## Cómo se suman los puntos

- Cada aparición vale 3 puntos de base y el puesto suma un bono. Listas con orden, de cualquier largo: 1° = 8 puntos, 2° a 5° = 6, 6° a 10° = 4, del 11 en adelante = 3, mención de honor = 2.
- Listas sin orden: 25 discos o menos = 4 puntos cada uno; más de 25 = 3.
- Empates: más listas, después más primeros puestos.

## Cómo agregar una lista

1. Crear un archivo en `data/listas/` con la cabecera (`# medio:`, `# titulo:`, `# region:`, `# url:`, `# tipo: ranked|unranked`) y una línea por disco: `N. Artista - Disco || Sello` (sello opcional; sin número en listas sin orden).
2. Si el mismo disco aparece escrito distinto, sumarlo a `data/alias.txt`.
3. Géneros a mano en `data/discos.txt`.
4. Correr `python3 scripts/build.py`, que regenera `data/ranking.json`.

Diseño: tema Ribbon de [Hallmark](https://github.com/nutlope/hallmark).
