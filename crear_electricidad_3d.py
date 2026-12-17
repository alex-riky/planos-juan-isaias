"""Genera una entrega electrica independiente. Nunca guarda sobre la arquitectura original.
Blender: blender -b juan-isaias.blend --python crear_electricidad_3d.py
Las tuberias son rutas de coordinacion propuestas, no un calculo de instalacion.
"""
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
import bpy, json, math, hashlib, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rutas_paredes import wall_routes, unique_length
from cajas_registro import calcular as calcular_registros, MAX_CURVAS
from componentes_electricos import componentes
from mathutils import Vector

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'juan-isaias.blend'
if not SOURCE.exists():SOURCE=ROOT/'juan isaias.blend'
data=json.loads((ROOT/'puntos-electricos.json').read_text(encoding='utf-8-sig'))
points=data['puntos']
original_names=[n for n in ['electricidad-dos-plantas.glb','electricidad-completo.glb','electricidad-juan-isaias.blend','primera-planta.glb','primera-y-segunda-planta.glb','vivienda-completa.glb','juan-isaias.blend','juan isaias.blend'] if (ROOT/n).exists()]
before={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in original_names}
if Path(bpy.data.filepath).resolve()!=SOURCE.resolve():bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
bpy.context.window.scene=bpy.data.scenes['03_Vivienda_completa'];bpy.context.view_layer.update()

def material(name,color,alpha=1,emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,alpha);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*color,alpha);s.inputs['Alpha'].default_value=alpha
    s.inputs['Roughness'].default_value=.48;s.inputs['Metallic'].default_value=.0
    if emission:s.inputs['Emission Color'].default_value=(*color,1);s.inputs['Emission Strength'].default_value=emission
    if alpha<1:m.surface_render_method='DITHERED';m.use_transparency_overlap=False
    return m
ghost=material('CASA_TRANSPARENTE',(.45,.56,.59),.22)
orange=material('TUBERIA_NARANJA',(.92,.075,.002),1,.06)
route_colors={
 'ALIMENTACION':material('CONDUCTO_Alimentacion',(.66,.45,.002),1,.08),
 'TOMAS_P1':material('CONDUCTO_Tomas_P1',(.018,.10,.72),1,.10),
 'TOMAS_P2':material('CONDUCTO_Tomas_P2',(.015,.40,.57),1,.08),
 'LUCES_P1':orange,
 'LUCES_P2':material('CONDUCTO_Luces_P2',(.40,.045,.60),1,.08),
 'DUCHAS':material('CONDUCTO_Duchas',(.65,.025,.025),1,.06),
 'LAVADORA':material('CONDUCTO_Lavadora',(.62,.075,.28),1,.06),
 'EQUIPOS':material('CONDUCTO_Equipos',(.10,.12,.17),1,.04)}
filter_mats={}
def filtered_material(mat,group,f):
    key=(mat.name,group,f)
    if key not in filter_mats:
        m=mat.copy();m.name=f'FILTRO__{group}__P{f}__{mat.name}';filter_mats[key]=m
    return filter_mats[key]
PX,PY,PZ=13.87,.75,1.50
boxmat=material('CAJAS_NARANJA',(.85,.16,.012),1,.06)
switchmat=material('APAGADORES',(.27,.17,.36))
# Apagadores diferenciados por planta (E05): P1 verde, P2 y llegada a azotea rosado.
switchmats={1:material('APAGADORES_P1',(.10,.70,.05),1,.12),2:material('APAGADORES_P2',(.95,.04,.55),1,.12)}
switchmats[3]=switchmats[2]
socketmat=material('TOMACORRIENTES',(.06,.32,.38))
lum=material('LUMINARIAS',(1,.64,.09),1,.35)
panelmat=material('TABLERO',(.09,.12,.14))
white=material('ROTULOS',(.98,.98,.93),1,.2)
cols={}
for name in ['E_Casa_P1','E_Casa_P2','E_Casa_Cubierta','E_Losa_P1','E_Cubierta_DobleAltura','E_Tuberia_P1','E_Tuberia_P2','E_Tuberia_Azotea']:
    cols[name]=bpy.data.collections.new(name)

# Evaluated architectural meshes are copied to separate collections, with ONE translucent tone.
dg=bpy.context.evaluated_depsgraph_get()
def clone_mesh(obj,col):
    if obj.type not in {'MESH','CURVE','SURFACE'} or obj.hide_render:return
    ev=obj.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
    ob=bpy.data.objects.new('Transparente '+obj.name,me);ob.matrix_world=obj.matrix_world.copy();me.materials.clear();me.materials.append(ghost);col.objects.link(ob)
    for face in me.polygons:face.material_index=0
    return ob
