const $ = (selector) => document.querySelector(selector);
const viewer = $('#house-viewer');
const loading = $('#loading-panel');
const errorPanel = $('#error-panel');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let manifest;
let currentModel;
let switchToken = 0;
let loadTimeout;
let zoomReady = false;
let section = 'casa';
const lastSelection = {};
const allModels = () => [...(manifest?.models || []), ...(manifest?.electricalModels || [])];
const sectionModels = () => section === 'electricidad' ? (manifest.electricalModels || []).filter(m=>m.id==='electricidad-primera') : manifest.models;
const views = { iso: '-35deg 55deg 26m', front: '0deg 80deg 26m', top: '0deg 0deg 27m' };
const assetURL = (file, version = currentModel?.version || manifest.version) => file + '?v=' + encodeURIComponent(version);
function setHouseOpacity() {
  if (currentModel?.category !== 'electricidad' || !viewer.model) return;
  const alpha = Number($('#house-opacity').value) / 100;
  for (const material of viewer.model.materials) {
    if (!material.name.startsWith('CASA_TRANSPARENTE')) continue;
    material.setAlphaMode(alpha === 1 ? 'OPAQUE' : 'BLEND');
    material.pbrMetallicRoughness.setBaseColorFactor([.45, .56, .59, alpha]);
  }
  $('#opacity-value').textContent = alpha === 0 ? 'Casa oculta' : alpha === 1 ? 'Paredes opacas · 100%' : Math.round(alpha * 100) + '% visible';
  $('#pipes-only').textContent = alpha === 0 ? 'Mostrar casa' : 'Ocultar casa';
}
function showSection(name, selected) {
  section = name;
  document.querySelectorAll('[data-section]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.section === name)));
  $('#electrical-info').hidden = name !== 'electricidad';
  $('#panel-view').hidden = name !== 'electricidad';
  document.querySelectorAll('[data-electric-detail]').forEach(b=>b.hidden=name!=='electricidad');
  $('#section-title').textContent = name === 'electricidad' ? 'PRIMER NIVEL · ELECTRICIDAD' : '01 — ELIGE UNA ETAPA';
  $('#stage-list').replaceChildren();
  const items = sectionModels();
  $('#stage-count').textContent = items.length + (items.length===1 ? ' modelo' : ' modelos');
  for (const [index, model] of items.entries()) {
    const button = document.createElement('button');
    button.className = 'stage-card'; button.type = 'button'; button.dataset.model = model.id; button.setAttribute('aria-pressed', 'false');
    const content = document.createElement('span');
    const number = document.createElement('span'); number.className = 'stage-number'; number.textContent = String(index + 1).padStart(2, '0');
    const title = document.createElement('strong'); title.textContent = model.title;
    const description = document.createElement('span'); description.className = 'stage-description'; description.textContent = model.description;
    content.append(number, title, description); button.append(content);
    button.addEventListener('click', () => selectModel(model));
    $('#stage-list').append(button);
  }
  const target = (selected && items.find(m=>m.id===selected.id)) || items.find(m => m.id === lastSelection[name]) || items[0];
  if (target) return selectModel(target);
}
document.querySelectorAll('[data-section]').forEach(button => button.addEventListener('click', () => {
  if (manifest && section !== button.dataset.section) showSection(button.dataset.section);
}));
$('#house-opacity').addEventListener('input', setHouseOpacity);
$('#pipes-only').addEventListener('click', () => {
  const hidden = Number($('#house-opacity').value) === 0;
  $('#house-opacity').value = hidden ? '22' : '0';
  $('#pipes-only').textContent = hidden ? 'Ocultar casa' : 'Mostrar casa';
  setHouseOpacity();
});
function announce(text) { $('#announcement').textContent = text; }
function stopRotation() {
  viewer.autoRotate = false;
  $('#rotate-button').setAttribute('aria-pressed', 'false');
  $('#rotate-button span').textContent = 'Recorrer 360°';
}
function setView(name = 'iso') {
  if (!zoomReady) return;
  stopTour();
  stopRotation();
  viewer.cameraTarget = 'auto auto auto';
  viewer.cameraOrbit = views[name] || views.iso;
  viewer.fieldOfView = '32deg';
  if (name === 'panel' && section === 'electricidad') {
    viewer.cameraTarget = '13.9m 1.65m -0.9m';
    viewer.cameraOrbit = '-70deg 80deg 4.5m';
    viewer.fieldOfView = '40deg';
  }
  if(name==='bajada' && section==='electricidad') {
    viewer.cameraTarget='13.85m .95m -1.6m';viewer.cameraOrbit='-90deg 80deg 2.0m';viewer.fieldOfView='48deg';
  }
  if(name==='plafonera' && section==='electricidad') {
    viewer.cameraTarget='1.75m 2.75m -2.9m';viewer.cameraOrbit='-35deg 50deg 1.5m';viewer.fieldOfView='48deg';
  }
  document.querySelectorAll('[data-view]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.view === name)));
  if (reducedMotion.matches) viewer.jumpCameraToGoal();
}
function showError(message) {
  clearTimeout(loadTimeout);
  loading.hidden = true;
  errorPanel.hidden = false;
  zoomReady = false;
  if (message) errorPanel.querySelector('p').textContent = message;
}
async function selectModel(model, updateHash = true) {
  stopTour();
  const token = ++switchToken;
  currentModel = model;
  lastSelection[section] = model.id;
  zoomReady = false;
  stopRotation();
  loading.hidden = false;
  errorPanel.hidden = true;
  $('#loading-label').textContent = 'Cargando modelo · 0%';
  $('#progress-fill').style.width = '0%';
  $('#model-title').textContent = model.title;
  $('#model-index').textContent = (section === 'electricidad' ? 'ELECTRICIDAD ' : 'MODELO ') + String(sectionModels().indexOf(model) + 1).padStart(2, '0');
  $('#model-size').textContent = (model.bytes / 1_000_000).toFixed(1) + ' MB';
  $('#download-model').href = assetURL(model.file);
  $('#download-model').download = model.file;
  $('#download-blender').href = assetURL(model.source || manifest.source || 'juan-isaias.blend');
  document.querySelectorAll('.stage-card').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.model === model.id)));
  if (updateHash && location.hash !== '#' + model.id) history.replaceState(null, '', '#' + model.id);
  viewer.alt = (section === 'electricidad' ? 'Casa y losas con visibilidad ajustable y canalizaciones eléctricas por color: ' : 'Modelo 3D amueblado: ') + model.title + ', vivienda Juan Isaías. Arrastra para girar; usa la rueda o los botones para acercar y alejar.';
  viewer.shadowIntensity = section === 'electricidad' ? 0 : 1;
  viewer.cameraTarget = 'auto auto auto';
  viewer.cameraOrbit = views.iso;
  document.querySelectorAll('[data-view]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.view === 'iso')));
  clearTimeout(loadTimeout);
  loadTimeout = setTimeout(() => { if (token === switchToken) showError('La carga está tardando más de lo esperado. Pulsa Volver a cargar para reintentarlo.'); }, 90000);
  try {
    await customElements.whenDefined('model-viewer');
    if (token !== switchToken) return;
    viewer.src = assetURL(model.file);
  } catch { if (token === switchToken) showError(); }
}
viewer.addEventListener('progress', event => {
  const progress = Math.round((event.detail.totalProgress || 0) * 100);
  $('#progress-fill').style.width = progress + '%';
  $('#loading-label').textContent = 'Cargando modelo · ' + progress + '%';
});
viewer.addEventListener('load', () => {
  clearTimeout(loadTimeout);
  zoomReady = true;
  loading.hidden = true;
  errorPanel.hidden = true;
  setView('iso');
  setHouseOpacity();
  applyElectricalFilters();
  configureTour();
  announce(currentModel.title + ' listo. Puedes girar, acercar y desplazar el modelo.');
});
viewer.addEventListener('error', () => showError());
viewer.addEventListener('camera-change', event => {
  if (event.detail.source === 'user-interaction') pauseTour();
  if (event.detail.source === 'user-interaction') document.querySelectorAll('[data-view]').forEach(button => button.setAttribute('aria-pressed', 'false'));
});
document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => setView(button.dataset.view)));
function zoom(multiplier) {
  if (!zoomReady) return;
  pauseTour();
  const orbit = viewer.getCameraOrbit();
  const radius = Math.min(60, Math.max(1.5, orbit.radius * multiplier));
  viewer.cameraOrbit = orbit.theta + 'rad ' + orbit.phi + 'rad ' + radius + 'm';
  if (reducedMotion.matches) viewer.jumpCameraToGoal();
}
$('#zoom-in').addEventListener('click', () => zoom(.8));
$('#zoom-out').addEventListener('click', () => zoom(1.25));
$('#reset-view').addEventListener('click', () => setView('iso'));
$('#rotate-button').addEventListener('click', () => {
  if (!zoomReady) return;
  stopTour();
  viewer.autoRotate = !viewer.autoRotate;
  $('#rotate-button').setAttribute('aria-pressed', String(viewer.autoRotate));
  $('#rotate-button span').textContent = viewer.autoRotate ? 'Detener giro' : 'Recorrer 360°';
});
$('#fullscreen-button').addEventListener('click', async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if ($('#viewer-stage').requestFullscreen) await $('#viewer-stage').requestFullscreen();
    else {
      $('#explorador').scrollIntoView({ block: 'start', behavior: reducedMotion.matches ? 'instant' : 'smooth' });
      announce('Tu navegador no admite pantalla completa. Puedes ampliar el modelo con los controles.');
    }
  } catch { announce('No se pudo abrir la pantalla completa en este navegador.'); }
});
document.addEventListener('fullscreenchange', () => $('#fullscreen-button').setAttribute('aria-label', document.fullscreenElement ? 'Salir de pantalla completa' : 'Abrir visor en pantalla completa'));
$('#retry-button').addEventListener('click', () => { viewer.removeAttribute('src'); if (currentModel) selectModel(currentModel); });
window.addEventListener('hashchange', () => {
  const model = allModels().find(item => item.id === location.hash.slice(1));
  if (model && model.id !== currentModel?.id) showSection(model.category === 'electricidad' ? 'electricidad' : 'casa', model);
});
document.addEventListener('visibilitychange', () => { if (document.hidden) { stopRotation(); pauseTour(); } });
async function initialize() {
  try {
    const response = await fetch('modelos.json?t=' + Date.now(), { cache: 'no-store' });
    if (!response.ok) throw new Error('manifest');
    manifest = await response.json();
    if (!Array.isArray(manifest.models) || !manifest.models.length) throw new Error('models');
    if (manifest.updatedAt) {
      const date = new Date(manifest.electricalUpdatedAt || manifest.updatedAt);
      if (!Number.isNaN(date.getTime())) $('#revision-label').textContent = 'Última revisión · ' + new Intl.DateTimeFormat('es-GT', { dateStyle: 'medium', timeZone: 'America/Guatemala' }).format(date) + ' · ' + manifest.version.slice(0, 7);
    }
    const selected = allModels().find(item => item.id === location.hash.slice(1)) || manifest.models[0];
    await showSection(selected.category === 'electricidad' ? 'electricidad' : 'casa', selected);
  } catch {
    $('#stage-list').textContent = 'No se pudo cargar la lista de modelos.';
    showError('No pudimos obtener los archivos del proyecto. Recarga la página para intentarlo de nuevo.');
  }
}
// Electrical geometry is batched by service AND floor, including devices and junction boxes.
const selectedSystems = new Set(['TOMAS_P1__P1','LUCES_P1__P1','SOLERO__P1']);
function applyElectricalFilters() {
  if (currentModel?.category !== 'electricidad' || !viewer.model) return;
  const available=new Set(); let visible=0;
  for (const material of viewer.model.materials) {
    const match=/^FILTRO__(.*?)__P(\d)__/.exec(material.name);
    if (!match) continue;
    const key=(match[1]==='COTAS' ? 'SOLERO' : match[1])+'__P'+match[2];available.add(key);
    const active=selectedSystems.has(key);
    const opacity=active ? (match[1]==='SOLERO' ? .16 : 1) : 0;
    material.setAlphaMode(opacity===1 ? 'OPAQUE' : 'BLEND');
    const rgba=[...material.pbrMetallicRoughness.baseColorFactor];rgba[3]=opacity;
    material.pbrMetallicRoughness.setBaseColorFactor(rgba);
    if(active)visible++;
  }
  const names=[];
  document.querySelectorAll('[data-electrical-group]').forEach(button=>{
    const key=button.dataset.electricalGroup;
    button.setAttribute('aria-pressed',String(selectedSystems.has(key)));
    button.disabled=!available.has(key);button.hidden=!available.has(key);
    if(selectedSystems.has(key)&&available.has(key))names.push(button.textContent);
  });
  $('#filter-summary').textContent=names.length ? names.join(' + ') : selectedSystems.size ? 'La selección no tiene puntos en este modelo' : 'Instalaciones ocultas';
}
document.querySelectorAll('[data-electrical-group]').forEach(button=>button.addEventListener('click',()=>{
  const key=button.dataset.electricalGroup;
  if(selectedSystems.has(key))selectedSystems.delete(key);else selectedSystems.add(key);
  applyElectricalFilters();
}));
$('#all-systems').addEventListener('click',()=>{document.querySelectorAll('[data-electrical-group]').forEach(b=>selectedSystems.add(b.dataset.electricalGroup));applyElectricalFilters();});
$('#no-systems').addEventListener('click',()=>{selectedSystems.clear();applyElectricalFilters();});

