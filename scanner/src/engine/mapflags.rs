// The map's province bitmap and the report's flags, read off the game's
// files: `mod_reader.province_raster`, `raster_text`, `province_anchors`
// and `flag_images`.
// Copyright (C) 2026 vic2tools
//
// This program is free software: you can redistribute it and/or modify it
// under the terms of the GNU Affero General Public License as published by the
// Free Software Foundation, either version 3 of the License, or (at your
// option) any later version. It is distributed WITHOUT ANY WARRANTY; without
// even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
// PURPOSE. See <https://www.gnu.org/licenses/> for the full text.
//
// Python decoded the bitmap in another process while the saves were read,
// and kept it in a cache, because twelve million pixels took it most of a
// second. Here it is a few tens of milliseconds, so it is decoded where it
// is wanted and not kept.

use crate::engine::dates::py_int;
use crate::deflate;
use crate::omap::OMap;
use crate::fx::{FxMap, FxSet};
use crate::pyfmt::{floordiv, round};
use std::io::{Read, Seek, SeekFrom};

/// (width, height, runs) of the bitmap at 1/`scale`, or (0, 0, []) without one.
pub fn province_raster(bmp: &str, csv: &str, scale: i64) -> (i64, i64, Vec<(i64, i64)>) {
    let none = (0, 0, Vec::new());
    if bmp.is_empty() || csv.is_empty() {
        return none;
    }
    // Colour -> province, keyed as the bitmap stores a pixel: blue, green,
    // red, read as one little-endian number.
    let mut colour: FxMap<u32, i64> = FxMap::default();
    let raw = match std::fs::read(csv) {
        Ok(r) => r,
        Err(_) => return none,
    };
    let text = crate::text::latin1(&raw);
    // `next(fh)` skips the first line; the rest are split on `\n`, each
    // keeping its line ending in its last field.
    for line in text.split_inclusive('\n').skip(1) {
        let bits: Vec<&str> = line.split(';').collect();
        if bits.len() < 4 {
            continue;
        }
        if let (Some(r), Some(g), Some(b), Some(pid)) =
            (py_int(bits[1]), py_int(bits[2]), py_int(bits[3]), py_int(bits[0])) {
            let key = (b | g << 8 | r << 16) as u32;
            colour.insert(key, pid);
        }
    }
    let mut fh = match std::fs::File::open(bmp) {
        Ok(f) => f,
        Err(_) => return none,
    };
    let mut head = [0u8; 54];
    if fh.read_exact(&mut head).is_err() || &head[..2] != b"BM" {
        return none;
    }
    let offset = u32::from_le_bytes(head[10..14].try_into().unwrap()) as u64;
    let width = i32::from_le_bytes(head[18..22].try_into().unwrap()) as i64;
    let height = i32::from_le_bytes(head[22..26].try_into().unwrap()) as i64;
    let bpp = u16::from_le_bytes(head[28..30].try_into().unwrap()) as i64;
    if bpp != 24 {
        return none;
    }
    let stride = ((width * bpp + 31).div_euclid(32)) * 4;
    let (out_w, out_h) = (width.div_euclid(scale), height.div_euclid(scale));
    let step = (scale * 3) as usize;
    let mut runs: Vec<(i64, i64)> = Vec::new();
    let mut last: Option<i64> = None;
    let mut count = 0i64;
    let mut row = vec![0u8; stride.max(0) as usize];
    for oy in 0..out_h.max(0) {
        if fh.seek(SeekFrom::Start(offset + (oy * scale * stride) as u64)).is_err() {
            break;
        }
        let mut got = 0;
        while got < row.len() {
            match fh.read(&mut row[got..]) {
                Ok(0) | Err(_) => break,
                Ok(n) => got += n,
            }
        }
        let mut prev_key: Option<u32> = None;
        let mut pid = 0i64;
        for x in 0..out_w.max(0) as usize {
            let at = x * step;
            let key = if at + 2 < got {
                row[at] as u32 | (row[at + 1] as u32) << 8 | (row[at + 2] as u32) << 16
            } else {
                0
            };
            if prev_key != Some(key) {
                pid = colour.get(&key).copied().unwrap_or(0);
                prev_key = Some(key);
            }
            if Some(pid) == last {
                count += 1;
            } else {
                if let Some(l) = last {
                    runs.push((l, count));
                }
                last = Some(pid);
                count = 1;
            }
        }
    }
    if let Some(l) = last {
        runs.push((l, count));
    }
    (out_w, out_h, runs)
}


