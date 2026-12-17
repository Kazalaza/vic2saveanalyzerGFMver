/* A polyline in screen pixels drawn as a smooth curve: where two stored vertices are far apart on screen (zoomed in), the span is
   replaced by a cubic Hermite through them with chord-length tangents, so a border or a coast stays a curve at any zoom and does not
   show the corners of the stored polyline.  Spans shorter than FAR pixels stay straight. */
const FAR = 14;

/** bx, by: n vertices (loop: first == last).  Fills cx, cy (plain arrays) and returns the count. */
export function smoothCurve(bx, by, n, loop, cx, cy) {
  cx.length = 0; cy.length = 0;
  const tan = (i, B) => {
    let ip = i - 1, inx = i + 1;
    if (loop) { if (ip < 0) ip = n - 2; if (inx > n - 1) inx = 1; } else { if (ip < 0) ip = 0; if (inx > n - 1) inx = n - 1; }
    const dp = ip === i ? 0 : Math.hypot(bx[i] - bx[ip], by[i] - by[ip]), dn = inx === i ? 0 : Math.hypot(bx[inx] - bx[i], by[inx] - by[i]);
    return (B[inx] - B[ip]) / ((dp + dn) || 1e-6);
  };
  let t0x = tan(0, bx), t0y = tan(0, by);
  for (let i = 0; i + 1 < n; i++) {
    const d = Math.hypot(bx[i + 1] - bx[i], by[i + 1] - by[i]) || 1e-6, t1x = tan(i + 1, bx), t1y = tan(i + 1, by);
    const k = d > FAR ? Math.min(40, Math.ceil(d / 9)) : 1;
    cx.push(bx[i]); cy.push(by[i]);
    for (let j = 1; j < k; j++) {
      const t = j / k, t2 = t * t, t3 = t2 * t, h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
      cx.push(h00 * bx[i] + h10 * d * t0x + h01 * bx[i + 1] + h11 * d * t1x);
      cy.push(h00 * by[i] + h10 * d * t0y + h01 * by[i + 1] + h11 * d * t1y);
    }
    t0x = t1x; t0y = t1y;
  }
  cx.push(bx[n - 1]); cy.push(by[n - 1]);
  return cx.length;
}
export const FAR_PX = FAR;