// Coordinates below use the original Blender plan: X right, Y rear, Z up.
// Conversion to the GLB Y-up coordinate system happens only at the camera boundary.
const stopsP1 = [
  ['Entrada principal', [8.1,-2,1.62], [8.1,1,1.62]],
  ['Entrando por la puerta', [8.1,.36,1.62], [10.5,.36,1.62]],
  ['Acceso a la sala', [10.4,.36,1.62], [10.4,2.8,1.62]],
  ['Sala a doble altura', [10.4,2.7,1.62], [12.8,2.4,2.9]],
  ['Tablero en el lateral cerca de la TV', [11.5,.75,1.62], [13.87,.75,1.62]],
  ['Distribución hacia el comedor', [11.7,3.8,1.62], [11.7,7.5,2.1]],
  ['Comedor', [11.7,7.2,1.62], [9,8.2,1.8]],
  ['Cocina e isla', [10,6.65,1.62], [8.3,8.8,1.5]],
  ['Regreso hacia el pasillo', [9,5.4,1.62], [5,5.4,2.4]],
  ['Pasillo P1 · tomas por pared', [6.4,5.4,1.62], [2.5,5.2,2.65]],
  ['Baño y ducha P1', [5.95,6.45,1.62], [5.95,9.5,2.2]],
  ['Lavadora · circuito independiente', [5.75,6.65,1.62], [4.55,6.11,1.1]],
  ['Pasillo y acceso a dormitorios', [5.95,5.4,1.62], [2,5.4,1.8]],
  ['Dormitorios P1', [2.9,5.4,1.62], [2.9,2.6,1.5]],
  ['Regreso por el corredor', [8.8,5.4,1.62], [9.5,3,1.62]],
  ['Hacia la escalera en L', [9.9,2.5,1.62], [9.6,1.39,1.9]],
  ['Inicio de escalera', [9.65,1.39,1.62], [7.55,1.39,2.6]],
];
const stopsP2 = [
  ['Tramo inferior de la escalera', [8.15,1.39,2.55], [7.55,2.8,3.1]],
  ['Descanso · giro de la escalera', [7.55,1.65,2.62], [7.55,4.8,4.4]],
  ['Subiendo al segundo nivel', [7.55,3.45,3.7], [7.55,5.4,4.62]],
  ['Llegada a segunda planta', [7.55,5.4,4.62], [3.6,5.4,5.3]],
  ['Pasillo P2 · distribución superior', [3.1,5.4,4.62], [.3,5.4,5.4]],
  ['Dormitorio frontal P2', [2.45,5.25,4.62], [2.45,2.1,4.5]],
  ['Instalación de baño P2', [5.2,5.4,4.62], [5.2,8.8,5.1]],
  ['Dormitorios posteriores', [8,5.4,4.62], [8,8.9,4.5]],
  ['Segundo dormitorio lateral', [10,5.4,4.62], [12.5,7.3,4.5]],
  ['Regreso por el corredor superior', [6.5,5.4,4.62], [6.5,2.3,4.62]],
  ['Salida hacia el patio frontal', [6.5,1.1,4.62], [3.3,.75,4.4]],
  ['Patio superior', [3.5,.75,4.62], [8.5,.75,4.4]],
];
let tourStops = [], tourIndex = -1, tourPlaying = false, tourFrame = 0, tourTimer = 0, cameraPose = null, tourSegmentInProgress=false;
function configureTour() {
  const single = currentModel.id === 'primera-planta' || currentModel.id === 'electricidad-primera';
  tourStops = single ? stopsP1.slice(0, 15) : [...stopsP1, ...stopsP2];
  if (currentModel.category !== 'electricidad') tourStops = tourStops.map(([label,p,t],i) => {
    const name=label.replace('Tablero en el lateral cerca de la TV','Sala · pared de la TV').replace('Pasillo P1 · tomas por pared','Pasillo de primera planta').replace('Pasillo P2 · distribución superior','Pasillo de segunda planta').replace('Instalación de baño P2','Baño de segunda planta');
    return [name,p,[t[0],t[1],i<15 ? Math.min(t[2],1.55) : i>=20 ? Math.min(t[2],4.55) : t[2]]];
  });
  const select = $('#tour-stop'); select.replaceChildren(new Option('Selecciona un ambiente', ''));
  tourStops.forEach((stop, i) => select.add(new Option(String(i + 1).padStart(2, '0') + ' · ' + stop[0], String(i))));
  $('#tour-start').disabled = false;
}
function setCameraPose(pose) {
  cameraPose = pose;
  const [p,t] = pose, dx=p[0]-t[0], dy=p[2]-t[2], dz=-(p[1]-t[1]);
  const r=Math.hypot(dx,dy,dz);
  viewer.cameraTarget = `${t[0]}m ${t[2]}m ${-t[1]}m`;
  viewer.cameraOrbit = `${Math.atan2(dx,dz)}rad ${Math.acos(Math.max(-1,Math.min(1,dy/r)))}rad ${r}m`;
  viewer.jumpCameraToGoal();
}
function pauseTour() {
  if (tourIndex < 0) return;
  tourPlaying = false; cancelAnimationFrame(tourFrame); clearTimeout(tourTimer);
  $('#tour-pause').textContent = 'Continuar';
}
function stopTour() {
  pauseTour(); tourIndex = -1; cameraPose = null;
  tourSegmentInProgress=false;
  for (const id of ['tour-prev','tour-pause','tour-next','tour-exit']) $('#' + id).disabled = true;
  $('#tour-start').textContent = 'Entrar a la casa';
  $('#tour-location').textContent = 'Desde la entrada, a la altura de una persona';
  $('#tour-stop').value = '';
  viewer.minCameraOrbit = 'auto 0deg 1.5m';
  viewer.interpolationDecay = 140;
}
function goTour(index, animate = true) {
  if (!zoomReady || !tourStops.length) return;
  cancelAnimationFrame(tourFrame); clearTimeout(tourTimer); stopRotation();
  tourIndex = Math.max(0, Math.min(tourStops.length-1, index));
  const [label,position,target] = tourStops[tourIndex], destination=[position,target];
  $('#tour-location').textContent = `${tourIndex+1} / ${tourStops.length} · ${label}`;
  $('#tour-stop').value = String(tourIndex);
  $('#tour-start').textContent = 'Reiniciar recorrido';
  $('#tour-prev').disabled = tourIndex === 0; $('#tour-next').disabled = tourIndex === tourStops.length-1;
  $('#tour-pause').disabled = false; $('#tour-exit').disabled = false;
  $('#tour-pause').textContent = tourPlaying ? 'Pausar' : 'Continuar';
  viewer.minCameraOrbit = 'auto 0deg .2m'; viewer.fieldOfView = '70deg'; viewer.interpolationDecay = 0;
  document.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed','false'));
  const from=cameraPose, start=performance.now();
  const distance=from ? Math.hypot(...position.map((x,i)=>x-from[0][i])) : 0;
  // Distance-based walking speed, rounded corners, no stationary dwell between waypoints.
  const duration=animate && from && !reducedMotion.matches ? Math.max(1600,distance/.65*1000) : 0;
  tourSegmentInProgress=duration>0;
  const previous=tourStops[Math.max(0,tourIndex-2)][1], next=tourStops[Math.min(tourStops.length-1,tourIndex+1)][1];
  const unit=v=>{const n=Math.hypot(...v)||1;return v.map(x=>x/n);};
  const incoming=unit(position.map((x,i)=>x-previous[i]));
  const outgoing=unit(next.map((x,i)=>x-(from ? from[0][i] : position[i])));
  const bend=Math.min(.16,distance/4);
  const c1=from?.[0].map((x,i)=>x+incoming[i]*bend), c2=position.map((x,i)=>x-outgoing[i]*bend);
  const advance=()=> {
    tourSegmentInProgress=false;
    if (tourPlaying && tourIndex < tourStops.length-1) tourTimer=setTimeout(()=>goTour(tourIndex+1),0);
    else if (tourIndex === tourStops.length-1) { pauseTour(); $('#tour-location').textContent += ' · Recorrido finalizado'; }
  };
  function frame(now) {
    const v=duration ? Math.min(1,(now-start)/duration) : 1;
    if(from && duration && tourPlaying) {
      const u=1-v;
      const pos=position.map((x,i)=>u*u*u*from[0][i]+3*u*u*v*c1[i]+3*u*v*v*c2[i]+v*v*v*x);
      const direction=unit(position.map((x,i)=>3*u*u*(c1[i]-from[0][i])+6*u*v*(c2[i]-c1[i])+3*v*v*(x-c2[i])));
      const look=pos.map((x,i)=>x+direction[i]*2.5);
      look[2]=pos[2]+Math.max(-.35,Math.min(.35,look[2]-pos[2]));
      setCameraPose([pos,look]);
    } else {
      const e=v*v*(3-2*v);
      setCameraPose(from && duration ? destination.map((part,j)=>part.map((x,k)=>from[j][k]+(x-from[j][k])*e)) : destination);
    }
    if (v<1) tourFrame=requestAnimationFrame(frame); else advance();
  }
  tourFrame=requestAnimationFrame(frame);
}
$('#tour-start').addEventListener('click',()=> { tourPlaying=!reducedMotion.matches; cameraPose=null; goTour(0,false); $('#viewer-stage').scrollIntoView({block:'center',behavior:reducedMotion.matches?'instant':'smooth'}); });
$('#tour-prev').addEventListener('click',()=> { pauseTour(); goTour(tourIndex-1,false); });
$('#tour-next').addEventListener('click',()=> { pauseTour(); goTour(tourIndex+1,false); });
$('#tour-stop').addEventListener('change',e=> { if(e.target.value!=='') { pauseTour(); goTour(Number(e.target.value),false); } });
$('#tour-pause').addEventListener('click',()=> { if(tourPlaying) pauseTour(); else { tourPlaying=true; goTour(tourSegmentInProgress ? tourIndex : tourIndex===tourStops.length-1 ? 0 : tourIndex+1); } });
$('#tour-exit').addEventListener('click',()=>setView('iso'));
initialize();
