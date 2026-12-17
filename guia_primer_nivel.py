"""Láminas vectoriales de referencia del primer nivel, revisión E06."""
from pathlib import Path
import json,math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.colors import HexColor,white
from reportlab.lib.utils import simpleSplit

p=Path(__file__).resolve().parent
data=json.loads((p/'rutas-electricas.json').read_text(encoding='utf-8'))
points=json.loads((p/'puntos-electricos.json').read_text(encoding='utf-8-sig'))['puntos']
walls=json.loads((p/'muros-base-electricidad.json').read_text(encoding='utf-8-sig'))
W,H=landscape(A3);c=canvas.Canvas(str(p/'electricidad-primer-nivel.pdf'),pagesize=(W,H))
INK='#243a34';BLUE='#245bcc';ORANGE='#db6219';GRAY='#68746f';GREEN='#268522'
def txt(x,y,s,size=10,color=INK,bold=False,align='left'):
    c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold'if bold else'Helvetica',size)
    getattr(c,{'left':'drawString','right':'drawRightString','center':'drawCentredString'}[align])(x,y,s)
def paragraph(x,y,s,width,size=10,color=INK):
    for line in simpleSplit(s,'Helvetica',size,width):txt(x,y,line,size,color);y-=size*1.5
    return y
def header(number,title,subtitle):
    txt(45,H-40,'PLANOS JUAN ISAÍAS',13,bold=True)
    txt(45,H-75,title,24,bold=True)
    txt(45,H-97,subtitle,10,GRAY)
    txt(W-45,H-43,'E06 / '+number,16,BLUE,True,'right')
    c.setStrokeColor(HexColor('#d5dfd9'));c.line(45,53,W-45,53)
    txt(45,37,'17 diciembre 2026 · Primer nivel · Arquitectura original conservada',9,GRAY)
    txt(W-45,37,'REFERENCIA DE COORDINACIÓN',9,ORANGE,True,'right')
def plan_base():
    S=49;OX=60;OY=113
    def xy(x,y):return OX+x*S,OY+y*S
    c.setFillColor(HexColor('#f7f8f5'));c.rect(*xy(0,0),14*S,10*S,stroke=0,fill=1)
    c.setStrokeColor(HexColor('#dde5df'));c.setLineWidth(.3)
    for x in range(15):c.line(*xy(x,0),*xy(x,10))
    for y in range(11):c.line(*xy(0,y),*xy(14,y))
    for wall in walls:
        if wall.get('z')!=0:continue
        a,b=wall['a'],wall['b'];L=math.dist(a,b);dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
        openings=[(max(0,o[0]),min(L,o[0]+o[1]))for o in wall.get('openings',[])]
        cuts=sorted(set([0,L]+[v for pair in openings for v in pair]))
        for lo,hi in zip(cuts,cuts[1:]):
            if any(x<(lo+hi)/2<y for x,y in openings):continue
            c.setStrokeColor(HexColor(INK));c.setLineWidth(2.1)
            c.line(*xy(a[0]+dx*lo,a[1]+dy*lo),*xy(a[0]+dx*hi,a[1]+dy*hi))
        for o in wall.get('openings',[]):
            if o[4]!='V':continue
            c.setStrokeColor(HexColor('#90b4bb'));c.setLineWidth(.8)
            c.line(*xy(a[0]+dx*o[0],a[1]+dy*o[0]),*xy(a[0]+dx*(o[0]+o[1]),a[1]+dy*(o[0]+o[1])))
    for x,y,name in [(1.65,3.55,'DORMITORIO'),(5.15,3.55,'DORMITORIO'),(2,8.8,'DORMITORIO'),(5.4,8.8,'BAÑO / LAVADO'),(8.7,9.3,'COCINA'),(12.2,8.9,'COMEDOR'),(11,3.7,'SALA DOBLE ALTURA'),(3.2,5.2,'PASILLO'),(3.4,.35,'JARDÍN')]:
        txt(*xy(x,y),name,8,'#8c9691',False,'center')
    c.setLineWidth(.6);c.setStrokeColor(HexColor(GRAY));c.line(*xy(0,-.5),*xy(14,-.5));c.line(*xy(-.5,0),*xy(-.5,10))
    txt(*xy(7,-.85),'14.00 m',11,INK,True,'center')
    c.saveState();c.translate(*xy(-.78,5));c.rotate(90);txt(0,0,'10.00 m',11,INK,True,'center');c.restoreState()
    return xy,S