/// The game's relief bitmap (`topology.bmp`, or `heightmap.bmp`) as a grey grid of at most `max_w` columns,
/// (width, height, bytes top row first), or (0, 0, []) when there is none or it is not a format read here.
/// 8-bit files with a palette are taken by the palette's brightness, 24-bit by theirs; a box average
/// brings it down, so a thin ridge is not lost to skipping.
pub fn height_grid(path: &str, max_w: i64) -> (i64, i64, Vec<u8>) {
    let none = (0, 0, Vec::new());
    if path.is_empty() {
        return none;
    }
    let data = match std::fs::read(path) {
        Ok(d) => d,
        Err(_) => return none,
    };
    if data.len() < 54 || &data[..2] != b"BM" {
        return none;
    }
    let u32at = |i: usize| u32::from_le_bytes(data[i..i + 4].try_into().unwrap());
    let offset = u32at(10) as usize;
    let dib = u32at(14) as usize;
    let width = i32::from_le_bytes(data[18..22].try_into().unwrap()) as i64;
    let raw_h = i32::from_le_bytes(data[22..26].try_into().unwrap()) as i64;
    let bpp = u16::from_le_bytes(data[28..30].try_into().unwrap()) as i64;
    let compression = u32at(30);
    if compression != 0 || width <= 0 || raw_h == 0 || !(bpp == 8 || bpp == 24 || bpp == 32) {
        return none;
    }
    let height = raw_h.abs();
    let stride = (((width * bpp + 31) / 32) * 4) as usize;
    if offset + stride * height as usize > data.len() {
        return none;
    }
    let mut grey = [0u8; 256];
    if bpp == 8 {
        let table = 14 + dib;
        for i in 0..256 {
            let at = table + i * 4;
            grey[i] = if at + 2 < data.len() && at < offset {
                let (b, g, r) = (data[at] as u32, data[at + 1] as u32, data[at + 2] as u32);
                ((r * 30 + g * 59 + b * 11) / 100) as u8
            } else {
                i as u8
            };
        }
    }
    let step = ((width + max_w - 1) / max_w).max(1);
    let (ow, oh) = (width / step, height / step);
    if ow < 2 || oh < 2 {
        return none;
    }
    let mut out = vec![0u8; (ow * oh) as usize];
    for oy in 0..oh {
        for ox in 0..ow {
            let mut sum = 0u32;
            for dy in 0..step {
                let sy = oy * step + dy;
                let row = sy as usize;      // the file's first row is the top, as `province_raster` reads it
                for dx in 0..step {
                    let sx = (ox * step + dx) as usize;
                    sum += match bpp {
                        8 => grey[data[offset + row * stride + sx] as usize] as u32,
                        _ => {
                            let at = offset + row * stride + sx * (bpp as usize / 8);
                            (data[at + 2] as u32 * 30 + data[at + 1] as u32 * 59 + data[at] as u32 * 11) / 100
                        }
                    };
                }
            }
            out[(oy * ow + ox) as usize] = (sum / (step * step) as u32) as u8;
        }
    }
    (ow, oh, out)
}

fn b36(mut n: i64, out: &mut String) {
    const D: &[u8; 36] = b"0123456789abcdefghijklmnopqrstuvwxyz";
    if n <= 0 {
        out.push('0');
        return;
    }
    let mut buf = [0u8; 16];
    let mut i = buf.len();
    while n > 0 {
        i -= 1;
        buf[i] = D[(n % 36) as usize];
        n /= 36;
    }
    out.push_str(std::str::from_utf8(&buf[i..]).unwrap());
}

