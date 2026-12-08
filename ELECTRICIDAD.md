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


## Revisión E02 - 8 diciembre 2026

Tablero TG-01 reubicado en pared LATERAL derecha, cerca esquina frontal y TV: X=13.87, Y=0.75, H=1.50 m. Contador exterior opuesto, a X=14.26, Y=0.75; entrada desde poste esquemática, interruptor general IG-01 exterior y alimentación al tablero diferenciados. No es un detalle constructivo aprobado de acometida.

Franja compacta en el pasillo: P1 agrupa servicios en una banda de 0.20 m entre ejes; P2 en 0.10 m. Esta es una agrupación gráfica y de coordinación. No conecta eléctricamente circuitos distintos. Diámetros, cantidad de conductos, ocupación y reducción de capacidad por agrupamiento requieren cálculo.

Colores: alimentación amarillo; tomas P1 azul/P2 cian; luces P1 naranja/P2 violeta; duchas rojo; lavadora rosa; otros equipos gris oscuro. Los colores son del modelo de canalizaciones, no identifican conductores de fase, neutro o protección.

DUC1 y DUC2: circuitos y protecciones exclusivos para cada ducha. C13: lavadora. Los calibres solicitados 10 AWG para tomas, 12 AWG para luces y 10 AWG para duchas se registran como preferencias pendientes. No se asignan amperajes ni se valida 10 AWG para duchas sin placa, tensión, recorrido y condiciones de instalación. Referencia fabricante: https://www.lorenzetti.com.br/manuais/lorenshower/manual_es_en.pdf . Acometida por coordinar con distribuidora y normativa local (CNEE/EEGSA cuando corresponda).

Visibilidad de la casa: 0 a 100 %. En 100 % se utiliza material opaco, no queda limitada a transparencia de 30 %.
