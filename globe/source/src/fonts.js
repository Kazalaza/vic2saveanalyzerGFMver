/* The lettering of the map: Old Standard TT (SIL Open Font License), a face cut after the 19th-century "modern" types the atlases of the
   period were printed in.  The font files are inside this one file (as data), so nothing is fetched. */
import l4 from './fonts/old-standard-tt-latin-400-normal.woff2';
import l4i from './fonts/old-standard-tt-latin-400-italic.woff2';
import l7 from './fonts/old-standard-tt-latin-700-normal.woff2';
import e4 from './fonts/old-standard-tt-latin-ext-400-normal.woff2';
import e4i from './fonts/old-standard-tt-latin-ext-400-italic.woff2';
import e7 from './fonts/old-standard-tt-latin-ext-700-normal.woff2';

const LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD';
const EXT = 'U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF';

export const SERIF = '"Old Standard TT","Palatino Linotype","Book Antiqua",Palatino,Georgia,serif';

let started = false, ready = false;
const listeners = [];
/** call `fn` when the lettering font has arrived (so that what was drawn in a stand-in face is drawn again) */
export const onFontsReady = fn => { listeners.push(fn); if (ready) fn(); };
export function loadFonts() {
  if (started || typeof FontFace === 'undefined') return;
  started = true;
  const defs = [[l4, '400', 'normal', LATIN], [l4i, '400', 'italic', LATIN], [l7, '700', 'normal', LATIN], [e4, '400', 'normal', EXT], [e4i, '400', 'italic', EXT], [e7, '700', 'normal', EXT]];
  let left = defs.length;
  for (const [url, weight, style, unicodeRange] of defs) {
    const f = new FontFace('Old Standard TT', `url(${url}) format("woff2")`, {weight, style, unicodeRange});
    document.fonts.add(f);
    f.load().catch(() => {}).then(() => { if (--left === 0) { ready = true; for (const fn of listeners) fn(); } });
  }
}