/// `raster_text`: `province` or `province.count` in base 36, spaced.
pub fn raster_text(runs: &[(i64, i64)]) -> String {
    let mut out = String::with_capacity(runs.len() * 6);
    for (i, (p, c)) in runs.iter().enumerate() {
        if i > 0 {
            out.push(' ');
        }
        b36(*p, &mut out);
        if *c != 1 {
            out.push('.');
            b36(*c, &mut out);
        }
    }
    out
}

/// `province_anchors(width, runs, wanted)`: a point inside each wanted
/// province, nearest its middle, as [x, y] in cell units.
pub fn province_anchors(width: i64, runs: &[(i64, i64)], wanted: &FxSet<i64>) -> OMap<i64, [f64; 2]> {
    let mut out = OMap::new();
    if width == 0 || wanted.is_empty() {
        return out;
    }
    let segments = || {
        let mut segs = Vec::new();
        let mut at = 0i64;
        for &(pid, count) in runs {
            if wanted.contains(&pid) {
                let end = at + count;
                while at < end {
                    let (y, x0) = (at.div_euclid(width), at.rem_euclid(width));
                    let x1 = width.min(x0 + end - at) - 1;
                    segs.push((pid, y, x0, x1));
                    at += x1 - x0 + 1;
                }
            } else {
                at += count;
            }
        }
        segs
    };
    let segs = segments();
    let mut totals: OMap<i64, [i64; 3]> = OMap::new();
    for &(pid, y, x0, x1) in &segs {
        let n = x1 - x0 + 1;
        let t = totals.entry(pid, || [0, 0, 0]);
        t[0] += ((x0 + x1) * n).div_euclid(2);
        t[1] += y * n;
        t[2] += n;
    }
    let middle: FxMap<i64, (f64, f64)> = totals.iter()
        .map(|(pid, t)| (*pid, (t[0] as f64 / t[2] as f64, t[1] as f64 / t[2] as f64)))
        .collect();
    let mut best: OMap<i64, (f64, i64, i64)> = OMap::new();
    for &(pid, y, x0, x1) in &segs {
        let (cx, cy) = middle[&pid];
        let left = (floordiv(cx, 1.0) as i64).max(x0).min(x1);
        let xs: Vec<i64> = if left < x1 { vec![left, (left + 1).min(x1)] } else { vec![left] };
        for x in xs {
            let (dx, dy) = (x as f64 - cx, y as f64 - cy);
            let far = dx * dx + dy * dy;
            let better = match best.get(&pid) {
                None => true,
                Some(b) => far < b.0,
            };
            if better {
                best.set(pid, (far, x, y));
            }
        }
    }
    for (pid, (_, x, y)) in best.iter() {
        out.set(*pid, [round(*x as f64 + 0.5, 1), round(*y as f64 + 0.5, 1)]);
    }
    out
}

// ------------------------------------------------------------- flags

/// `flag_suffixes(government, styles)`: the file endings to try, in order.
///
/// The game flies `TAG_<flagType>.tga` for a government's `flagType` when
/// that file exists, and plain `TAG.tga` when it does not. That is the whole
/// rule: the variant is not held back for a government that holds elections,
/// and a `republic` flag type is not passed over for the plain flag. (Mods
/// that ship all the variants -- GFM's `ENG_monarchy.tga` is the Union Jack
/// and its `ENG.tga` is something else entirely -- show the difference; a
/// game that ships few of them does not.) A government the mod does not
/// describe, or one with no `flagType`, takes the plain flag.
pub fn flag_suffixes(government: &str, styles: &FxMap<String, (String, bool)>) -> [String; 2] {
    let variant = match styles.get(government) {
        Some((v, _)) => v.as_str(),
        None => "",
    };
    if variant.is_empty() {
        return [String::new(), "_republic".to_string()];
    }
    [format!("_{}", variant), String::new()]
}

