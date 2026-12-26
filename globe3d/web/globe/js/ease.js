// The corners of a way found on a grid (the railways and roads are laid by the analyzer on cells of some
// hundreds of metres, then thinned to within 20 m): each turn sharper than a few degrees is cut into a
// curve (two points a little either side of it, and for a sharp turn a third between them on the curve),
// so that a line runs on as a railway or a road does, on curves, rather than in straight lengths that
// break at an angle every few hundred metres.

const R = 111200;
const dLon = (x, y) => ((y - x + 540) % 360) - 180;

/** a polyline of [lat, lon] with its corners eased (its ends, where it meets others, kept) */
export function easeCorners(ll, minAngle = 0.12, maxCut = 90) {
  if (!ll || ll.length < 3) return ll;
  const out = [ll[0]];
  for (let i = 1; i + 1 < ll.length; i++) {
    const a = ll[i - 1], b = ll[i], c = ll[i + 1];
    const k = Math.max(0.05, Math.cos(b[0] * Math.PI / 180));
    const ux = dLon(a[1], b[1]) * k * R, uy = (b[0] - a[0]) * R;
    const vx = dLon(b[1], c[1]) * k * R, vy = (c[0] - b[0]) * R;
    const lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy);
    if (lu < 1 || lv < 1) { out.push(b); continue; }
    const ang = Math.acos(Math.max(-1, Math.min(1, (ux * vx + uy * vy) / (lu * lv))));
    if (ang < minAngle) { out.push(b); continue; }
    const cut = Math.min(maxCut, lu * 0.3, lv * 0.3);
    const p = [b[0] - uy / lu * cut / R, b[1] - ux / lu * cut / (k * R)];
    const q = [b[0] + vy / lv * cut / R, b[1] + vx / lv * cut / (k * R)];
    if (ang > 0.5) out.push(p, [(p[0] + q[0]) / 4 + b[0] / 2, (p[1] + q[1]) / 4 + b[1] / 2], q);
    else out.push(p, q);
  }
  out.push(ll[ll.length - 1]);
  return out;
}