for level in [1,2]:
    source_col=bpy.data.collections['Planta_'+str(level)]
    objects=set(source_col.all_objects)
    objects.update(o for o in bpy.data.objects if any(c.name.startswith('AMUEBLADO') for c in o.users_collection) and any(c.name.startswith('AMUEBLADO_P'+str(level)) or c.get('planta')==level for c in o.users_collection))
    # Furniture collections have independent names. Classify by their bounding height and original scene membership.
    scene=bpy.data.scenes['01_Primer_piso' if level==1 else '02_Primero_y_segundo']
    for ob in scene.objects:
        if any(c.name.startswith('AMUEBLADO') for c in ob.users_collection):
            zs=[(ob.matrix_world@Vector(v)).z for v in ob.bound_box] if ob.type in {'MESH','CURVE'} else []
            if zs and ((max(zs)<2.85 and level==1) or (min(zs)>2.85 and level==2)):objects.add(ob)
    for ob in objects:
        copied=clone_mesh(ob,cols['E_Casa_P'+str(level)])
        if level==2 and copied and ('Losa superior' in ob.name or 'PATIO P2' in ob.name):cols['E_Losa_P1'].objects.link(copied)
for ob in bpy.data.collections['Cubierta'].all_objects:clone_mesh(ob,cols['E_Casa_Cubierta'])

def cube(name,loc,size,mat,col):
    sx,sy,sz=[v/2 for v in size];vs=[(-sx,-sy,-sz),(-sx,-sy,sz),(-sx,sy,-sz),(-sx,sy,sz),(sx,-sy,-sz),(sx,-sy,sz),(sx,sy,-sz),(sx,sy,sz)]
    fs=[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)]
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();me.materials.append(mat);o=bpy.data.objects.new(name,me);cols[col].objects.link(o);o.location=loc;return o

# The high roof over the double-height living room is also shown in the first-floor view.
# This matches the existing right-hand roof slab, shown only above that room.
cube('Losa alta sobre sala - referencia existente',(10.5,2.4,5.91),(7,4.8,.18),ghost,'E_Cubierta_DobleAltura')

routes=[]
def route_group(f,circuit):
    if circuit=='ALIMENTACION':return 'ALIMENTACION'
    if circuit in ['DUC1','DUC2']:return 'DUCHAS'
    if circuit=='C13':return 'LAVADORA'
    if circuit=='R01':return 'RESERVA'
    if circuit in ['C01','C02','C03','C18']:return 'LUCES_P1' if f==1 else 'LUCES_P2'
    return 'TOMAS_P1' if f==1 else 'TOMAS_P2'
def service_for(d):
    if d['tipo'] in ['T','TG','TW'] and d['circuito']!='C13':return 'TOMAS_P1' if d['planta']==1 else 'TOMAS_P2'
    return route_group(d['planta'],d['circuito'])

def route(name,pts,f,circuit):
    # Drops to stacked switches/sockets occupy separate wall axes by service.
    # The final short return preserves the original device coordinates exactly.
    group=route_group(f,circuit)
    point=next((d for d in points if d['id']==name and d['planta']==f),None)
    if point:group=service_for(point)
    if point and len(pts)>1:
        a,b=pts[-2],pts[-1]
        if abs(a[0]-b[0])<1e-5 and abs(a[1]-b[1])<1e-5 and abs(a[2]-b[2])>.1:
            delta={'TOMAS_P1':-.045,'TOMAS_P2':-.045,'LUCES_P1':.045,'LUCES_P2':.045,'DUCHAS':.095,'LAVADORA':-.095,'RESERVA':.145}.get(group,0)
            axis=1 if point['lado'] in ['E','W'] or b[0]<.3 or b[0]>13.6 else 0
            top=list(a);bottom=list(b);top[axis]+=delta;bottom[axis]+=delta
            pts=list(pts[:-1])+[top,bottom,b]
    clean=[]
    for pt in pts:
        q=tuple(round(float(v),4) for v in pt)
        if not clean or Vector(q)!=Vector(clean[-1]):clean.append(q)
    if len(clean)>1:routes.append(dict(id=name,planta=f,circuito=circuit,grupo_color=group,puntos=clean))
