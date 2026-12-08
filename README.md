# Planos Juan Isaías

Visor 3D de la vivienda: primera planta sin techo, primera y segunda planta sin techo, y vivienda completa.

## Página web
https://alex-riky.github.io/planos-juan-isaias/

Permite girar 360°, acercar, alejar, desplazar la cámara, vistas frontal/superior y pantalla completa.

## Actualizar
1. Editar **juan-isaias.blend** en Blender 5.3, manteniendo las escenas **01_Primer_piso**, **02_Primero_y_segundo** y **03_Vivienda_completa**.
2. Subir el archivo a **main**. GitHub Actions exporta los GLB, genera nuevas vistas y publica GitHub Pages automáticamente.
3. Para agregar etapas, editar **model-config.json** y añadir su escena a Blender.

## Probar localmente
Ejecutar `python -m http.server 8080` y abrir http://localhost:8080

Exportación manual: `blender -b juan-isaias.blend --python export_web.py -- --output .`

## Archivos
- index.html, styles.css, app.js: interfaz.
- model-viewer.min.js: Google model-viewer 4.4.0, Apache-2.0.
- model-config.json: configuración de etapas.
- export_web.py: exportación optimizada por materiales.
- modelos.json: revisión y modelos generados.
- juan-isaias.blend: archivo editable, amueblado y con jardín.

## Medidas
Jardín P1 **7 × 1 m**, por 10 − (4 + 1.20 + 3.80). Patio P2 **7 × 1.50 m**. Isla sobre el muro existente: **1.50 m**.

La sección de la columna y los detalles no acotados son referenciales. El modelo no sustituye el dimensionamiento estructural.
