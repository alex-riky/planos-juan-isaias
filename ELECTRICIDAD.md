# Planos de electricidad en 3D

Entrega independiente de los tres modelos arquitectónicos existentes.

- Primera planta: casa y losa de entrepiso transparentes; cubierta alta sobre la sala de doble altura; instalación P1.
- Primera y segunda: casa, losas y terraza transparentes; instalación de ambos niveles.
- Completo: añade iluminación y mando en la llegada de azotea.
- Un solo material para toda la casa: CASA_TRANSPARENTE. Las tuberías TUBERIA_NARANJA son opacas. La web permite ajustar la opacidad de la casa.
- Tablero TG-01: pared derecha de sala, lado del camino, X=13.89, Y=4.65 m. Centro propuesto a 1.50 m del piso P1.
- Rutas horizontales propuestas dentro del espesor de losas, Z=2.91 y 5.91 m, con bajadas a los dispositivos. Jardín con tramo enterrado representativo. Revisar estructura e interferencias en obra.

## Archivos

`electricidad-juan-isaias.blend` contiene E01_Primera_planta, E02_Primera_y_segunda y E03_Completo. Se guarda separado de juan-isaias.blend. Los GLB electricidad-*.glb se publican sin reemplazar los GLB arquitectónicos.

Generar con Blender 5.3:

    blender -b juan-isaias.blend --python crear_electricidad_3d.py

El generador usa puntos-electricos.json y produce rutas-electricas.json; comprueba que los cuatro archivos arquitectónicos originales mantienen sus hashes.

152 puntos y 225 rutas de coordinación. Los tubos tienen grosor visual para facilitar la lectura; no especifica diámetro de instalación. No define cableado, conductores, protecciones, acometida ni cálculos de carga. Son rutas propuestas para coordinar con el electricista y la estructura, no un plano ejecutivo.