def nearest_rect(x,y,r):
    x0,y0,x1,y1=r
    candidates=[(x0,max(y0,min(y1,y))),(x1,max(y0,min(y1,y))),(max(x0,min(x1,x)),y0),(max(x0,min(x1,x)),y1)]
    return min(candidates,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
def around_rect(a,b,r):
    x0,y0,x1,y1=r;w=x1-x0;h=y1-y0;length=2*(w+h)
    def pos(p):
        x,y=p
        if abs(y-y0)<1e-4:return x-x0
        if abs(x-x1)<1e-4:return w+y-y0
        if abs(y-y1)<1e-4:return w+h+x1-x
        return 2*w+h+y1-y
    def loc(t):
        t=t%length
        if t<=w:return (x0+t,y0)
        if t<=w+h:return (x1,y0+t-w)
        if t<=2*w+h:return (x1-(t-w-h),y1)
        return (x0,y1-(t-2*w-h))
    ta,tb=pos(a),pos(b)
    if (tb-ta)%length<=length/2:
        end=ta+(tb-ta)%length;mid=[v for n in [-1,0,1,2] for v in [n*length,n*length+w,n*length+w+h,n*length+2*w+h] if ta+1e-5<v<end-1e-5]
        return [a]+[loc(t)for t in sorted(mid)]+[b]
    return list(reversed(around_rect(b,a,r)))

roomdefs={
 'D01':(1,(.12,1.12,3.38,4.68),(2.18,4.68)),
 'D02':(1,(3.62,1.12,6.80,4.68),(3.75,4.68)),
 'D03':(1,(.12,6.12,3.88,9.88),(3.70,6.12)),
 'D04':(2,(.12,1.62,2.88,4.68),(2.65,4.68)),
 'D05':(2,(3.12,1.62,5.88,4.68),(5.60,4.68)),
 'D06':(2,(.12,6.12,4.38,9.88),(4.15,6.12)),
 'D07':(2,(7.12,6.12,10.38,9.88),(7.25,6.12)),
 'D08':(2,(10.62,5.02,13.88,9.88),(10.62,6.2))}
def roomid(d):
    for rid,(f,r,hub) in roomdefs.items():
        if d['planta']==f and (d['id'].startswith(rid+'-') or d['grupo']==rid):return rid
def raw_hub_for(d):
    rid=roomid(d)
    if rid:return roomdefs[rid][2]
    name=d['ambiente'].lower()
    if any(w in name for w in ['bano','lavamanos','lavadora','espejo','extraccion']):return (6.65,6.25)
    if any(w in name for w in ['cocina','isla','refrigerador','campana']):return (8.15,6.25)
    if 'comedor' in name:return (13.55,6.25)
    if 'sala' in name or 'doble altura' in name:return (13.88,4.65)
    if 'grada' in name or 'azotea' in name:return (6.89,6.25) if d['planta']>1 else (13.88,4.65)
    if 'ducha' in name:return (6.65,6.25)
    if 'pasillo' in name:return (max(.35,min(13.55,d['x'])),5.4)
    if any(w in name for w in ['fachada','jardin','patio','principal','cultivos']):return (6.89,5.4)
    return (13.55,5.4)
def hub_for(d):
    x,y=raw_hub_for(d);g=service_for(d)
    offset={'TOMAS_P1':-.085,'TOMAS_P2':-.085,'LUCES_P1':-.035,'LUCES_P2':-.035,'DUCHAS':.015,'LAVADORA':.065,'RESERVA':.115}.get(g,0)
    return (round(x+offset,4),round(y+offset,4))

def height(d):
    h=d['altura'];return float(h.split('-')[-1]) if isinstance(h,str) else float(h)
def col_for(f):return 'E_Tuberia_P'+str(f) if f<3 else 'E_Tuberia_Azotea'

# Circuit banks run inside the existing slabs: 2.82..3.00 and 5.82..6.00 m.
# One compact bank per floor, with shared geometric paths by SERVICE group.
# Independent electrical circuits remain independent: no phase/neutral splices implied.
# Fill, derating and the actual number/diameters of raceways require calculation.
cajas_paso=[];TRONCAL=1.10
cajas_explicativas=[]
rect_box,ceiling_box=componentes(bpy,cube,material,cols)
lanes={};outlets={};allgroups=sorted({service_for(d)for d in points if d['tipo'] not in ['TAB','MONT']})
route_colors['RESERVA']=route_colors['EQUIPOS']
# Separate horizontal systems vertically as well as laterally. No shared coloured boxes.
# These heights are coordination proposals inside the existing slab, subject to structure.
order=['TOMAS_P1','TOMAS_P2','LUCES_P1','LUCES_P2','DUCHAS','LAVADORA','RESERVA']
def tier(f,group):
    active=[g for g in order if any(d['planta']==f and service_for(d)==g and d['tipo'] not in ['TAB','MONT'] for d in points)]
    return round(3*f-.155+active.index(group)*.027,4)
for i,g in enumerate(allgroups):outlets[g]=PY-.19+i*.052
for f in [1,2]:
    active=sorted({service_for(d) for d in points if d['planta']==f and d['tipo'] not in ['TAB','MONT']})
    for ci,group in enumerate(active):
        if f==1 and group=='TOMAS_P1':continue
        ds=[d for d in points if d['planta']==f and service_for(d)==group and d['tipo'] not in ['TAB','MONT']]
        circ=ds[0]['circuito'];lane=5.10+ci*.050;z=tier(f,group);lanes[(f,group)]=lane
        hubs={hub_for(d)for d in ds}
        minx=min(h[0]for h in hubs)
        yy=outlets[group]
        route(f'Salida tablero {group}',[(PX,yy,2.11),(PX,yy,z),(PX,lane,z),(minx,lane,z)],f,circ)
        for hx,hy in hubs:
            route(f'Derivacion {group} P{f} {hx}-{hy}',[(hx,lane,z),(hx,hy,z)],f,circ)
            cube(f'Caja paso {group} P{f}',(hx,hy,z),(.038,.038,.020),filtered_material(route_colors[group],group,f),col_for(f));cajas_paso.append((hx,hy,z))

walls=json.loads((ROOT/'muros-base-electricidad.json').read_text(encoding='utf-8-sig'))
wall_points=[d for d in points if d['planta']==1 and service_for(d)=='TOMAS_P1' and d['tipo'] not in ['TAB','MONT']]
wall_paths,wall_root,door_passes=wall_routes(walls,wall_points,(PX,PY,PZ),height=TRONCAL)
route('Salida tablero tomas P1 por pared',[(PX,PY,.89),(PX,PY,TRONCAL),(*wall_root,TRONCAL)],1,'C04')

for d in points:
    f=d['planta'];x,y=d['x'],d['y'];t=d['tipo'];z=height(d)+3*(f-1);circ=d['circuito'];cid=col_for(f)
    if t in ['TAB','MONT']:continue
    hx,hy=hub_for(d);group=service_for(d);slab=tier(f,group) if f<3 else 8.91
    rid=roomid(d)
    islight=t in ['L','COL','LINEAL','A','J','EX']
    if f==1 and group=='TOMAS_P1':
        route(d['id'],wall_paths[d['id']],f,circ)
    elif f==3:
        route(d['id'],[(PX,PY,5.91),(PX,9.65,5.91),(7.12,9.65,5.91),(7.12,9.65,z)],3,circ)
    elif rid:
        rect=roomdefs[rid][1]
        if islight:path=[(hx,hy,slab),(x,hy,slab),(x,y,slab),(x,y,z)]
        else:
            anchor=nearest_rect(x,y,rect);edgepath=around_rect(nearest_rect(hx,hy,rect),anchor,rect)
            path=[(hx,hy,slab)]+[(*p,slab)for p in edgepath]+[(x,y,slab),(x,y,z)]
        route(d['id'],path,f,circ)
    elif f==1 and (d['ambiente'] in ['Sala doble altura','Grada P1-P2'] or d['id'].startswith('LSA')):
        if islight:
            route(d['id'],[(hx,hy,slab),(PX-.20,hy,slab),(PX-.20,PY-.20,slab),(PX-.20,PY-.20,5.86),(x,PY-.20,5.86),(x,y,5.86),(x,y,z)],1,circ)
        else:
            # Low circuits along the living room perimeter; no unsupported span across the void.
            ring=(7.15,.11,13.89,4.65);a=nearest_rect(hx,hy,ring);b=nearest_rect(x,y,ring)
            route(d['id'],[(*p,slab)for p in around_rect(a,b,ring)]+[(x,y,slab),(x,y,z)],f,circ)
    elif 'jardin' in d['ambiente'].lower():
        route(d['id'],[(hx,hy,slab),(7.15,hy,slab),(7.15,.89,slab),(7.15,.89,-.14),(x,.89,-.14),(x,y,-.14),(x,y,z)],f,circ)
    elif 'fachada' in d['ambiente'].lower() or 'patio' in d['ambiente'].lower() or d['id'] in ['SF1','LA1','EXT2']:
        # Take exterior branches around the front perimeter before descending on a wall.
        front=1.0 if f==1 and x<7 else 1.5 if f==2 and x<7 else .11
        route(d['id'],[(hx,hy,slab),(6.89,hy,slab),(6.89,front,slab),(x,front,slab),(x,y,slab),(x,y,z)],f,circ)
    else:
        # Rectilinear branches in slab; kitchen, bath and dining drops descend on their wall.
        route(d['id'],[(hx,hy,slab),(x,hy,slab),(x,y,slab),(x,y,z)],f,circ)
    # Keep each endpoint with its own service/floor when the viewer isolates a system.
    existing=set(cols[cid].objects)
    if f==1 and group in ['TOMAS_P1','LUCES_P1'] and (t.startswith('S') or t in ['T','TG','TW']):
        # Device faces follow the closest original wall, including internal partitions.
        candidates=[]
        for wall in walls:
            if wall.get('z')!=0:continue
            a,b=wall['a'],wall['b'];dx,dy=b[0]-a[0],b[1]-a[1]
            q=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
            qx,qy=a[0]+q*dx,a[1]+q*dy;candidates.append(((x-qx)**2+(y-qy)**2,dx,dy,qx,qy))
        _,dx,dy,qx,qy=min(candidates)
        normal=(0,1 if y>=qy else -1)if abs(dx)>abs(dy)else(1 if x>=qx else -1,0)
        cajas_explicativas.append(rect_box(d['id'],(x,y,z),normal,cid,t.startswith('S'),switchmats[f]))
    elif f==1 and group=='LUCES_P1' and t in ['L','COL']:
        box_z=5.86 if d['ambiente'] in ['Sala doble altura','Grada P1-P2'] or d['id'].startswith('LSA') else slab
        cajas_explicativas.append(ceiling_box(d['id'],(x,y,box_z),(x,y,z),cid,t=='COL'))
        cajas_paso.append((x,y,box_z))
    elif t.startswith('S') or t in ['T','TG','TW','R']:
        # Determine wall face; for the few unsupported roof points the support is deliberately separate.
        side=d['lado'] or ('W' if x>13 else 'E' if x<.3 else 'S' if y>9.5 else 'N' if y<1.2 else '')
        size=(.035,.15,.19) if side in ['E','W'] else (.15,.035,.19)
        o=cube(d['id'],(x,y,z),size,switchmats[f] if t.startswith('S') else socketmat,cid);o['punto_id']=d['id'];o['three_way']=t=='S3'
        # A small orange centre identifies a live routing point; no actual energisation implied.
        cube('Centro '+d['id'],(x,y,z),(.04,.04,.04),route_colors[group],cid)
    elif t=='DUCHA':cube(d['id']+' conexion fija',(x,y,z),(.18,.07,.15),route_colors['DUCHAS'],cid)
    elif t=='LINEAL':cube(d['id'],(x,y,z),(.42,.06,.045),lum,cid)
    elif t=='EX':cube(d['id'],(x,y,z),(.18,.06,.18),lum,cid)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.095,location=(x,y,z));ob=bpy.context.object;ob.name=d['id']
        for co in list(ob.users_collection):co.objects.unlink(ob)
        cols[cid].objects.link(ob);ob.scale.z=.38;ob.data.materials.append(lum)
    for ob in set(cols[cid].objects)-existing:
        for i,ma in enumerate(ob.data.materials):ob.data.materials[i]=filtered_material(ma,group,f)

