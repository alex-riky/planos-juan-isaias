# Electricidad y recorrido interior · Revisión E05

Los cuatro archivos arquitectónicos originales se conservan intactos. La instalación eléctrica se entrega en tres GLB independientes y electricidad-juan-isaias.blend.

Solo se representan dos gabinetes principales: IG-01, caja posterior al contador, y TG-01, tablero en pared lateral derecha cerca de la esquina y TV (13.87, 0.75, 1.50 m). El contador de la distribuidora se omite. Se representa una llegada referencial desde poste, sin afirmar posición levantada del poste. El tubo entrante llega a la cara superior de IG-01; otro tubo sale de su cara inferior y llega al tablero TG-01.

## Filtros y grupos

La leyenda de colores contiene botones multiselección, sin selectores separados de servicio o planta. Se pueden combinar Tomas P1 + Luces/apagadores P1, o cualquier conjunto de grupos disponibles. Duchas P1/P2 tienen botones separados. Tomas P1 aparece activado inicialmente; Mostrar todo activa los grupos y Ocultar instalaciones los desactiva. Tuberías, puntos y cajas de paso se filtran juntos. La casa y gabinetes principales quedan de referencia; casa con opacidad de 0 a 100 %.

T1/T2 y L1/L2 son grupos funcionales de tomas y luces por planta. No significan que un solo interruptor sea suficiente para todos los tomas o luces de una planta. Se conservan identificadores detallados del anteproyecto para el cálculo posterior. D1 y D2: cada ducha con protección exclusiva. LV: lavadora independiente. Tensión, potencia, amperajes, polos, conductores, tierra y protección diferencial por confirmar; 220 V no es una medida de consumo. Ver manual real de cada equipo: https://www.lorenzetti.com.br/manuais/lorenshower/manual_es_en.pdf

Los 40 puntos de tomas generales P1 conservan sus ubicaciones. La troncal recorre los muros originales a Z=0.35 m, con ramales cortos y subidas locales para tomas de TV, encimera, refrigerador y campana. Los cruces inevitables de puertas se proponen bajo el piso a Z=-0.10 m; deben coordinarse con estructura, impermeabilización y construcción existente. No se propone tubería atravesando libremente las puertas ni rozas indiscriminadas en columnas. Se preservan los circuitos de ducha/lavadora independientes y tomas P2 según revisión anterior. Luces y apagadores siguen por losa.

La longitud geométrica única del grupo Tomas P1 pasa de 229.23 a 87.72 m (61.7 % menos). Es una comparación del trazado visual fusionado, no cantidad certificada para compra, ahorro de costo, cantidad de circuitos ni verificación de ocupación. La agrupación visual no une circuitos independientes. Diámetros, conductores, protecciones y coordinación estructural están pendientes.

## Recorrido interior

Entrar a la casa inicia una cámara a 1.62 m, con subida por la escalera en L. El avance automático usa velocidad según distancia (aprox. 0.65 m/s), esquinas suavizadas y mirada en el sentido de la marcha. No hace pausas obligatorias entre ambientes. Pausar y Continuar conservan el tramo en curso; también se puede avanzar, retroceder o elegir un ambiente. Los saltos manuales de ambiente son directos, sin atravesar paredes en una animación entre destinos alejados. Los filtros se conservan. El mismo método se aplica a los modelos arquitectónicos originales sin cambiar sus archivos. Respeta movimiento reducido y pausa al ocultar la página.

Generación: Blender 5.3, abrir juan-isaias.blend y ejecutar crear_electricidad_3d.py. Depende de rutas_paredes.py y muros-base-electricidad.json. El generador compara hashes de los originales antes y después.


## Revisión E05 (8 dic 2026)

- Tomacorrientes de uso general (dormitorios, sala, comedor y pasillos, P1 y P2): de 0.35 a **0.45 m** del piso terminado de su planta. Exteriores se mantienen a 0.50 m. Reserva de estufa/horno a 0.45 m, oculta detrás del artefacto.
- Cocina sobre encimera a **1.15 m** (encimera 0.90 m + 0.25 m); isla 1.07 m; refrigerador, lavadora y lavamanos 1.10 m; microondas 1.40 m; TV 1.45 m; campana 2.10 m. Sin cambio.
- La troncal de tomas P1 sube a **0.45 m** para entrar y salir de cada caja de toma (cada caja es punto de jalado). Bajo las dos ventanas de la sala (antepecho 0.40 m) pasa a 0.32 m; las puertas se siguen cruzando bajo el piso a -0.10 m.
- **Cajas de registro** (grises en el modelo, filtradas con su servicio): criterio de cableado de máximo **3 curvas de 90° (270°) entre dos cajas** y una caja en cada derivación en T. Resultado: 113 registros (92 en derivaciones, 18 por curvas, 3 registros de piso para luces de jardín); verificación automática en el generador (`cajas_registro.py`) y lista con coordenadas en `rutas-electricas.json` → `cajas_registro`.
- Apagadores diferenciados por planta: **verde = primera planta**, **rosado = segunda planta y llegada a azotea**. Luminarias siguen en amarillo.
- Casa transparente y gabinetes sin cambios; solo se reemplazó la capa eléctrica (E_Tuberia_P1/P2/Azotea) y se reexportaron los tres GLB.