def routes(group,xy):
    c.setStrokeColor(HexColor(BLUE if group=='TOMAS_P1'else ORANGE));c.setLineWidth(1.25)
    seen=set()
    for r in data['rutas']:
        if r['planta']!=1 or r['grupo_color']!=group:continue
        for a,b in zip(r['puntos'],r['puntos'][1:]):
            key=tuple(sorted([tuple(a[:2]),tuple(b[:2])]))
            if key in seen or key[0]==key[1]:continue
            seen.add(key);c.line(*xy(*a[:2]),*xy(*b[:2]))
def labels(d,xy,color):
    x,y=xy(d['x'],d['y']);side=d.get('lado','')
    ox,oy,align=(6,4,'left')if side=='E'else(-6,4,'right')if side=='W'else(0,-10,'center')if side=='S'else(0,7,'center')
    txt(x+ox,y+oy,d['id'],5.7,color,False,align)
def sidebar(title,items):
    x=805;y=H-168
    txt(x,y,title,16,bold=True);y-=35
    for h,body in items:
        txt(x,y,h,11,BLUE,True);y-=20
        y=paragraph(x,y,body,W-x-48,10);y-=24
    return x,y

header('01','Tomacorrientes · recorrido por el solero','Planta del primer nivel. Las cotas verticales se explican en la lámina 03.')
xy,S=plan_base();routes('TOMAS_P1',xy)
for d in points:
    if d['planta']!=1 or d['tipo']not in ['T','TG','TW']or d['circuito']=='C13':continue
    x,y=xy(d['x'],d['y']);c.setFillColor(white);c.setStrokeColor(HexColor(BLUE));c.rect(x-2.5,y-3.8,5,7.6,fill=1,stroke=1);labels(d,xy,BLUE)
for rg in data['cajas_registro']['lista']:
    if rg['planta']==1 and rg['grupo']=='TOMAS_P1':
        x,y=xy(*rg['xyz'][:2]);c.setFillColor(HexColor('#777f7c'));c.rect(x-2,y-2,4,4,stroke=0,fill=1)
sidebar('Cómo leer el recorrido',[
 ('1 · Solero intermedio','La tubería principal se representa sobre el eje aproximado del solero a 1.10 m, según la altura indicada por el usuario. La franja no define la sección del elemento estructural.'),
 ('2 · Bajadas a las tomas','De la troncal salen ramales a las cajas de tomacorriente. Las tomas generales siguen a 0.45 m; se conservan las alturas especiales de TV, encimera y demás equipos.'),
 ('3 · Puertas y ventanas','Los vanos conservan sus medidas originales. Se muestran desvíos de coordinación bajo antepechos o por piso, sin atravesar libremente las aberturas.'),
 ('Cajas de registro','Los cuadrados grises señalan registros de derivación y jalado. Las cajas de los aparatos también forman parte del recorrido accesible.'),
 ('Validación en obra','Coordinar pasos y tuberías en el solero con el responsable de estructura antes de ejecutar. No se definen perforaciones, cortes de acero, conductores ni protecciones.')])
c.showPage()
header('02','Iluminación y apagadores · cajas de techo','Cajas octogonales para plafoneras, derivaciones de techo y bajadas a los controles.')
xy,S=plan_base();routes('LUCES_P1',xy)
for d in points:
    if d['planta']!=1 or d['circuito']not in ['C01','C03','C18']or d['tipo']in ['T','TG','TW']:continue
    x,y=xy(d['x'],d['y']);c.setFillColor(white)
    if d['tipo'].startswith('S'):
        c.setStrokeColor(HexColor(GREEN));c.rect(x-2.5,y-3.8,5,7.6,stroke=1,fill=1);labels(d,xy,GREEN)
    else:
        c.setStrokeColor(HexColor(ORANGE));r=4.2;path=c.beginPath()
        for j in range(8):
            q=(x+r*math.cos(j*math.pi/4),y+r*math.sin(j*math.pi/4));path.moveTo(*q)if j==0 else path.lineTo(*q)
        path.close();c.drawPath(path,stroke=1,fill=1);labels(d,xy,ORANGE)