# Cajas de registro: maximo MAX_CURVAS curvas de 90 grados entre cajas y una caja en cada derivacion.
cajas_aparatos=[(d['x'],d['y'],height(d)+3*(d['planta']-1)) for d in points if d['tipo'] not in ['TAB','MONT']]
registros,verif_curvas=calcular_registros([r for r in routes if r['grupo_color']!='ALIMENTACION'],cajas_aparatos+cajas_paso)
regmat=material('REGISTRO',(.80,.80,.76),1,.05)
for i,rg in enumerate(registros):
    f=rg['planta'];g=rg['grupo']
    o=cube(f'Registro {g} P{f} {i:03}',tuple(rg['xyz']),(.10,.10,.06),filtered_material(regmat,g,f),col_for(f));o['motivo']=rg['motivo']
assert verif_curvas['max_curvas_entre_cajas']<=MAX_CURVAS,verif_curvas
print('REGISTROS',verif_curvas,flush=True)
# Supply path is explicit and separate from branch circuits. The pole-side stub
# is a schematic arrival, not a surveyed position or a utility service detail.
# Two distinct ports: arrival at upper face of IG-01, departure at its lower face.
route('Poste a caja principal - llegada referencial',[(16.10,1.48,5.40),(14.26,1.48,5.40),(14.26,1.48,1.725)],1,'ALIMENTACION')
route('Caja principal a tablero - salida inferior',[(14.26,1.48,1.295),(14.26,1.48,1.12),(14.26,PY,1.12),(PX+.11,PY,1.12)],1,'ALIMENTACION')
# Merge collinear conduit intervals to avoid stacks of identical tubes.
segments=defaultdict(list)
for r in routes:
    for a,b in zip(r['puntos'],r['puntos'][1:]):
        axes=[i for i in range(3) if abs(a[i]-b[i])>1e-5]
        if len(axes)!=1:
            # Convert the short fan-out at the distribution bank to orthogonal bends.
            cursor=list(a)
            for axis in axes:
                end=cursor.copy();end[axis]=b[axis];key=(r['planta'],r['grupo_color'],axis,tuple(round(cursor[j],4)for j in range(3)if j!=axis));segments[key].append(sorted([cursor[axis],end[axis]]));cursor=end
        else:
            axis=axes[0];key=(r['planta'],r['grupo_color'],axis,tuple(a[j]for j in range(3)if j!=axis));segments[key].append(sorted([a[axis],b[axis]]))
