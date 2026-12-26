// What of the interface is on screen. Each part has a tick box, "Hide interface" (or H) clears
// everything at once, and the choice is remembered. Add a line to PARTS to make another part hideable:
// the class "no-<key>" goes on <body> and css/globe.css says what it hides.
const PARTS = [
  ['topbar', 'Title bar and search'],
  ['controls', 'This panel'],
  ['info', 'Province card'],
  ['legend', 'Legend'],
  ['tooltip', 'Hover notes'],
  ['zoom', 'Zoom buttons'],
  ['credits', 'Data credit line'],
];

const body = document.body;
let off = [];
try { off = JSON.parse(localStorage.getItem('tga.ui') || '[]'); } catch (e) { /* no storage */ }
const keep = () => { try { localStorage.setItem('tga.ui', JSON.stringify(off)); } catch (e) { /* no storage */ } };
const apply = () => { for (const [key] of PARTS) body.classList.toggle('no-' + key, off.includes(key)); };

const list = document.getElementById('ui-parts');
for (const [key, label] of PARTS) {
  const row = document.createElement('label');
  row.className = 'check';
  const box = document.createElement('input');
  box.type = 'checkbox';
  box.dataset.ui = key;
  box.checked = !off.includes(key);
  box.onchange = () => {
    off = off.filter(k => k !== key);
    if (!box.checked) off.push(key);
    apply(); keep();
  };
  row.append(box, ' ' + label);
  list.append(row);
}
apply();

const toggle = () => { body.classList.toggle('ui-off'); };
document.getElementById('ui-hide').onclick = toggle;

// With the panel hidden this button is the way back to its tick boxes.
document.getElementById('ui-show').onclick = () => {
  if (body.classList.contains('ui-off')) { body.classList.remove('ui-off'); return; }
  const box = list.querySelector('[data-ui="controls"]');
  box.checked = true;
  box.onchange();
};

window.addEventListener('keydown', e => {
  // Not while typing; a ticked box or a slider still holding the focus is not typing.
  const t = e.target;
  const typing = t.tagName === 'SELECT' || t.tagName === 'TEXTAREA'
    || (t.tagName === 'INPUT' && !/^(checkbox|radio|range)$/.test(t.type));
  if (e.key.toLowerCase() === 'h' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) toggle();
});

// Cleared, the way back shows only while the mouse is moving.
let timer = 0;
window.addEventListener('pointermove', () => {
  body.classList.add('ui-stir');
  clearTimeout(timer);
  timer = setTimeout(() => body.classList.remove('ui-stir'), 1800);
});