/// `_read_tga`: (width, height, rgb) of a TGA, or None. Uncompressed and
/// run-length images are read as true colour (15, 16, 24 or 32 bits), with a
/// colour map (8-bit indices) or in grey (8 bits): the game takes all of them.
fn read_tga(blob: &[u8]) -> Option<(usize, usize, Vec<u8>)> {
    if blob.len() < 18 {
        return None;
    }
    let (idlen, cmaptype, imgtype) = (blob[0] as usize, blob[1], blob[2]);
    let width = u16::from_le_bytes([blob[12], blob[13]]) as usize;
    let height = u16::from_le_bytes([blob[14], blob[15]]) as usize;
    let (bpp, descriptor) = (blob[16] as usize, blob[17]);
    let (mapped, grey, rle) = match imgtype {
        1 => (true, false, false),
        2 => (false, false, false),
        3 => (false, true, false),
        9 => (true, false, true),
        10 => (false, false, true),
        11 => (false, true, true),
        _ => return None,
    };
    let ok_bpp = if mapped || grey { bpp == 8 } else { matches!(bpp, 15 | 16 | 24 | 32) };
    if !ok_bpp || width == 0 || height == 0 || (mapped && cmaptype != 1) {
        return None;
    }
    let mut at = 18 + idlen;
    // the colour map: entries of 15/16/24/32 bits
    let (first, count, entry_bits) = (u16::from_le_bytes([blob[3], blob[4]]) as usize,
        u16::from_le_bytes([blob[5], blob[6]]) as usize, blob[7] as usize);
    let entry = (entry_bits + 7) / 8;
    let mut palette: Vec<[u8; 3]> = Vec::new();
    if cmaptype != 0 {
        if !matches!(entry_bits, 15 | 16 | 24 | 32) {
            return None;
        }
        for i in 0..count {
            let e = blob.get(at + i * entry..at + (i + 1) * entry)?;
            palette.push(pixel_rgb(e, entry_bits));
        }
        at += count * entry;
    }
    let step = (bpp + 7) / 8;
    let want = width * height;
    let px: Vec<u8> = if !rle {
        blob.get(at.min(blob.len())..(at + want * step).min(blob.len())).unwrap_or(&[]).to_vec()
    } else {
        let mut buf = Vec::with_capacity(want * step);
        while buf.len() < want * step && at < blob.len() {
            let packet = blob[at];
            at += 1;
            let n = (packet & 0x7f) as usize + 1;
            if packet & 0x80 != 0 {
                let one = &blob[at.min(blob.len())..(at + step).min(blob.len())];
                for _ in 0..n {
                    buf.extend_from_slice(one);
                }
                at += step;
            } else {
                buf.extend_from_slice(&blob[at.min(blob.len())..(at + n * step).min(blob.len())]);
                at += n * step;
            }
        }
        buf
    };
    if px.len() < want * step {
        return None;
    }
    let mut rgb = vec![0u8; want * 3];
    for i in 0..want {
        let v = &px[i * step..(i + 1) * step];
        let c = if mapped {
            *palette.get((v[0] as usize).checked_sub(first)?).unwrap_or(&[0, 0, 0])
        } else if grey {
            [v[0], v[0], v[0]]
        } else {
            pixel_rgb(v, bpp)
        };
        rgb[3 * i..3 * i + 3].copy_from_slice(&c);
    }
    if descriptor & 0x20 == 0 {
        let stride = width * 3;
        let mut flipped = Vec::with_capacity(rgb.len());
        for y in (0..height).rev() {
            flipped.extend_from_slice(&rgb[y * stride..(y + 1) * stride]);
        }
        rgb = flipped;
    }
    Some((width, height, rgb))
}

/// One pixel of a TGA as RGB: 15/16 bits are 5-5-5, 24/32 are blue, green, red (, alpha).
fn pixel_rgb(v: &[u8], bits: usize) -> [u8; 3] {
    if bits == 15 || bits == 16 {
        let w = u16::from_le_bytes([v[0], v[1]]);
        let ex = |c: u16| ((c << 3) | (c >> 2)) as u8;
        [ex((w >> 10) & 31), ex((w >> 5) & 31), ex(w & 31)]
    } else {
        [v[2], v[1], v[0]]
    }
}