tube_count=0
for (f,group,axis,fixed),spans in segments.items():
    union=[]
    for lo,hi in sorted(spans):
        if union and lo<=union[-1][1]+.0001:union[-1][1]=max(hi,union[-1][1])
        else:union.append([lo,hi])
    for lo,hi in union:
        if hi-lo<.001:continue
        a=[];b=[];idx=0
        for k in range(3):
            if k==axis:a.append(lo);b.append(hi)
            else:a.append(fixed[idx]);b.append(fixed[idx]);idx+=1
        cu=bpy.data.curves.new('Tubo '+group,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=.014 if group!='ALIMENTACION' else .025;cu.bevel_resolution=2;cu.resolution_u=1;cu.use_fill_caps=True
        spl=cu.splines.new('POLY');spl.points.add(1);spl.points[0].co=(*a,1);spl.points[1].co=(*b,1)
        ob=bpy.data.objects.new(f'Tuberia {group} P{f} {tube_count:04}',cu);cols[col_for(f)].objects.link(ob);cu.materials.append(filtered_material(route_colors[group],group,f));tube_count+=1

def text3d(name,body,loc,size=.055,exterior=False):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.size=size;cu.align_x='CENTER'
    ob=bpy.data.objects.new(name,cu);ob.location=loc;ob.rotation_euler=(math.pi/2,0,math.pi/2 if exterior else -math.pi/2);cols['E_Tuberia_P1'].objects.link(ob);cu.materials.append(white);return ob
cube('TG-01 lateral derecho esquina cercana TV',(PX,PY,PZ),(.22,.76,1.20),panelmat,'E_Tuberia_P1')
cube('TG-01 frente abierto visual',(PX-.122,PY,PZ),(.020,.68,1.10),boxmat,'E_Tuberia_P1')
cube('TG-01 interruptor de cabecera',(PX-.144,PY,1.98),(.027,.48,.105),panelmat,'E_Tuberia_P1')
text3d('TG-01 nombre','TG-01',(PX-.162,PY,2.115),.085)
text3d('Cabecera texto','GENERAL',(PX-.163,PY,1.955),.045)
# Functional groups, not a certified breaker schedule. Each shower stays independent.
breaker_rows=[('T1','TOMAS_P1'),('T2','TOMAS_P2'),('L1','LUCES_P1'),('L2','LUCES_P2'),('D1','DUCHAS'),('D2','DUCHAS'),('LV','LAVADORA')]
for j,(code,group) in enumerate(breaker_rows):
    yy=PY;zz=1.80-j*.115
    cube('Grupo propuesto '+code,(PX-.145,yy,zz),(.028,.48,.080),route_colors[group],'E_Tuberia_P1')
    text3d('Rotulo '+code,code,(PX-.163,yy,zz-.020),.055)
text3d('Rotulo grupos','GRUPOS / PROPUESTA',(PX-.163,PY,.945),.033)
cube('IG-01 caja posterior al contador',(14.26,1.48,1.51),(.22,.36,.43),panelmat,'E_Tuberia_P1')
cube('Palanca interruptor general',(14.39,1.48,1.52),(.04,.14,.18),route_colors['ALIMENTACION'],'E_Tuberia_P1')
text3d('Rotulo IG','IG-01',(14.405,1.48,1.32),.055,True)
text3d('Llegada referencial','DESDE POSTE',(14.405,1.48,3.35),.085,True)
# Meter intentionally excluded: exactly two main enclosures.

# Height annotations belong to the explanatory layer, not the electrical conduit.
dim=filtered_material(material('E06_Cota altura',(.08,.11,.12)),'COTAS',1)
cube('Cota toma a solero',(13.62,1.95,.775),(.003,.003,.65),dim,'E_Tuberia_P1')
for zz,body in [(.45,'0.45 m'),(1.10,'~1.10 m')]:
    cube('Marca cota '+body,(13.62,1.95,zz),(.003,.08,.003),dim,'E_Tuberia_P1')
    ob=text3d('Altura '+body,body,(13.61,2.14,zz+.015),.065)
    ob.data.materials.clear();ob.data.materials.append(dim)

# Indicative band at the user's approximate solero elevation. It is not a beam design.
solero=material('E06_Franja solero',(.64,.43,.12),.22)
for wall in walls:
    if wall.get('z')!=0 or wall.get('h',0)<TRONCAL:continue
    a,b=wall['a'],wall['b'];length=math.dist(a,b);dx,dy=(b[0]-a[0])/length,(b[1]-a[1])/length
    cuts=[0,length]
    openings=[(max(0,o[0]),min(length,o[0]+o[1]))for o in wall.get('openings',[])if o[2]<TRONCAL<o[2]+o[3]]
    for lo,hi in openings:cuts.extend([lo,hi])
    for lo,hi in zip(sorted(set(cuts)),sorted(set(cuts))[1:]):
        if hi-lo<.01 or any(x<=(lo+hi)/2<=y for x,y in openings):continue
        loc=(a[0]+dx*(lo+hi)/2,a[1]+dy*(lo+hi)/2,TRONCAL)
        size=(hi-lo,.08,.06)if dx else(.08,hi-lo,.06)
        cube('Referencia eje solero 1.10m '+wall['name'],loc,size,filtered_material(solero,'SOLERO',1),'E_Tuberia_P1')

# Only the first-floor explanatory view is updated. E05 files for other levels stay intact.
allowed={'TOMAS_P1','LUCES_P1','ALIMENTACION','SOLERO','COTAS'}
detail=bpy.data.collections.new('E_Primer_nivel_E06');cols['E_Primer_nivel_E06']=detail
for ob in cols['E_Tuberia_P1'].objects:
    groups={ma.name.split('__')[1]for ma in ob.data.materials if ma and ma.name.startswith('FILTRO__')}if hasattr(ob.data,'materials')else set()
    if not groups or groups<=allowed:detail.objects.link(ob)

world=bpy.data.worlds.new('Electricidad fondo');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.84,.85,1);world.node_tree.nodes['Background'].inputs[1].default_value=.7
specs=[
 dict(id='electricidad-primera',scene='E01_Primera_planta',file='electricidad-primera.glb',title='Primer nivel · Tomas, apagadores y luces',description='Solero a 1.10 m, bajadas y cajas visibles',collections=['E_Casa_P1','E_Losa_P1','E_Cubierta_DobleAltura','E_Primer_nivel_E06']),
 dict(id='electricidad-dos-plantas',scene='E02_Primera_y_segunda',file='electricidad-dos-plantas.glb',title='Electricidad · Primera y segunda',description='Ambos niveles, losas y montante desde el tablero',collections=['E_Casa_P1','E_Casa_P2','E_Casa_Cubierta','E_Tuberia_P1','E_Tuberia_P2']),
 dict(id='electricidad-completo',scene='E03_Completo',file='electricidad-completo.glb',title='Electricidad · Plano completo',description='Casa y terraza transparentes, con llegada a azotea',collections=['E_Casa_P1','E_Casa_P2','E_Casa_Cubierta','E_Tuberia_P1','E_Tuberia_P2','E_Tuberia_Azotea'])]