for rg in data['cajas_registro']['lista']:
    if rg['planta']==1 and rg['grupo']=='LUCES_P1':
        x,y=xy(*rg['xyz'][:2]);c.setFillColor(HexColor('#777f7c'));c.rect(x-2,y-2,4,4,stroke=0,fill=1)
sidebar('Techo, cajas y controles',[
 ('Naranja · iluminación','Recorridos de tubería por la losa. La proyección en planta permite seguir las conexiones; en el modelo 3D se ven la altura y las bajadas.'),
 ('Caja octogonal','Cada punto de plafonera L y el punto colgante LS1 disponen de caja de techo representada. Las luminarias lineales, apliques y jardín conservan su disposición específica.'),
 ('Verde · apagadores P1','Cajas rectangulares de control. Se mantienen los mecanismos three-way de dormitorio y grada del anteproyecto, con su ubicación y altura anteriores.'),
 ('Sala a doble altura','La alimentación de techo de la sala y la grada se referencia a la cubierta alta existente; no se agrega una losa sobre el vacío.'),
 ('Alcance','Esta revisión muestra solo el primer nivel. No contiene un esquema de conexión de bornes ni valida los calibres o amperajes de los circuitos.')])
c.showPage()
header('03','Detalles de cajas y bajadas','Alturas medidas desde el piso terminado. Esquema explicativo; no es un detalle de armado del solero.')
X=105;Y=140;K=160
c.setFillColor(HexColor('#edf0ec'));c.rect(X,Y,100,3*K,fill=1,stroke=0)
c.setStrokeColor(HexColor(INK));c.setLineWidth(1);c.line(65,Y,580,Y)
txt(65,Y-20,'PISO TERMINADO · 0.00 m',10,GRAY,True)
sol=Y+1.1*K;take=Y+.45*K;roof=Y+2.872*K
c.setFillColor(HexColor('#eadfc7'));c.rect(75,sol-10,450,20,fill=1,stroke=0)
c.setStrokeColor(HexColor(BLUE));c.setLineWidth(4);c.line(65,sol,525,sol);c.line(260,sol,260,take+14)
c.setFillColor(HexColor('#626d69'));c.rect(245,take-14,30,28,fill=1,stroke=0);c.setFillColor(white);c.rect(251,take-10,18,20,fill=1,stroke=0)
txt(300,take,'Caja de toma · 0.45 m',12,BLUE,True)
txt(300,sol+23,'Eje solero aprox. 1.10 m',12,BLUE,True)
c.setStrokeColor(HexColor(ORANGE));c.line(65,roof,525,roof);c.line(175,roof,175,sol+14)
c.setFillColor(HexColor('#68736f'));c.rect(160,sol-1,30,28,fill=1,stroke=0)
c.setFillColor(HexColor(GREEN));c.rect(169,sol+3,12,18,fill=1,stroke=0)
c.setFillColor(HexColor('#68736f'));c.circle(395,roof,12,fill=1,stroke=0);c.setFillColor(white);c.circle(395,roof-27,11,fill=1,stroke=0)
txt(220,roof+30,'Caja octogonal en el techo',12,ORANGE,True)
txt(220,sol+65,'Bajada al apagador',11,GREEN,True)
for x,z,label in [(555,.45,'0.45 m'),(595,1.1,'aprox. 1.10 m')]:
    c.setStrokeColor(HexColor(GRAY));c.setLineWidth(.7);c.line(x,Y,x,Y+z*K)
    for zz in [Y,Y+z*K]:c.line(x-5,zz,x+5,zz)
    c.saveState();c.translate(x+12,Y+z*K/2);c.rotate(90);txt(0,0,label,10,GRAY,False,'center');c.restoreState()
paragraph(65,95,'Las tomas altas conservan su altura particular. La ruta se adapta a los vanos; la integración de tubos en la estructura debe validarse antes de construir.',565,9,GRAY)
for filename,title,y in [('bajada.png','Caja de tomacorriente y bajada',414),('plafonera.png','Caja octogonal y plafonera',100)]:
    img=p/'_review_E06'/filename
    txt(765,y+285,title,12,bold=True)
    if img.exists():c.drawImage(str(img),765,y,width=375,height=281,mask='auto')
c.showPage();c.save()
print('PDF_E06_LISTO',p/'electricidad-primer-nivel.pdf')
