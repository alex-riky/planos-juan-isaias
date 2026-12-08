"""Recorridos de coordinación a altura de tomas sobre los muros originales.
Sin dependencias de Blender. No calcula cables ni capacidad de conductos.
"""
from collections import defaultdict
import heapq, math

def wall_routes(walls, points, panel, height=.35):
    walls=[w for w in walls if w.get('z')==0 and w.get('h',0)>=height]
    def key(p):return tuple(round(v,5) for v in p)
    def projection(p,w):
        a,b=w['a'],w['b'];dx,dy=b[0]-a[0],b[1]-a[1]
        t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
        return key((a[0]+t*dx,a[1]+t*dy))
    def near(p):return min((math.dist(p,projection(p,w)),i,projection(p,w))for i,w in enumerate(walls))[1:]
    cuts=[{key(w['a']),key(w['b'])}for w in walls]
    for i,w in enumerate(walls):
        for j,v in enumerate(walls[:i]):
            for q in [*cuts[i],*cuts[j]]:
                if math.dist(q,projection(q,w))<1e-5 and math.dist(q,projection(q,v))<1e-5:
                    cuts[i].add(q);cuts[j].add(q)
            if w['a'][0]==w['b'][0] and v['a'][1]==v['b'][1]:q=(w['a'][0],v['a'][1])
            elif w['a'][1]==w['b'][1] and v['a'][0]==v['b'][0]:q=(v['a'][0],w['a'][1])
            else:continue
            if math.dist(q,projection(q,w))<1e-5 and math.dist(q,projection(q,v))<1e-5:cuts[i].add(key(q));cuts[j].add(key(q))
    rootwall,root=near(panel[:2]);cuts[rootwall].add(root)
    anchors={}
    for d in points:
        wi,q=near((d['x'],d['y']));cuts[wi].add(q);anchors[d['id']]=q
    graph=defaultdict(list);door_spans=[]
    for i,w in enumerate(walls):
        a,b=w['a'],w['b'];length=math.dist(a,b);direction=((b[0]-a[0])/length,(b[1]-a[1])/length)
        # Puertas: cruce bajo piso a -0.10 m. Ventanas con antepecho bajo: pasar 0.08 m bajo el antepecho.
        doors=[(max(0,o[0]-.07),min(length,o[0]+o[1]+.07),-.10 if o[2]<.05 else round(o[2]-.08,3))for o in w.get('openings',[])if o[2]<height and o[2]+o[3]>height]
        def at(t):return key((a[0]+direction[0]*t,a[1]+direction[1]*t))
        for lo,hi,_ in doors:cuts[i].update([at(lo),at(hi)])
        ordered=sorted(cuts[i],key=lambda q:math.dist(a,q))
        for u,v in zip(ordered,ordered[1:]):
            middle=(math.dist(a,u)+math.dist(a,v))/2
            low=next((z for lo,hi,z in doors if lo-1e-5<middle<hi+1e-5),None);doorway=low is not None
            xyz=[(*u,height),(*v,height)] if not doorway else [(*u,height),(*u,low),(*v,low),(*v,height)]
            cost=sum(math.dist(x,y) for x,y in zip(xyz,xyz[1:]));graph[u].append((v,cost,xyz));graph[v].append((u,cost,list(reversed(xyz))))
            if doorway:door_spans.append(xyz)
    distances={root:0};previous={};queue=[(0,root)]
    while queue:
        cost,u=heapq.heappop(queue)
        if cost>distances[u]+1e-8:continue
        for v,weight,xyz in graph[u]:
            candidate=cost+weight
            if candidate<distances.get(v,float('inf'))-1e-8:
                distances[v]=candidate;previous[v]=(u,xyz);heapq.heappush(queue,(candidate,v))
    result={}
    for d in points:
        end=anchors[d['id']];assert end in distances,('Muro desconectado',d['id'],end)
        chains=[];cursor=end
        while cursor!=root:
            cursor,xyz=previous[cursor];chains.append(xyz)
        path=[(*root,height)]
        for chain in reversed(chains):path.extend(chain[1:])
        x,y=d['x'],d['y'];h=float(str(d['altura']).split('-')[-1]);q=end
        # A short local connection to the wall face preserves the actual outlet location.
        if math.dist(q,(x,y))>.30:
            path.extend([(*q,-.10),(x,q[1],-.10),(x,y,-.10),(x,y,h)])
        else:path.extend([(x,q[1],height),(x,y,height),(x,y,h)])
        result[d['id']]=path
    return result,root,door_spans

def unique_length(routes,group):
    spans=defaultdict(list)
    for r in routes:
        if r['grupo_color']!=group:continue
        for a,b in zip(r['puntos'],r['puntos'][1:]):
            cursor=list(a)
            for axis in range(3):
                if abs(cursor[axis]-b[axis])<1e-5:continue
                end=cursor.copy();end[axis]=b[axis]
                k=(axis,tuple(round(cursor[j],4)for j in range(3)if j!=axis))
                spans[k].append(sorted([cursor[axis],end[axis]]));cursor=end
    total=0
    for intervals in spans.values():
        union=[]
        for lo,hi in sorted(intervals):
            if union and lo<=union[-1][1]+1e-5:union[-1][1]=max(hi,union[-1][1])
            else:union.append([lo,hi])
        total+=sum(hi-lo for lo,hi in union)
    return round(total,2)