specs=specs[:1]
scenes=[]
for spec in specs:
    s=bpy.data.scenes.new(spec['scene']);s.world=world;s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS'
    for col in spec['collections']:s.collection.children.link(cols[col])
    s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.transparent_max_bounces=32
    s.render.resolution_x=1400;s.render.resolution_y=1050;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
    camera=bpy.data.cameras.new(spec['scene']);cam=bpy.data.objects.new('Camara '+spec['scene'],camera);s.collection.objects.link(cam)
    cam.location=(24,-22,23);cam.rotation_euler=(Vector((7,5,2.7))-cam.location).to_track_quat('-Z','Y').to_euler();camera.type='ORTHO';camera.ortho_scale=21;s.camera=cam
    s.render.filepath=str(ROOT/(spec['id']+'.png'));scenes.append(s)
notes=bpy.data.texts.new('LEEME ELECTRICIDAD');notes.write('Revision E06. Solo primer nivel: tomacorrientes, apagadores e iluminacion. Solero intermedio aproximado a 1.10 m segun usuario; bajadas a tomas generales 0.45 m, cajas rectangulares y octogonales de plafonera. Franja grafica no dimensiona el elemento estructural; prever pasos solo con coordinacion estructural, sin definir cortes en armaduras. Referencia anterior E05: Tomas de uso general a 0.45 m del piso (exteriores 0.50; cocina sobre encimera 1.15). Troncal de tomas P1 a 1.10 m por muros originales, entrando a cada caja; bajo antepechos de 0.40 pasa a 0.32 m. Cajas de registro: maximo 3 curvas de 90 grados entre cajas y caja en cada derivacion. Cruces inevitables de puertas por piso a -0.10 m representativo, pendiente de coordinacion en obra. Iluminacion por losa. Alimentacion poste referencial a entrada superior de IG-01, salida inferior a tablero por separado. Contador de distribuidora omitido. Solo caja IG-01 posterior al contador y tablero TG-01 en lateral derecho junto esquina y TV. Web con filtros por servicio y planta y recorrido interior. Grupos T1/T2 tomas por planta; L1/L2 luces por planta; D1 y D2 duchas independientes; LV lavadora independiente. Son grupos funcionales, no cantidad definitiva de interruptores. Refrigerador y microondas dentro del filtro de tomas; no se asume tension ni consumo de lavadora sin placa. Rutas separadas por altura; diametros visuales sujetos a coordinacion estructural y calculo. Protecciones, suministro y calibres pendientes. Originales conservados. Colores solo de visualizacion, no de conductores.\n')
bpy.context.preferences.filepaths.save_version=0
bpy.context.window.scene=scenes[0];bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'electricidad-primer-nivel.blend'),compress=True)

