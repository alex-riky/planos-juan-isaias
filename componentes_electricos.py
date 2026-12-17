"""Piezas explicativas: cajas de aparato y cajas octogonales de plafonera.
Geometría de lectura visual, sin especificación comercial ni cableado de bornes.
"""
import math

def componentes(bpy,cube,material,cols):
    gray=material('E06_Caja gris',(.28,.31,.32))
    dark=material('E06_Interior y ranuras',(.035,.045,.05))
    ivory=material('E06_Placa y plafon',(.9,.91,.86))
    metal=material('E06_Tornillos',(.48,.51,.50))

    def cylinder(name,loc,r,depth,ma,col,n=24,inner=None):
        verts=[]
        radii=[r] if inner is None else [r,inner]
        for radius in radii:
            for z in [-depth/2,depth/2]:
                verts += [(loc[0]+radius*math.cos(2*math.pi*i/n),loc[1]+radius*math.sin(2*math.pi*i/n),loc[2]+z)for i in range(n)]
        faces=[]
        for i in range(n):
            j=(i+1)%n;faces.append((i,j,n+j,n+i))
            if inner is not None:
                faces.extend([(2*n+j,2*n+i,3*n+i,3*n+j),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j)])
        if inner is None:faces.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();me.materials.append(ma)
        ob=bpy.data.objects.new(name,me);cols[col].objects.link(ob);return ob

    def rect_box(name,xyz,normal,col,is_switch=False,switch_material=None):
        nx,ny=normal;ux,uy=ny,-nx;x,y,z=xyz
        def part(label,u,v,n,su,sv,sn,ma):
            loc=(x+ux*u+nx*n,y+uy*u+ny*n,z+v)
            size=(sn,su,sv)if nx else(su,sn,sv)
            return cube(name+' '+label,loc,size,ma,col)
        part('fondo',0,0,-.027,.12,.20,.009,gray)
        part('interior',0,0,-.019,.10,.18,.006,dark)
        for u in [-.057,.057]:part('lateral',u,0,0,.012,.20,.06,gray)
        for v in [-.094,.094]:part('borde',0,v,0,.102,.012,.06,gray)
        part('placa',0,0,.008,.086,.15,.015,ivory)
        for v in [-.082,.082]:part('tornillo',0,v,.032,.012,.012,.008,metal)
        if is_switch:
            part('tecla',0,0,.025,.038,.066,.021,switch_material or ivory)
        else:
            for v in [-.037,.037]:
                for u in [-.017,.017]:part('ranura',u,v+.008,.019,.006,.020,.004,dark)
                part('tierra',0,v-.018,.019,.008,.008,.004,dark)
        return {'id':name,'tipo':'caja de apagador'if is_switch else'caja de tomacorriente','xyz':list(xyz)}

    def ceiling_box(name,xyz,fixture,col,pendant=False):
        x,y,z=xyz
        cylinder(name+' caja octogonal',(x,y,z),.095,.07,gray,col,n=8,inner=.079)
        cylinder(name+' fondo caja',(x,y,z-.032),.08,.008,dark,col,n=8)
        if not pendant:
            fx,fy,fz=fixture
            cylinder(name+' plafon',(fx,fy,fz+.025),.105,.035,ivory,col)
            cylinder(name+' portalampara',(fx,fy,fz-.01),.033,.045,ivory,col)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.05,location=(fx,fy,fz-.055))
            ob=bpy.context.object;ob.name=name+' bombilla'
            for collection in list(ob.users_collection):collection.objects.unlink(ob)
            cols[col].objects.link(ob);ob.data.materials.append(ivory)
        return {'id':name,'tipo':'caja octogonal de plafonera','xyz':list(xyz),'luminaria_xyz':list(fixture)}
    return rect_box,ceiling_box