/// Why a nation has no flag: for the files it would fly, whether there is
/// none or one that could not be read -- the two look the same on the page.
pub fn flag_problem(roots: &[String], tag: &str, government: &str,
                    styles: &FxMap<String, (String, bool)>) -> String {
    let mut told: Vec<String> = Vec::new();
    let mut absent: Vec<String> = Vec::new();
    for suffix in flag_suffixes(government, styles) {
        let name = format!("{}{}.tga", tag, suffix);
        match roots.iter().map(|r| std::path::Path::new(r).join(&name)).find(|p| p.is_file()) {
            None => absent.push(name),
            Some(f) => {
                let blob = std::fs::read(&f).unwrap_or_default();
                told.push(if blob.len() >= 18 {
                    format!("{} is there but cannot be read (TGA type {}, {} bit)", name, blob[2], blob[16])
                } else {
                    format!("{} is there but empty or broken", name)
                });
            }
        }
    }
    told.extend(if absent.is_empty() { None } else { Some(format!("no {} in the flag folders", absent.join(" or "))) });
    told.join("; ")
}

/// Python's `round(x)` to an int: halves to even.
fn round_int(x: f64) -> i64 {
    let r = x.round();
    if (x - x.trunc()).abs() == 0.5 {
        let t = x.trunc();
        let up = t + x.signum();
        return if (t as i64) % 2 == 0 { t as i64 } else { up as i64 };
    }
    r as i64
}

/// `_shrink`: nearest-neighbour down to `target` wide.
fn shrink(width: usize, height: usize, rgb: Vec<u8>, target: usize) -> (usize, usize, Vec<u8>) {
    if width <= target {
        return (width, height, rgb);
    }
    let out_w = target;
    let out_h = round_int(height as f64 * target as f64 / width as f64).max(1) as usize;
    let cols: Vec<usize> = (0..out_w).map(|x| (width - 1).min(x * width / out_w) * 3).collect();
    let mut out = Vec::with_capacity(out_w * out_h * 3);
    for y in 0..out_h {
        let row = (height - 1).min(y * height / out_h) * width * 3;
        for &col in &cols {
            out.extend_from_slice(&rgb[row + col..row + col + 3]);
        }
    }
    (out_w, out_h, out)
}

/// `_write_png`: IHDR, one IDAT, IEND, no filtering.
fn write_png(width: usize, height: usize, rgb: &[u8]) -> Vec<u8> {
    let mut raw = Vec::with_capacity(height * (width * 3 + 1));
    for y in 0..height {
        raw.push(0);
        raw.extend_from_slice(&rgb[y * width * 3..(y + 1) * width * 3]);
    }
    let chunk = |out: &mut Vec<u8>, tag: &[u8], data: &[u8]| {
        out.extend_from_slice(&(data.len() as u32).to_be_bytes());
        let mut both = tag.to_vec();
        both.extend_from_slice(data);
        out.extend_from_slice(&both);
        out.extend_from_slice(&deflate::crc32(&both).to_be_bytes());
    };
    let mut out = b"\x89PNG\r\n\x1a\n".to_vec();
    let mut ihdr = Vec::new();
    ihdr.extend_from_slice(&(width as u32).to_be_bytes());
    ihdr.extend_from_slice(&(height as u32).to_be_bytes());
    ihdr.extend_from_slice(&[8, 2, 0, 0, 0]);
    chunk(&mut out, b"IHDR", &ihdr);
    chunk(&mut out, b"IDAT", &deflate::zlib(&raw));
    chunk(&mut out, b"IEND", b"");
    out
}

/// `flag_images(path, [tag], {tag: government}, styles=styles)[tag]`: the
/// flag as a PNG data URI, or None.
pub fn flag_image(roots: &[String], tag: &str, government: &str,
                  styles: &FxMap<String, (String, bool)>) -> Option<String> {
    for suffix in flag_suffixes(government, styles) {
        let name = format!("{}{}.tga", tag, suffix);
        let found = roots.iter().map(|r| std::path::Path::new(r).join(&name))
            .find(|p| p.is_file());
        let found = match found {
            Some(f) => f,
            None => continue,
        };
        let image = std::fs::read(&found).ok().and_then(|b| read_tga(&b));
        if let Some((w, h, rgb)) = image {
            let (w, h, rgb) = shrink(w, h, rgb, 46);
            let mut uri = String::from("data:image/png;base64,");
            deflate::base64_into(&mut uri, &write_png(w, h, &rgb));
            return Some(uri);
        }
    }
    None
}