def export(s,spec):
    bpy.context.window.scene=s;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();batches={}
    for ob in list(s.objects):
        if ob.type not in {'MESH','CURVE','FONT'}:continue
        ev=ob.evaluated_get(dg);mesh=ev.to_mesh();matrix=ob.matrix_world
        maps={}
        for face in mesh.polygons:
            ma=mesh.materials[face.material_index] if len(mesh.materials)>face.material_index else ghost
            bat=batches.setdefault(ma.name,{'v':[],'f':[],'mat':ma});idxmap=maps.setdefault(ma.name,{})
            fi=[]
            for idx in face.vertices:
                if idx not in idxmap:idxmap[idx]=len(bat['v']);bat['v'].append(tuple(matrix@mesh.vertices[idx].co))
                fi.append(idxmap[idx])
            bat['f'].append(fi)
        ev.to_mesh_clear()
    web=bpy.data.scenes.new('WEB '+spec['id'])
    for name,b in batches.items():
        me=bpy.data.meshes.new(name);me.from_pydata(b['v'],[],b['f']);me.update();me.materials.append(b['mat']);o=bpy.data.objects.new(name,me);web.collection.objects.link(o)
        for fa in me.polygons:fa.use_smooth=name=='TUBERIA_NARANJA'
    bpy.context.window.scene=web;bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(ROOT/spec['file']),export_format='GLB',export_materials='EXPORT',export_animations=False,export_cameras=False,export_lights=False,use_active_scene=True,export_yup=True)
    bpy.context.window.scene=s;bpy.data.scenes.remove(web)
    print('ELECTRICIDAD_EXPORT',spec['file'],(ROOT/spec['file']).stat().st_size,flush=True)
