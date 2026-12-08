"""Exporta las escenas de Blender al visor web. Ejecutar con Blender 5.3.
blender -b juan-isaias.blend --python export_web.py -- --output .
"""
import argparse, collections, hashlib, json, os, re, shutil, sys
from datetime import datetime, timezone
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--output", default=str(ROOT))
parser.add_argument("--render-previews", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
OUT = Path(args.output).resolve()
OUT.mkdir(parents=True, exist_ok=True)
config = json.loads((ROOT/"model-config.json").read_text(encoding="utf-8-sig"))
source = ROOT/config["source"]
if not source.is_file():
    raise RuntimeError("Falta el archivo fuente " + str(source))
if Path(bpy.data.filepath).resolve() != source.resolve():
    bpy.ops.wm.open_mainfile(filepath=str(source))
revision = hashlib.sha256(source.read_bytes()).hexdigest()[:12]
material_cache = {}

def web_material(material):
    if material is None:
        material = bpy.data.materials.get("Web neutral") or bpy.data.materials.new("Web neutral")
    if material.name in material_cache:
        return material_cache[material.name]
    copy = material.copy()
    copy.name = "WEB " + material.name
    # glTF has no procedural Blender noise: preserve its chosen base color.
    if copy.use_nodes:
        shader = copy.node_tree.nodes.get("Principled BSDF")
        if shader:
            base = shader.inputs.get("Base Color")
            if base and base.is_linked:
                for link in list(base.links):
                    copy.node_tree.links.remove(link)
                base.default_value = material.diffuse_color
            if "vidrio ducha" in material.name.lower():
                shader.inputs["Alpha"].default_value = .28
                copy.diffuse_color = (*copy.diffuse_color[:3], .28)
                copy.surface_render_method = "DITHERED"
    material_cache[material.name] = copy
    return copy

def export_model(spec):
    scene = bpy.data.scenes.get(spec["scene"])
    if scene is None:
        raise RuntimeError("No existe la escena configurada: " + spec["scene"])
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    batches = {}
    included = 0
    for obj in list(scene.objects):
        if obj.type not in {"MESH", "CURVE", "SURFACE", "FONT"} or obj.hide_render:
            continue
        if not obj.visible_get() or any(col.name == "Entorno" or col.hide_render for col in obj.users_collection):
            continue
        if obj.type == "FONT":  # Keep measurement guides in Blender and measured plan images.
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        if mesh is None:
            continue
        matrix = obj.matrix_world
        per_material = {}
        for polygon in mesh.polygons:
            material = mesh.materials[polygon.material_index] if len(mesh.materials)>polygon.material_index else None
            key = material.name if material else "Web neutral"
            batch = batches.setdefault(key, {"vertices": [], "faces": [], "smooth": [], "material": material})
            index_map = per_material.setdefault(key, {})
            face = []
            for index in polygon.vertices:
                if index not in index_map:
                    index_map[index] = len(batch["vertices"])
                    batch["vertices"].append(tuple(matrix @ mesh.vertices[index].co))
                face.append(index_map[index])
            if matrix.determinant() < 0:
                face.reverse()
            batch["faces"].append(face)
            batch["smooth"].append(polygon.use_smooth)
        evaluated.to_mesh_clear()
        included += 1
    if not batches:
        raise RuntimeError("La escena no contiene geometria visible: " + spec["scene"])
    web = bpy.data.scenes.new("WEB export " + spec["id"])
    web.unit_settings.system = "METRIC"
    created = []
    for name, data in batches.items():
        mesh = bpy.data.meshes.new("WEB " + name)
        mesh.from_pydata(data["vertices"], [], data["faces"])
        mesh.update()
        mesh.materials.append(web_material(data["material"]))
        for polygon, smooth in zip(mesh.polygons, data["smooth"]):
            polygon.use_smooth = smooth
        obj = bpy.data.objects.new("WEB " + name, mesh)
        web.collection.objects.link(obj)
        created.append(obj)
    bpy.context.window.scene = web
    bpy.context.view_layer.update()
    properties = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    options = dict(filepath=str(OUT/spec["file"]), export_format="GLB",
                   export_apply=True, export_materials="EXPORT", export_animations=False,
                   export_cameras=False, export_lights=False, use_active_scene=True, use_visible=True,
                   use_renderable=True, export_extras=False, export_yup=True)
    options = {key:value for key,value in options.items() if key in properties}
    bpy.ops.export_scene.gltf(**options)
    result = dict(spec)
    result.pop("scene", None)
    result["bytes"] = (OUT/spec["file"]).stat().st_size
    result["drawGroups"] = len(created)
    result["sourceObjects"] = included
    bpy.context.window.scene = scene
    bpy.data.scenes.remove(web)
    for obj in created:
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)
    print("EXPORTED", spec["file"], result["bytes"], "bytes", len(batches), "material groups", flush=True)
    return result

