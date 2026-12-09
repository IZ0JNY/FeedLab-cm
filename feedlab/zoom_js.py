"""Mouse zoom on every chart of cm-FeedLab (23–6 cm and 3 cm interfaces), installed once in the page.

- Wheel alone: scrolls the page, never zooms (Ivan, 2026-12-03).
- Ctrl + wheel (⌘ + wheel on a Mac): zooms the chart under the mouse, 3D views and 2D charts alike, around the
  mouse point; the browser/window is not zoomed. Before 1.0 Ctrl + wheel zoomed only the 3D views and, in the
  Windows window, zoomed the whole page over a 2D chart.
- Guard: a 2D axis that ends up with a range thousands of times smaller than the one cm-FeedLab drew (the
  «View from the mouth» of the KB2SA example showed a 0.14 mm square, Ivan 9/12/2026) is put back to the drawn
  range. Double click and 🏠 still go back to the whole chart.
"""

FLAG = "__flZoom1"

JS = r"""
  const axesOf = (fl) => Object.keys(fl).filter(k => /^[xy]axis\d*$/.test(k) && fl[k] && fl[k].range);
  const drawn = (gd) => {                       // ranges as cm-FeedLab drew them (first full plot)
    if (gd.__flDrawn) return gd.__flDrawn;
    const fl = gd._fullLayout, out = {};
    if (!fl) return null;
    for (const k of axesOf(fl)) if (fl[k].type === 'linear') out[k] = fl[k].range.map(Number);
    return (gd.__flDrawn = out);
  };
  const guard = (gd) => {
    const fl = gd._fullLayout, d = drawn(gd);
    if (!fl || !d || !P.Plotly) return;
    const fix = {};
    for (const k of Object.keys(d)) {
      const a = fl[k]; if (!a || !a.range) continue;
      const s0 = Math.abs(d[k][1] - d[k][0]), s = Math.abs(+a.range[1] - +a.range[0]);
      if (s0 > 0 && !(s > s0 * 1e-3)) { fix[k + '.range'] = d[k].slice(); fix[k + '.autorange'] = false; }
    }
    if (Object.keys(fix).length) P.Plotly.relayout(gd, fix);
  };
  const hook = (gd) => {
    if (gd.__flZoomHooked || !gd.on || !gd._fullLayout) return;
    gd.__flZoomHooked = true;
    drawn(gd);
    gd.on('plotly_relayout', () => setTimeout(() => guard(gd), 0));
    gd.on('plotly_afterplot', () => guard(gd));
    guard(gd);
  };
  const hookAll = () => D.querySelectorAll('.js-plotly-plot').forEach(hook);
  new P.MutationObserver(hookAll).observe(D.body, {childList: true, subtree: true});
  hookAll();
  const zoom2d = (gd, e) => {                   // Ctrl + wheel on a 2D chart: zoom around the mouse
    const box = e.target.closest && e.target.closest('.nsewdrag');
    const sp = box && box.getAttribute('data-subplot');
    const fl = gd._fullLayout;
    if (!sp || !fl || !P.Plotly) return false;
    const m = sp.match(/^(x\d*)(y\d*)$/); if (!m) return false;
    const xa = fl[m[1].replace('x', 'xaxis')], ya = fl[m[2].replace('y', 'yaxis')];
    if (!xa || !ya || xa.type !== 'linear' && xa.type !== 'log' || ya.type !== 'linear' && ya.type !== 'log') return false;
    const r = box.getBoundingClientRect();
    const fx = (e.clientX - r.left) / r.width, fy = 1 - (e.clientY - r.top) / r.height;
    const k = Math.exp(Math.max(-0.5, Math.min(0.5, e.deltaY * 0.002)));   // >1 zooms out, <1 zooms in
    const upd = {};
    for (const [a, f, name] of [[xa, fx, m[1].replace('x', 'xaxis')], [ya, fy, m[2].replace('y', 'yaxis')]]) {
      const r0 = a.range.map(Number), c = r0[0] + (r0[1] - r0[0]) * f;
      upd[name + '.range'] = [c - (c - r0[0]) * k, c + (r0[1] - c) * k];
      upd[name + '.autorange'] = false;
    }
    P.Plotly.relayout(gd, upd);
    return true;
  };
  D.addEventListener('wheel', e => {
    const gd = e.target && e.target.closest && e.target.closest('.js-plotly-plot');
    const fl = gd && gd._fullLayout;
    if (!fl) return;
    hook(gd);
    const zoom = e.ctrlKey || e.metaKey;
    const ids = (fl._subplots && fl._subplots.gl3d) || [];
    if (ids.length) {
      if (gd._context && gd._context._scrollZoom) gd._context._scrollZoom.gl3d = zoom;
      for (const id of ids) { const sc = fl[id] && fl[id]._scene; if (sc && sc.camera) sc.camera.enableWheel = zoom; }
      if (zoom) e.preventDefault();            // zoom the view, not the page
      else e.stopImmediatePropagation();       // plotly never sees it: the page scrolls
      return;
    }
    if (zoom) {                                // 2D: our own zoom, the page/window is not zoomed
      e.preventDefault(); e.stopImmediatePropagation();
      zoom2d(gd, e);
    }
  }, {capture: true, passive: false});
"""
