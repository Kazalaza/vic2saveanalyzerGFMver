/* =============== grouped navigation: twelve-odd tabs would not fit one row =============== */
const NAV_GROUPS = [
  ['World', ['tab-nations', 'tab-chronicle', 'tab-geo']],
  ['Nations', ['tab-country', 'tab-compare', 'tab-pops', 'tab-stability']],
  ['Economy', ['tab-economy', 'tab-industry', 'tab-market']],
  ['Military', ['tab-military', 'tab-wars', 'tab-tech']]];
const navGroupOf = id => NAV_GROUPS.findIndex(g => g[1].includes(id));
function navSync(id) {
  const k = navGroupOf(id);
  document.querySelectorAll('.navgroup').forEach(b => b.setAttribute('aria-pressed', +b.dataset.g === k));
  tabs.forEach(t => t.classList.toggle('off', k >= 0 && navGroupOf(t.id) !== k));
}
function navInit() {
  const bar = econH('div', {class: 'navgroups', id: 'navgroups', role: 'group', 'aria-label': 'Sections'});
  NAV_GROUPS.forEach(([label, ids], k) => {
    const here = ids.filter(i => tabs.some(t => t.id === i));
    if (!here.length) return;
    const b = econH('button', {type: 'button', class: 'navgroup', 'data-g': k, text: label, title: here.map(i => mkId(i).textContent).join(' · ')});
    b.onclick = () => { const cur = tabs.find(t => t.getAttribute('aria-selected') === 'true'); if (!cur || !here.includes(cur.id)) selectTab(here[0]); };
    bar.append(b);
  });
  document.querySelector('.tabs').before(bar);
  const cur = tabs.find(t => t.getAttribute('aria-selected') === 'true');
  navSync(cur ? cur.id : 'tab-nations');
}
