/* A few background workers for pure number-crunching functions.  `core(m)` must be self-contained (it is sent to the workers as source text),
   take one message object holding typed arrays and return {data: a typed array}; the buffers named in `m.transfer` move to the worker without copying.
   Where a browser refuses workers the same function runs in the page. */
export function makePool(core, max = 2) {
  let workers = null, tried = false, next = 0, ids = 0;
  const start = () => {
    tried = true;
    try {
      if (typeof Worker === 'undefined' || typeof Blob === 'undefined') return;
      const src = 'const core=' + core.toString() + ';onmessage=function(e){var m=e.data;try{var r=core(m);postMessage({id:m.id,data:r.data},[r.data.buffer]);}catch(x){postMessage({id:m.id,error:String(x)});}};';
      const url = URL.createObjectURL(new Blob([src], {type: 'text/javascript'})), n = Math.max(1, Math.min(max, (navigator.hardwareConcurrency || 4) - 1));
      workers = [];
      for (let i = 0; i < n; i++) {
        const w = new Worker(url); w.jobs = new Map();
        w.onmessage = e => { const j = w.jobs.get(e.data.id); if (!j) return; w.jobs.delete(e.data.id); if (e.data.error) j.reject(new Error(e.data.error)); else j.resolve(e.data.data); };
        w.onerror = () => { for (const j of w.jobs.values()) j.reject(new Error('worker')); w.jobs.clear(); workers = null; };
        workers.push(w);
      }
    } catch (e) { workers = null; }
  };
  return function run(m, transfer = []) {
    if (!tried) start();
    if (!workers) return new Promise(res => setTimeout(() => res(core(m).data), 0));          // in the page, after the current frame's work
    const w = workers[next++ % workers.length], id = ++ids; m.id = id;
    return new Promise((resolve, reject) => { w.jobs.set(id, {resolve, reject}); try { w.postMessage(m, transfer); } catch (e) { w.jobs.delete(id); reject(e); } })
      .catch(() => core(m).data);
  };
}
