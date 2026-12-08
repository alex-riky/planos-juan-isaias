# Electricidad y recorrido interior · Revisión E03

Los cuatro archivos arquitectónicos originales se conservan intactos. La instalación eléctrica se entrega en tres GLB independientes y electricidad-juan-isaias.blend.

Solo se representan dos gabinetes principales: IG-01, caja posterior al contador, y TG-01, tablero en pared lateral derecha cerca de la esquina y TV (13.87, 0.75, 1.50 m). El contador de la distribuidora y el poste se omiten.

## Filtros y grupos

El visor permite aislar tomacorrientes, iluminación/apagadores, duchas, lavadora, alimentación o reserva. Se combina con primera planta, segunda o azotea. Los puntos y cajas de paso se filtran junto con su tubería. Refrigerador y microondas aparecen en tomacorrientes. La casa y los dos gabinetes principales permanecen de contexto; opacidad de casa entre 0 y 100 %.

T1/T2 y L1/L2 son grupos funcionales de tomas y luces por planta. No significan que un solo interruptor sea suficiente para todos los tomas o luces de una planta. Se conservan identificadores detallados del anteproyecto para el cálculo posterior. D1 y D2: cada ducha con protección exclusiva. LV: lavadora independiente. Tensión, potencia, amperajes, polos, conductores, tierra y protección diferencial por confirmar; 220 V no es una medida de consumo. Ver manual real de cada equipo: https://www.lorenzetti.com.br/manuais/lorenshower/manual_es_en.pdf

Las rutas principales se escalonan en altura dentro de la losa representada y se separan lateralmente. No hay cajas comunes entre servicios de distinto color. Los diámetros, ocupación, agrupamiento, fijaciones y cruces deben coordinarse con el electricista y la estructura; el modelo es de coordinación, no plano ejecutivo. Los colores representan servicios, no conductores.

## Recorrido interior

Entrar a la casa inicia una cámara a 1.62 m de altura que pasa por sala, tablero, comedor, cocina, pasillo, baño, dormitorios, escalera en L, segunda planta y patio. Primera planta: 15 paradas; modelos de dos niveles: 29. Se puede pausar, continuar, retroceder, avanzar, saltar a una parada o salir. Los filtros se mantienen durante el recorrido. No hay movimiento automático al abrir la página; respeta movimiento reducido. El mismo recorrido funciona en los modelos arquitectónicos sin modificar sus archivos, con encuadres y rótulos adecuados.

Generación: Blender 5.3, abrir juan-isaias.blend y ejecutar crear_electricidad_3d.py. El generador compara hashes de los originales antes y después.

