// The offline tiles panel: fetches a whole area of the map's ground at once (the view, every town of
// the save, a nation, or the world down to a chosen zoom) into the analyzer's tile cache, with an
// estimate of its size beforehand, its progress while it runs, and what the cache holds.
const $ = s => document.querySelector(s);

function size(b) {
  if (b < 0) return '?';
  if (b >= 1e12) return (b / 1e12).toFixed(2) + ' TB';
  if (b >= 1e9) return (b / 1e9).toFixed(1) + ' GB';
  if (b >= 1e6) return (b / 1e6).toFixed(0) + ' MB';
  return Math.round(b / 1e3) + ' kB';
}
function duration(s) {
  if (s < 0 || !isFinite(s)) return '?';
  if (s > 86400 * 2) return (s / 86400).toFixed(1) + ' days';
  if (s > 3600) return (s / 3600).toFixed(1) + ' hours';
  if (s > 60) return Math.round(s / 60) + ' minutes';
  return Math.round(s) + ' seconds';
}
const fmt = n => Math.round(n).toLocaleString('en-GB');

export class Downloads {
  constructor(getView, getNation) {
    this.getView = getView;          // () => [south, west, north, east]
    this.getNation = getNation;      // () => tag of the selected province's owner, or null
    this.timer = null;
    $('#open-downloads').onclick = () => this.open();
    $('#downloads-close').onclick = () => this.close();
    $('#dl-scope').onchange = () => this.estimate();
    $('#dl-zoom').onchange = () => this.estimate();
    $('#dl-start').onclick = () => this.start();
    $('#dl-stop').onclick = () => fetch('api/tiles/download/stop').then(() => this.status());
    $('#dl-clean-outdated').onclick = () => this.clean('outdated');
    $('#dl-clean-raw').onclick = () => this.clean('raw');
  }

  query() {
    const scope = $('#dl-scope').value, zmax = $('#dl-zoom').value;
    let q = 'scope=' + scope + '&zmax=' + zmax;
    if (scope === 'view') q += '&b=' + this.getView().map(v => v.toFixed(5)).join(',');
    if (scope === 'nation') q += '&tag=' + encodeURIComponent(this.getNation() || '');
    return q;
  }

  open() {
    $('#downloads').classList.remove('hidden');
    this.estimate();
    this.cache();
    this.status();
    clearInterval(this.timer);
    this.timer = setInterval(() => this.status(), 1500);
  }

  close() {
    $('#downloads').classList.add('hidden');
    clearInterval(this.timer);
  }

  async estimate() {
    const el = $('#dl-estimate');
    if ($('#dl-scope').value === 'nation' && !this.getNation()) { el.textContent = 'Select a province first: its nation is the one fetched.'; return; }
    el.textContent = 'Counting…';
    try {
      const r = await (await fetch('api/tiles/download/estimate?' + this.query())).json();
      // at some 150 tiles a second (the services' pace), with the tiles already kept skipped
      el.innerHTML = 'About <b>' + fmt(r.tiles) + '</b> tiles, some <b>' + size(r.bytes) + '</b> on disk, in about ' + duration(r.tiles / 150) + ' at the services\' pace.'
        + (r.bytes > 2e11 ? ' <br>That is more than most disks hold: a lower zoom, or a smaller area, is advised.' : '');
    } catch (e) { el.textContent = 'The analyzer could not count the tiles.'; }
  }

  async start() {
    if ($('#dl-scope').value === 'nation' && !this.getNation()) return;
    await fetch('api/tiles/download/start?' + this.query());
    this.status();
  }

  async status() {
    try {
      const s = await (await fetch('api/tiles/download/status')).json();
      const el = $('#dl-status'), bar = $('#dl-bar');
      if (!s.scope) { el.textContent = 'Nothing is being fetched. Tiles are kept in ' + s.folder + ' (' + size(s.free) + ' free).'; bar.style.width = '0'; return; }
      const pct = s.total > 0 ? Math.min(100, 100 * s.done / s.total) : 0;
      bar.style.width = pct.toFixed(1) + '%';
      const what = { view: 'the view', towns: 'every town', nation: 'the nation', world: 'the world' }[s.scope] || s.scope;
      el.textContent = (s.running ? (s.counting ? 'Counting the tiles of ' : 'Fetching ') : s.cancelled ? 'Stopped: ' : 'Done: ') + what + ' to zoom ' + s.zmax + ' · '
        + fmt(s.done) + ' of ' + fmt(s.total) + ' tiles (' + fmt(s.skipped) + ' already kept, ' + fmt(s.failed) + ' failed) · ' + size(s.bytes) + ' fetched'
        + (s.running && s.eta > 0 ? ' · ' + s.rate + ' a second, ' + duration(s.eta) + ' left' : '') + ' · ' + size(s.free) + ' free in ' + s.folder;
      if (!s.running && this.wasRunning) this.cache();
      this.wasRunning = s.running;
    } catch (e) { /* the analyzer is busy */ }
  }

  async cache() {
    try {
      const c = await (await fetch('api/tiles/cache')).json();
      $('#dl-cache').textContent = 'Tiles in use: ' + size(c.current[0]) + ' (' + fmt(c.current[1]) + ' files). Outdated tiles of earlier versions: ' + size(c.outdated[0])
        + '. Raw copies the tiles were made from: ' + size(c.raw[0]) + ' (they let a later version remake its tiles without fetching them again). In ' + c.folder + '.';
    } catch (e) { $('#dl-cache').textContent = '…'; }
  }

  async clean(what) {
    await fetch('api/tiles/cache/clean?what=' + what);
    this.cache();
  }
}
