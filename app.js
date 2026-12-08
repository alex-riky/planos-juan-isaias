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
const sectionModels = () => section === 'electricidad' ? (manifest.electricalModels || []) : manifest.models;
const views = { iso: '-35deg 55deg 120%', front: '0deg 80deg 115%', top: '0deg 0deg 120%' };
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
  $('#section-title').textContent = name === 'electricidad' ? 'ELIGE UNA VISTA ELÉCTRICA' : '01 — ELIGE UNA ETAPA';
  $('#stage-list').replaceChildren();
  const items = sectionModels();
  $('#stage-count').textContent = items.length + ' modelos';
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
  const target = selected || items.find(m => m.id === lastSelection[name]) || items[0];
  if (target) return selectModel(target);
}
document.querySelectorAll('[data-section]').forEach(button => button.addEventListener('click', () => {
  if (manifest && section !== button.dataset.section) showSection(button.dataset.section);
}));
$('#house-opacity').addEventListener('input', setHouseOpacity);
$('#pipes-only').addEventListener('click', () => {
  const hidden = Number($('#house-opacity').value) === 0;
  $('#house-opacity').value = hidden ? '9' : '0';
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
  stopRotation();
  viewer.cameraTarget = 'auto auto auto';
  viewer.cameraOrbit = (name === 'iso' && section === 'electricidad') ? '-35deg 55deg 95%' : (views[name] || views.iso);
  viewer.fieldOfView = '32deg';
  if (name === 'panel' && section === 'electricidad') {
    viewer.cameraTarget = '13.9m 1.65m -0.9m';
    viewer.cameraOrbit = '-70deg 80deg 4.5m';
    viewer.fieldOfView = '40deg';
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
  announce(currentModel.title + ' listo. Puedes girar, acercar y desplazar el modelo.');
});
viewer.addEventListener('error', () => showError());
viewer.addEventListener('camera-change', event => {
  if (event.detail.source === 'user-interaction') document.querySelectorAll('[data-view]').forEach(button => button.setAttribute('aria-pressed', 'false'));
});
document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => setView(button.dataset.view)));
function zoom(multiplier) {
  if (!zoomReady) return;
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
document.addEventListener('visibilitychange', () => { if (document.hidden) stopRotation(); });
async function initialize() {
  try {
    const response = await fetch('modelos.json?t=' + Date.now(), { cache: 'no-store' });
    if (!response.ok) throw new Error('manifest');
    manifest = await response.json();
    if (!Array.isArray(manifest.models) || !manifest.models.length) throw new Error('models');
    if (manifest.updatedAt) {
      const date = new Date(manifest.updatedAt);
      if (!Number.isNaN(date.getTime())) $('#revision-label').textContent = 'Última revisión · ' + new Intl.DateTimeFormat('es-GT', { dateStyle: 'medium', timeZone: 'America/Guatemala' }).format(date) + ' · ' + manifest.version.slice(0, 7);
    }
    const selected = allModels().find(item => item.id === location.hash.slice(1)) || manifest.models[0];
    await showSection(selected.category === 'electricidad' ? 'electricidad' : 'casa', selected);
  } catch {
    $('#stage-list').textContent = 'No se pudo cargar la lista de modelos.';
    showError('No pudimos obtener los archivos del proyecto. Recarga la página para intentarlo de nuevo.');
  }
}
initialize();