def render_image(scene, file, camera=None, mode=None):
    bpy.context.window.scene = scene
    cam = scene.camera
    original = (cam.location.copy(), cam.rotation_euler.copy(), cam.data.type, cam.data.ortho_scale)
    if camera:
        cam.location = camera["location"]
        cam.rotation_euler = (Vector(camera["target"])-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = camera["scale"]
    guides = [o for o in bpy.data.objects if o.name.startswith(("Cota jardin", "Cota patio"))]
    old_guides = {o:o.hide_render for o in guides}
    for obj in guides:
        obj.hide_render = mode not in {"plan1", "plan2"}
    first_floor = bpy.data.collections.get("Planta_1")
    lamp = bpy.data.collections.get("LAMPARA_SALA_DOBLE_ALTURA")
    unlinked = False
    old_lamp = lamp.hide_render if lamp else False
    if mode == "plan2":
        if first_floor and first_floor.name in scene.collection.children:
            scene.collection.children.unlink(first_floor)
            unlinked = True
        if lamp:
            lamp.hide_render = True
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 750
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    target = OUT/(Path(file).stem + ".png")
    scene.render.filepath = str(target)
    bpy.ops.render.render(write_still=True, scene=scene.name)
    if unlinked:
        scene.collection.children.link(first_floor)
    if lamp:
        lamp.hide_render = old_lamp
    for obj, hidden in old_guides.items():
        obj.hide_render = hidden
    cam.location,cam.rotation_euler,cam.data.type,cam.data.ortho_scale = original
    return target.name

models = [export_model(spec) for spec in config["models"]]
gallery = [{"title":item["title"], "file":item["file"]} for item in config.get("gallery",[])]
if OUT != ROOT:
    for name in ["index.html","styles.css","app.js","icono.svg","model-viewer.min.js","MODEL-VIEWER-LICENSE.txt","planos-electricos.pdf",config["source"]]:
        shutil.copy2(ROOT/name, OUT/name)
    for spec in config["models"]:
        if (ROOT/spec["poster"]).is_file():
            shutil.copy2(ROOT/spec["poster"], OUT/spec["poster"])
    for item in gallery:
        if (ROOT/item["file"]).is_file():
            shutil.copy2(ROOT/item["file"], OUT/item["file"])
if args.render_previews:
    for spec, model in zip(config["models"], models):
        model["poster"] = render_image(bpy.data.scenes[spec["scene"]],spec["poster"])
    for spec, result in zip(config.get("gallery",[]), gallery):
        result["file"] = render_image(bpy.data.scenes[spec["scene"]],spec["file"],spec.get("camera"),spec.get("mode"))
old_manifest = json.loads((ROOT/"modelos.json").read_text(encoding="utf-8-sig")) if (ROOT/"modelos.json").is_file() else {}
manifest = {"title":config["title"], "version":revision, "updatedAt":datetime.now(timezone.utc).isoformat(),
            "source":config["source"], "repository":config["repository"], "models":models, "gallery":gallery}
for key in ["electricalModels", "electricalVersion", "electricalUpdatedAt"]:
    if key in old_manifest: manifest[key] = old_manifest[key]
if OUT != ROOT:
    for name in ["electricidad-juan-isaias.blend", "puntos-electricos.json", "rutas-electricas.json"] + [m["file"] for m in old_manifest.get("electricalModels", [])]:
        if (ROOT/name).is_file(): shutil.copy2(ROOT/name, OUT/name)
(OUT/"modelos.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
index = OUT/"index.html"
if index.is_file():
    html = index.read_text(encoding="utf-8-sig")
    html = re.sub(r"(app\.js|styles\.css)\?v=[a-zA-Z0-9_-]+",lambda m:m[1]+"?v="+revision,html)
    index.write_text(html,encoding="utf-8")
print("WEB_EXPORT_COMPLETE", str(OUT), revision, flush=True)
