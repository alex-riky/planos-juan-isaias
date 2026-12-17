# Correccion E07

Por solicitud del usuario, los tomacorrientes vuelven al trazado E05: troncal a **0.45 m**, conservando ubicaciones y alturas especiales. Se retira la franja de referencia del solero y las cotas de la bajada desde 1.10 m. Las cajas nuevas, la iluminacion y los apagadores se conservan. Esta correccion sustituye el criterio de troncal del historial E06 siguiente.

# Electricidad · Revisión E06 · Primer nivel

La revisión activa muestra únicamente tomacorrientes, apagadores e iluminación del primer nivel, siguiendo la referencia de video del usuario. Los modelos arquitectónicos originales, los GLB eléctricos de dos plantas y completo y el archivo eléctrico E05 permanecen intactos.

## Tuberías y cajas

La troncal de tomacorrientes sigue las paredes al eje aproximado del solero intermedio, a **1.10 m** del piso terminado. Desde ella bajan ramales a las tomas generales de **0.45 m**. Se conservan las alturas particulares de cocina, TV y otros equipos. Los vanos originales se mantienen; hay desvíos bajo antepechos o por piso en puertas. La franja del solero es una referencia visual, no define su sección ni el armado. Coordinar la integración de tuberías con estructura antes de ejecutar; no se especifican perforaciones ni cortes de acero.

Se representan **40 cajas de tomacorriente**, **14 cajas de apagador** y **18 cajas octogonales de techo** para plafoneras y colgante, además de los registros de derivación y jalado. Iluminación y apagadores conservan su trazado por losa y sus bajadas. Las cajas y las tuberías se ocultan juntas según el filtro seleccionado. Los mecanismos three-way existentes se conservan.

Solo se muestran dos gabinetes principales: IG-01 posterior al contador y TG-01 en la pared lateral derecha cerca de la esquina y TV. Una tubería llega a IG-01 y otra sale hacia TG-01. El contador de la distribuidora se omite.

## Uso del visor

Los botones de colores permiten combinar Tomacorrientes, Apagadores y luces, Alimentación y Referencia del solero. No hay selectores de servicio o planta separados. La visibilidad de la casa va de 0 a 100 %. Las vistas «Bajada a toma» y «Caja de plafonera» acercan los detalles. El recorrido interior existente y los modelos arquitectónicos permanecen disponibles.

Archivos nuevos: `electricidad-primer-nivel.blend`, `electricidad-primer-nivel.pdf` (tres láminas). Se actualiza `electricidad-primera.glb`. El resto del historial eléctrico sigue disponible en sus archivos originales, sin formar parte de la vista activa E06.

## Generación y alcance

Blender 5.3: abrir `juan-isaias.blend` y ejecutar `crear_electricidad_3d.py`. Depende de `componentes_electricos.py`, `cajas_registro.py`, `rutas_paredes.py` y los JSON de muros y puntos. El generador compara hashes de los archivos protegidos antes y después. `guia_primer_nivel.py` genera las láminas con ReportLab; incorpora imágenes de detalle opcionales si existen en `_review_E06/`.

Las dimensiones de las cajas y el grosor visible de los tubos son representativos. No son diámetros comerciales ni cálculo de ocupación. Los grupos visuales no unen circuitos independientes. Conductores, protecciones, tensión, cargas y coordinación estructural requieren definición técnica antes de construir. La revisión no es un esquema de conexión de bornes.