for s,spec in zip(scenes,specs):export(s,spec)
revision=hashlib.sha256(b''.join((ROOT/n).read_bytes()for n in ['puntos-electricos.json','crear_electricidad_3d.py','rutas_paredes.py','cajas_registro.py','componentes_electricos.py','muros-base-electricidad.json'])).hexdigest()[:12]
manifest=json.loads((ROOT/'modelos.json').read_text(encoding='utf-8-sig')) if (ROOT/'modelos.json').exists() else None
first={**{k:v for k,v in specs[0].items()if k not in ['scene','collections']},'bytes':(ROOT/specs[0]['file']).stat().st_size,'version':revision,'category':'electricidad','source':'electricidad-primer-nivel.blend'}
manifest['electricalModels']=[first]+[m for m in manifest['electricalModels']if m['id']!=first['id']]
manifest['electricalUpdatedAt']=datetime.now(timezone.utc).isoformat();manifest['electricalVersion']=revision
(ROOT/'modelos.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'rutas-electricas.json').write_text(json.dumps({'alcance_E06':'Solo primer nivel; tubo dentro del solero a cota aproximada del usuario, sujeto a coordinacion estructural','cajas_aparatos_E06':cajas_explicativas,'estado':'RUTAS PROPUESTAS PARA COORDINACION - NO EJECUTIVO','tablero_m':[PX,PY,PZ],'caja_posterior_contador_m':[14.26,1.48,1.51],'contador_representado':False,'franja_pasillo_m':{'P1':sorted(set(v for (f,g),v in lanes.items()if f==1)),'P2':sorted(set(v for (f,g),v in lanes.items()if f==2))},'cajas_registro':{'criterio':f'Maximo {MAX_CURVAS} curvas de 90 grados (270) entre cajas; caja en cada derivacion; ninguna bajo el piso','verificacion':verif_curvas,'lista':registros},'tomas_P1':{'altura_troncal_m':TRONCAL,'cruce_puerta_z_m':-.10,'puntos':len(wall_points),'recorrido_unico_modelado_m':unique_length(routes,'TOMAS_P1'),'altura_tomas_generales_m':.45,'criterio':'Muros originales; puerta por piso, alturas especiales mediante subida local; metraje grafico, no presupuesto'},'losa_z_m':[2.91,5.91],'grosor_tubo':'Solo visual; diametro, ocupacion y agrupamiento pendientes de calculo; los circuitos no se conectan entre si','rutas':routes},ensure_ascii=False,indent=2),encoding='utf-8')
assert max(v for (f,g),v in lanes.items()if f==1)-min(v for (f,g),v in lanes.items()if f==1)<=.25
assert before=={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in original_names},'Se modifico un modelo original'
print('VALIDADO_ORIGINALES_INTACTOS',len(points),'puntos',tube_count,'tramos',len(routes),'rutas',flush=True)
