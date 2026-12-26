// A small stand-in for the `dash` object that Claude gives a dashboard page. It covers
// only what this page uses, so that the page can run with sample files in any browser.
(async () => {
  const names = ['runs', 'days', 'sleep', 'hrv', 'zones', 'fitage', 'coach'];
  const raw = {};
  await Promise.all(names.map(async (n) => { raw[n] = await (await fetch(`../sample/${n}.json`, { cache: 'no-store' })).json(); }));

  const loaders = {}, calcs = {}, draws = {}, listeners = [];
  let params = {}, queued = false, cache = {};
  const inRange = (r) => !r.date || ((!params.start || r.date >= params.start) && (!params.end || r.date <= params.end));

  const data = (id) => {
    if (cache[id]) return cache[id];
    let out;
    try {
      if (calcs[id]) {
        const bad = calcs[id].inputs.map(data).find((d) => d.status !== 'ok');
        out = bad ? { status: bad.status, data: null } : { status: 'ok', data: calcs[id].fn(...calcs[id].inputs.map((i) => data(i).data)) };
      } else if (!(id in raw)) out = { status: 'missing', data: [] };
      else {
        const rows = loaders[id] ? loaders[id].fn({ answer: raw[id] }) : raw[id];
        out = { status: 'ok', data: Array.isArray(rows) ? rows.filter(inRange) : rows };
      }
    } catch (e) { console.error(id, e); out = { status: 'error', message: String(e), data: [] }; }
    return (cache[id] = out);
  };

  const runDraw = (name) => document.querySelectorAll(`[data-draw="${name}"]`).forEach((el) => {
    try { draws[name](el); } catch (e) { console.error('drawing ' + name, e); }
  });
  const redraw = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; Object.keys(draws).forEach(runDraw); listeners.forEach((f) => f()); });
  };

  const dash = {
    colors: ['#3f7fbf', '#d0743c', '#5a9a68', '#b05c8f', '#c24d3f', '#6fb1b8'],
    data,
    loader: (id, def) => { loaders[id] = def; },
    calc: (id, def) => { calcs[id] = def; },
    draw: (name, fn) => { if (fn) { draws[name] = fn; redraw(); } else if (draws[name]) runDraw(name); },
    onData: (fn) => { listeners.push(fn); redraw(); },
    params: () => ({ ...params }),
    setParams: (p) => { params = { ...params, ...p }; cache = {}; redraw(); },
  };

  const page = new DOMParser().parseFromString(await (await fetch('../dashboard/index.html', { cache: 'no-store' })).text(), 'text/html');
  const scripts = [...page.querySelectorAll('script')];
  const code = await Promise.all(scripts.map(async (s) => (s.getAttribute('src') ? (await fetch('../dashboard/' + s.getAttribute('src'), { cache: 'no-store' })).text() : s.textContent)));
  scripts.forEach((s) => s.remove());
  document.getElementById('dash-root').append(...page.head.childNodes, ...page.body.childNodes);
  code.forEach((c) => new Function('dash', 'd3', c)(dash, window.d3)); // each script gets its own scope, as in Claude
  let w = innerWidth;
  addEventListener('resize', () => { if (innerWidth !== w) { w = innerWidth; redraw(); } });
})();
