// The campaign walked into the tables and the page: `walk_campaign`,
// `build_html`, `report.build_report`, `write_outputs` and `_say_summary`.
// Copyright (C) 2026 vic2tools
//
// This program is free software: you can redistribute it and/or modify it
// under the terms of the GNU Affero General Public License as published by the
// Free Software Foundation, either version 3 of the License, or (at your
// option) any later version. It is distributed WITHOUT ANY WARRANTY; without
// even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
// PURPOSE. See <https://www.gnu.org/licenses/> for the full text.
//
// The payload is written straight out as JSON, in the order Python built
// its dicts, rather than built as a tree first: it is thirty megabytes on a
// long campaign, and the order of every key is part of what is compared.

use crate::country::Stack;
use crate::engine::dates::{date_key, year_fraction};
use crate::engine::dump::{int_keyed, obj};
use crate::engine::{say, Run};
use crate::engine::finish::{escape_angles, Kept, Profile, Row, Spent, Val};
use crate::engine::tables::Tables;
use crate::jsonr::J;
use crate::engine::mapflags;
use crate::engine::market::{self, PriceRow, SnapRow};
use crate::engine::model::Meta;
use crate::names::{self, Sym};
use crate::omap::OMap;
use crate::fx::{FxMap, FxSet};
use crate::pyfmt::{push_csv_field, push_int, push_json_float, push_json_str, round};
use crate::engine::rules::{self, Mod};
use crate::engine::wars::{self, Book, Mapping};
use std::io::Write;










/// A save as the rest of the run keeps it: `(meta, nations)` trimmed.
pub struct Kept1 {
    pub meta: Meta,
    pub nations: Vec<Kept>,
    pub chunk: String,
}

/// {tag: {date: value}}, in first-appearance order.
type ByTag<V> = OMap<String, OMap<String, V>>;

/// `walk_campaign`'s answer.
struct Campaign {
    rows: Vec<Row>,
    ships: ByTag<Vec<(Sym, i64)>>,
    crews: ByTag<Vec<(Sym, f64)>>,
    brigades: ByTag<Vec<(Sym, i64)>>,
    techs: ByTag<Vec<String>>,
    pops: ByTag<Vec<(Sym, i64)>>,
    cultures: ByTag<Vec<(String, i64, i64)>>,
    religions: ByTag<Vec<(Sym, i64)>>,
    text: [Vec<String>; 6],
    naval_profiles: Vec<Profile>,
    naval_of: ByTag<usize>,
    supply: OMap<String, OMap<String, OMap<String, f64>>>,
    econ: Vec<(String, Vec<(String, String, f64, f64, f64, f64)>)>,
    parsed: Vec<Kept1>,
    book: Book,
}

fn add_table<V>(table: &mut ByTag<V>, date: &str, part: Vec<(String, V)>) {
    for (tag, v) in part {
        table.entry(tag, OMap::new).set(date.to_string(), v);
    }
}

fn walk(mut spent: Vec<Spent>) -> Campaign {
    // The war book takes only the wars, oldest save first, and nothing else
    // takes them: it is folded on a thread of its own beside the rest.
    let wars: Vec<Vec<crate::engine::model::War>> =
        spent.iter_mut().map(|s| std::mem::take(&mut s.meta.wars)).collect();
    std::thread::scope(|scope| {
        let book = scope.spawn(move || {
            let mut book = Book::default();
            for w in &wars {
                book.fold_save(w);
            }
            // Nothing needs the records once they are folded, and freeing
            // them (millions of small allocations) is slower than the rest
            // of the walk: a thread nothing joins does it, and the process
            // may end first, which only skips the work.
            std::thread::spawn(move || drop(wars));
            book
        });
        let mut c = walk_tables(spent);
        c.book = book.join().unwrap();
        c
    })
}

fn walk_tables(spent: Vec<Spent>) -> Campaign {
    let mut c = Campaign {
        rows: Vec::new(), ships: OMap::new(), crews: OMap::new(), brigades: OMap::new(),
        techs: OMap::new(), pops: OMap::new(), cultures: OMap::new(), religions: OMap::new(),
        text: Default::default(), naval_profiles: Vec::new(), naval_of: OMap::new(),
        supply: OMap::new(), econ: Vec::new(), parsed: Vec::new(), book: Book::default(),
    };
    let mut naval_index: FxMap<String, usize> = FxMap::default();
    for s in spent {
        let date = s.meta.date.clone();
        c.rows.extend(s.rows);
        add_table(&mut c.ships, &date, s.tables.ships);
        add_table(&mut c.crews, &date, s.tables.crews);
        add_table(&mut c.brigades, &date, s.tables.brigades);
        add_table(&mut c.techs, &date, s.tables.techs);
        add_table(&mut c.pops, &date, s.tables.pops);
        add_table(&mut c.cultures, &date, s.tables.cultures);
        add_table(&mut c.religions, &date, s.tables.religions);
        for (i, t) in s.text.into_iter().enumerate() {
            c.text[i].push(t);
        }
        for (tag, key, profile) in s.naval {
            let n = c.naval_profiles.len();
            let idx = *naval_index.entry(key).or_insert_with(|| n);
            if idx == n {
                c.naval_profiles.push(profile);
            }
            c.naval_of.entry(tag, OMap::new).set(date.clone(), idx);
        }
        for (good, tag, amount) in s.supply {
            c.supply.entry(good, OMap::new).entry(date.clone(), OMap::new).set(tag, amount);
        }
        c.econ.push((date.clone(), s.econ));
        let meta = s.meta;
        c.parsed.push(Kept1 { meta, nations: s.nations, chunk: s.chunk });
    }
    c
}

// ------------------------------------------------------------ the map

struct MapOut {
    json: String,
    chunks: String,
    derived: usize,
}

/// `build_map`, less its state chunks, which travel beside the payload.
/// `{province: [[date, name], ...]}`: each time the saves give a province (or,
/// with `states`, the state it is in) a different name from the one before,
/// starting from the mod's own. A state name of "" means the mod's own name is
/// back. Text that is plainly not a place name (GFM events park message text
/// in the same field) is dropped.
fn name_changes(m: &Mod, parsed: &[Kept1], states: bool) -> String {
    let place = |s: &str| !s.is_empty() && s.chars().count() <= 40
        && !s.contains(|c: char| ".,!?;:\"".contains(c));
    let base = |pid: i64| -> String {
        if states {
            m.province_regions.get(&pid).and_then(|r| m.state_names.get(r)).cloned().unwrap_or_default()
        } else {
            m.province_names.get(&pid).cloned().unwrap_or_default()
        }
    };
    let mut cur: std::collections::BTreeMap<i64, String> = std::collections::BTreeMap::new();
    let mut out: std::collections::BTreeMap<i64, Vec<(String, String)>> = std::collections::BTreeMap::new();
    for k in parsed {
        let list = if states { &k.meta.state_names } else { &k.meta.province_names };
        let mut now: FxMap<i64, &str> = FxMap::default();
        for (pid, n) in list {
            let s = names::text(*n);
            if place(s) {
                now.insert(*pid, s);
            }
        }
        let mut keys: Vec<i64> = now.keys().copied().collect();
        if states {
            keys.extend(cur.keys().copied().filter(|p| !now.contains_key(p)));
        }
        keys.sort_unstable();
        for pid in keys {
            let was = cur.get(&pid).cloned().unwrap_or_else(|| if states { String::new() } else { base(pid) });
            let next = match now.get(&pid) {
                Some(s) => s.to_string(),
                None if states => String::new(),
                None => continue,
            };
            if next == was {
                continue;
            }
            // A state name equal to the mod's own is the same as none.
            let shown = if states && next == base(pid) { String::new() } else { next.clone() };
            let before_shown = if states && was == base(pid) { String::new() } else { was.clone() };
            cur.insert(pid, next);
            if shown != before_shown {
                out.entry(pid).or_default().push((k.meta.date.clone(), shown));
            }
        }
    }
    let mut s = String::from("{");
    for (i, (pid, list)) in out.iter().enumerate() {
        if i > 0 {
            s.push(',');
        }
        s.push('"');
        s.push_str(&pid.to_string());
        s.push_str("\":[");
        for (j, (d, n)) in list.iter().enumerate() {
            if j > 0 {
                s.push(',');
            }
            s.push('[');
            push_json_str(&mut s, d);
            s.push(',');
            push_json_str(&mut s, n);
            s.push(']');
        }
        s.push(']');
    }
    s.push('}');
    s
}

fn build_map(m: &Mod, parsed: &[Kept1], scale: i64) -> Option<MapOut> {
    if m.path.is_empty() {
        return None;
    }
    let decoded;
    let (width, height, runs) = match &m.raster {
        Some((w, h, r)) => (*w, *h, r),
        None => {
            decoded = mapflags::province_raster(&m.map_bmp, &m.map_csv, scale);
            (decoded.0, decoded.1, &decoded.2)
        }
    };
    if width == 0 {
        return None;
    }
    let full_height = height * scale;
    let garrisoned: FxSet<i64> = parsed.iter()
        .flat_map(|k| k.nations.iter())
        .flat_map(|n| n.units_at.iter().map(|s| s.pid))
        .filter(|&p| p > 0)
        .collect();
    let mut spots: OMap<i64, [f64; 2]> = OMap::new();
    for (pid, x, y) in &m.positions {
        if !garrisoned.contains(pid) {
            continue;
        }
        spots.set(*pid, [round(x / scale as f64, 1), round((full_height as f64 - y) / scale as f64, 1)]);
    }
    let unanchored: FxSet<i64> = garrisoned.iter().copied().filter(|p| !spots.contains_key(p)).collect();
    let anchors = mapflags::province_anchors(width, runs, &unanchored);
    for (pid, xy) in anchors.iter() {
        spots.set(*pid, *xy);
    }
    let derived = unanchored.iter().filter(|p| spots.contains_key(*p)).count();

    crate::engine::phase("map: raster decoded, spots placed");
    let mut tagset: Vec<Sym> = {
        let seen: FxSet<Sym> = parsed.iter()
            .flat_map(|k| k.meta.province_owner.iter())
            .flat_map(|(_, o, c)| [*o, *c])
            .collect();
        seen.into_iter().collect()
    };
    tagset.sort_by(|a, b| names::cmp(*a, *b));
    let by_sym: FxMap<Sym, usize> = tagset.iter().enumerate().map(|(i, t)| (*t, i)).collect();
    let index: FxMap<&str, usize> = tagset.iter().enumerate().map(|(i, t)| (names::text(*t), i)).collect();

    let mut j = String::with_capacity(4 << 20);
    j.push_str("{\"w\":");
    push_int(&mut j, width);
    j.push_str(",\"h\":");
    push_int(&mut j, height);
    j.push_str(",\"scale\":");
    push_int(&mut j, scale);
    j.push_str(",\"derived\":");
    push_int(&mut j, derived as i64);
    j.push_str(",\"runs\":");
    push_json_str(&mut j, &mapflags::raster_text(runs));
    j.push_str(",\"tags\":");
    j.push('[');
    for (i, t) in tagset.iter().enumerate() {
        if i > 0 {
            j.push(',');
        }
        push_json_str(&mut j, names::text(*t));
    }
    j.push_str("],\"colours\":");
    obj(&mut j, tagset.iter().filter_map(|t| {
            let t = names::text(*t);
            m.colours.get(t).map(|c| (t, c))
        }),
        |o, c| push_json_str(o, c));
    // `govColours`: per save, the tags whose government has a colour of its
    // own that differs from the plain one -- `{date: {tag: "#rrggbb"}}`.
    j.push_str(",\"govColours\":{");
    {
        let mut firstd = true;
        for k in parsed {
            let mut row: Vec<(&str, &str)> = Vec::new();
            for n in &k.nations {
                if let Some(c) = m.gov_colours.get(n.tag.as_str()).and_then(|g| g.get(n.government.as_str())) {
                    if m.colours.get(n.tag.as_str()) != Some(c) && index.contains_key(n.tag.as_str()) {
                        row.push((n.tag.as_str(), c.as_str()));
                    }
                }
            }
            if row.is_empty() {
                continue;
            }
            if !firstd { j.push(','); }
            firstd = false;
            push_json_str(&mut j, &k.meta.date);
            j.push_str(":{");
            for (i, (t, c)) in row.iter().enumerate() {
                if i > 0 { j.push(','); }
                push_json_str(&mut j, t);
                j.push(':');
                push_json_str(&mut j, c);
            }
            j.push('}');
        }
    }
    j.push('}');
    j.push_str(",\"sea\":[");
    for (i, s) in m.sea.iter().enumerate() {
        if i > 0 {
            j.push(',');
        }
        push_int(&mut j, *s);
    }
    j.push_str("],\"spots\":");
    int_keyed(&mut j, &spots, |o, xy| {
        o.push('[');
        push_json_float(o, xy[0]);
        o.push(',');
        push_json_float(o, xy[1]);
        o.push(']');
    });
    // Where each owned province's city is drawn (positions.txt `city`), in the
    // same cell units as the spots, for the country map's city dots.
    let owned: FxSet<i64> = parsed.iter()
        .flat_map(|k| k.meta.province_owner.iter().map(|(p, _, _)| *p))
        .collect();
    let mut cities: OMap<i64, [f64; 2]> = OMap::new();
    for (pid, x, y) in &m.cities {
        if owned.contains(pid) {
            cities.set(*pid, [round(x / scale as f64, 1), round((full_height as f64 - y) / scale as f64, 1)]);
        }
    }
    j.push_str(",\"cities\":");
    int_keyed(&mut j, &cities, |o, xy| {
        o.push('[');
        push_json_float(o, xy[0]);
        o.push(',');
        push_json_float(o, xy[1]);
        o.push(']');
    });
    j.push_str(",\"names\":");
    // Every named province, not only those with a unit position: a mod that
    // adds provinces (GFM adds thousands) may not give the new ones one, and
    // they would show up as "province 3398" with a name sitting unused.
    let names: OMap<i64, &String> = m.province_names.iter().map(|(p, n)| (*p, n)).collect();
    int_keyed(&mut j, &names, |o, n| push_json_str(o, n));

    j.push_str(",\"owners\":[");
    // Province ids are small and dense, so each save's ledger is an array
    // by id: a later line for the same province wins, as in a dict, and
    // walking the ids in order is the sort.
    let top = parsed.iter().flat_map(|k| k.meta.province_owner.iter())
        .map(|(p, _, _)| *p).filter(|p| *p >= 0).max().unwrap_or(0) as usize;
    let mut previous: Vec<i32> = vec![-1; top + 1];
    let mut previous_any = false;
    let mut held: Vec<i32> = vec![-1; top + 1];
    let mut occ: Vec<i32> = vec![-1; top + 1];
    for (si, k) in parsed.iter().enumerate() {
        held.iter_mut().for_each(|h| *h = -1);
        occ.iter_mut().for_each(|h| *h = -1);
        let mut any = false;
        for (p, o, c) in &k.meta.province_owner {
            if *p < 0 {
                continue;
            }
            held[*p as usize] = by_sym[o] as i32;
            occ[*p as usize] = if c != o { by_sym[c] as i32 } else { -1 };
            any = true;
        }
        if si > 0 {
            j.push(',');
        }
        j.push_str("{\"date\":");
        push_json_str(&mut j, &k.meta.date);
        j.push_str(",\"base\":");
        j.push_str(if previous_any { "false" } else { "true" });
        j.push_str(",\"set\":\"");
        let mut first = true;
        for (pid, &h) in held.iter().enumerate() {
            if h >= 0 && previous[pid] != h {
                if !first {
                    j.push(',');
                }
                first = false;
                push_int(&mut j, pid as i64);
                j.push(':');
                push_int(&mut j, h as i64);
            }
        }
        j.push_str("\",\"clear\":\"");
        let mut first = true;
        for (pid, &h) in held.iter().enumerate() {
            if h < 0 && previous[pid] >= 0 {
                if !first {
                    j.push(',');
                }
                first = false;
                push_int(&mut j, pid as i64);
            }
        }
        j.push_str("\",\"occ\":\"");
        let mut first = true;
        for (pid, &c) in occ.iter().enumerate() {
            if c >= 0 {
                if !first {
                    j.push(',');
                }
                first = false;
                push_int(&mut j, pid as i64);
                j.push(':');
                push_int(&mut j, c as i64);
            }
        }
        j.push_str("\"}");
        std::mem::swap(&mut previous, &mut held);
        previous_any = any;
    }
    crate::engine::phase("map: owners");
    j.push_str("],\"capitals\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push(':');
        obj(&mut j, k.nations.iter().filter(|n| !n.capital.is_empty())
            .map(|n| (n.tag.as_str(), &n.capital)), |o, c| push_json_str(o, c));
    }
    // Who is whose subject, by save: [overlord, subject, kind] with the two
    // as indices into `tags`. A relation whose either end holds no land in
    // any save has nothing to draw and is left out.
    j.push_str("},\"subjects\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push_str(":[");
        let mut first = true;
        for (over, under, kind) in &k.meta.subjects {
            if let (Some(a), Some(b)) = (by_sym.get(over), by_sym.get(under)) {
                if !first {
                    j.push(',');
                }
                first = false;
                j.push('[');
                push_int(&mut j, *a as i64);
                j.push(',');
                push_int(&mut j, *b as i64);
                j.push(',');
                push_int(&mut j, *kind);
                j.push(']');
            }
        }
        j.push(']');
    }
    // What each owned province's people are, by save, for the map layers.
    // `layerWords` numbers the culture and religion names once (0 is "no
    // answer"); a save's rows then run five numbers to a province: its id,
    // its biggest culture and religion by that numbering, its people, and
    // literacy, culture share and religion share in thousandths, ten bits
    // each. The people and the rest travel apart because one number holding
    // both would be past what a JavaScript number keeps exactly.
    let mut words: OMap<Sym, usize> = OMap::new();
    words.set(names::intern(b""), 0);
    for k in parsed.iter() {
        for (_, c, r, _) in &k.meta.province_layers {
            for w in [*c, *r] {
                if !words.contains_key(&w) {
                    let n = words.len();
                    words.set(w, n);
                }
            }
        }
    }
    j.push_str("},\"layerWords\":[");
    for (i, (w, _)) in words.iter().enumerate() {
        if i > 0 {
            j.push(',');
        }
        push_json_str(&mut j, names::text(*w));
    }
    // `cultureColours`: the colour the mod's cultures.txt gives each culture
    // that leads a province somewhere in these saves.
    j.push_str("],\"cultureColours\":{");
    {
        let mut first = true;
        for (w, _) in words.iter() {
            if let Some(c) = m.culture_colours.get(names::text(*w)) {
                if !first { j.push(','); }
                first = false;
                push_json_str(&mut j, names::text(*w));
                j.push(':');
                push_json_str(&mut j, c);
            }
        }
    }
    j.push_str("},\"provinceLayers\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push_str(":[");
        for (i, (pid, c, r, packed)) in k.meta.province_layers.iter().enumerate() {
            if i > 0 {
                j.push(',');
            }
            push_int(&mut j, *pid);
            j.push(',');
            push_int(&mut j, *words.get(c).unwrap_or(&0) as i64);
            j.push(',');
            push_int(&mut j, *words.get(r).unwrap_or(&0) as i64);
            j.push(',');
            push_int(&mut j, packed >> 30);
            j.push(',');
            push_int(&mut j, packed & ((1 << 30) - 1));
        }
        j.push(']');
    }
    // The same provinces' railroad, fort and state factory levels, four to a
    // province, by save: for the layers that are not about people.
    j.push_str("},\"provinceExtra\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push_str(":[");
        for (i, (pid, rail, fort, fac)) in k.meta.province_extra.iter().enumerate() {
            if i > 0 {
                j.push(',');
            }
            push_int(&mut j, *pid);
            j.push(',');
            push_int(&mut j, *rail);
            j.push(',');
            push_int(&mut j, *fort);
            j.push(',');
            push_int(&mut j, *fac);
        }
        j.push(']');
    }
    // What each province made in a day, and what its state's factories did:
    // three to a province, by save, in hundredths.
    j.push_str("},\"provinceOutput\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push_str(":[");
        for (i, (pid, made, fac)) in k.meta.province_output.iter().enumerate() {
            if i > 0 {
                j.push(',');
            }
            push_int(&mut j, *pid);
            j.push(',');
            push_int(&mut j, *made);
            j.push(',');
            push_int(&mut j, *fac);
        }
        j.push(']');
    }
    // Each owned province's people by ideology, in thousandths: the
    // province, then `ideologyCount` shares, ideology number 1 first.
    let ideo_n = parsed.iter()
        .flat_map(|k| k.meta.province_ideology.iter().map(|(_, v)| v.len()))
        .max().unwrap_or(0);
    j.push_str(&format!("}},\"ideologyCount\":{},\"provinceIdeology\":{{", ideo_n));
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push_str(":[");
        let mut first = true;
        for (pid, shares) in k.meta.province_ideology.iter() {
            if shares.is_empty() {
                continue;
            }
            if !first {
                j.push(',');
            }
            first = false;
            push_int(&mut j, *pid);
            for n in 0..ideo_n {
                j.push(',');
                push_int(&mut j, shares.get(n).copied().unwrap_or(0));
            }
        }
        j.push(']');
    }
    j.push_str("},\"populationStates\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push_str(":{}");
    }
    j.push('}');
    // The state chunks: kept apart for the page, spliced in for `--split`.
    let mut chunks = String::from("[");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            chunks.push(',');
        }
        chunks.push('[');
        push_json_str(&mut chunks, &k.meta.date);
        chunks.push(',');
        push_json_str(&mut chunks, &k.chunk);
        chunks.push(']');
    }
    chunks.push(']');
    j.push_str("\u{0}CHUNKS\u{0}");
    j.push_str(",\"provinceRegions\":");
    int_keyed(&mut j, &m.province_regions, |o, r| push_json_str(o, r));
    j.push_str(",\"stateNames\":");
    m.state_names_j.write(&mut j);
    // What the saves call provinces and states, where it differs from the
    // mod's own names: GFM renames them by who owns them, so the name belongs
    // to a date, not to the map.
    j.push_str(",\"provinceNameChanges\":");
    j.push_str(&name_changes(m, parsed, false));
    j.push_str(",\"stateNameChanges\":");
    j.push_str(&name_changes(m, parsed, true));
    crate::engine::phase("map: capitals");
    j.push_str(",\"armies\":{");
    for (si, k) in parsed.iter().enumerate() {
        if si > 0 {
            j.push(',');
        }
        push_json_str(&mut j, &k.meta.date);
        j.push(':');
        let mut here: OMap<i64, String> = OMap::new();
        for nat in &k.nations {
            for types in Stack::provinces(&nat.units_at) {
                let pid = &types[0].pid;
                if *pid <= 0 {
                    continue;
                }
                let total: i64 = types.iter().map(|s| s.n).sum();
                if total == 0 {
                    continue;
                }
                let mut ranked: Vec<&Stack> = types.iter().collect();
                ranked.sort_by(|a, b| b.n.cmp(&a.n));
                let mut e = String::from("[");
                push_int(&mut e, index.get(nat.tag.as_str()).map(|i| *i as i64).unwrap_or(-1));
                e.push(',');
                push_int(&mut e, total);
                e.push(',');
                push_json_str(&mut e, &ranked.iter()
                    .map(|s| format!("{}:{}", names::text(s.kind), s.n))
                    .collect::<Vec<_>>().join(";"));
                e.push(',');
                push_int(&mut e, types.iter().map(|s| s.men).sum());
                e.push(',');
                push_json_str(&mut e, &ranked.iter()
                    .map(|s| format!("{}:{}", names::text(s.kind), s.men))
                    .collect::<Vec<_>>().join(";"));
                e.push(']');
                let slot = here.entry(*pid, String::new);
                if !slot.is_empty() {
                    slot.push(',');
                }
                slot.push_str(&e);
            }
        }
        int_keyed(&mut j, &here, |o, v| {
            o.push('[');
            o.push_str(v);
            o.push(']');
        });
    }
    j.push_str("},\"regimentSize\":");
    let size = match m.define("POP_SIZE_PER_REGIMENT") {
        Some(v) if v != 0.0 => v as i64,
        _ => 3000,
    };
    push_int(&mut j, size);
    j.push('}');
    Some(MapOut { json: j, chunks, derived })
}

// ------------------------------------------------------------ the rest

/// `build_succession(parsed, formations)`.
fn succession(parsed: &[Kept1], m: &Mod) -> String {
    struct Ledger<'a> {
        date: &'a str,
        book: &'a [(i64, Sym, Sym)],
        owners: FxSet<Sym>,
        home: FxMap<&'a str, (&'a str, FxSet<&'a str>)>,
    }
    let ledgers: Vec<Ledger> = parsed.iter().map(|k| {
        let owners = k.meta.province_owner.iter().map(|(_, o, _)| *o)
            .filter(|o| !o.is_empty()).collect();
        let home = k.nations.iter().map(|n| {
            let mut acc: FxSet<&str> = n.accepted_cultures.iter().map(|s| names::text(*s)).collect();
            acc.insert(names::text(n.primary_culture));
            (n.tag.as_str(), (names::text(n.primary_culture), acc))
        }).collect();
        Ledger { date: &k.meta.date, book: &k.meta.province_owner, owners, home }
    }).collect();
    let holdings = |book: &[(i64, Sym, Sym)], tags: &[Sym]| -> FxMap<Sym, FxSet<i64>> {
        let mut held: FxMap<Sym, FxSet<i64>> = tags.iter().map(|t| (*t, FxSet::default())).collect();
        for (pid, o, _) in book {
            if let Some(s) = held.get_mut(o) {
                s.insert(*pid);
            }
        }
        held
    };
    let mut out = String::from("{");
    let mut first = true;
    for pair in ledgers.windows(2) {
        let (was, now_l) = (&pair[0], &pair[1]);
        let mut appeared: Vec<Sym> = now_l.owners.iter().filter(|o| !was.owners.contains(*o)).copied().collect();
        if appeared.is_empty() {
            continue;
        }
        appeared.sort_by(|a, b| names::cmp(*a, *b));
        let mut vanished: Vec<Sym> = was.owners.iter().filter(|o| !now_l.owners.contains(*o)).copied().collect();
        vanished.sort_by(|a, b| names::cmp(*a, *b));
        let now = holdings(now_l.book, &appeared);
        let before = holdings(was.book, &vanished);
        for tag in &appeared {
            let land = &now[tag];
            let tag_text = names::text(*tag);
            if land.is_empty() {
                continue;
            }
            let empty = FxSet::default();
            let accepts = now_l.home.get(tag_text).map(|h| &h.1).unwrap_or(&empty);
            let declared = m.formations.get(tag_text);
            let mut came: Vec<(String, f64, i64)> = Vec::new();
            for old in &vanished {
                let shared = before[old].intersection(land).count();
                if shared == 0 {
                    continue;
                }
                if (shared as f64) / (before[old].len() as f64) < 0.5 {
                    continue;
                }
                let old_text = names::text(*old);
                let by_decision = declared.is_some_and(|d| d.contains(old_text));
                let mine = was.home.get(old_text).map(|h| h.0).unwrap_or("");
                if !by_decision && (mine.is_empty() || !accepts.contains(mine)) {
                    continue;
                }
                came.push((old_text.to_string(), round(shared as f64 / land.len() as f64, 4),
                           by_decision as i64));
            }
            if !came.is_empty() {
                came.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
                if !first {
                    out.push(',');
                }
                first = false;
                push_json_str(&mut out, tag_text);
                out.push_str(":{\"date\":");
                push_json_str(&mut out, now_l.date);
                out.push_str(",\"from\":[");
                for (i, (t, share, d)) in came.iter().enumerate() {
                    if i > 0 {
                        out.push(',');
                    }
                    out.push('[');
                    push_json_str(&mut out, t);
                    out.push(',');
                    push_json_float(&mut out, *share);
                    out.push(',');
                    push_int(&mut out, *d);
                    out.push(']');
                }
                out.push_str("]}");
            }
        }
    }
    out.push('}');
    out
}

/// `diplomacy`: for each save that lists any, the alliances in force, the
/// casus belli held and the reparations owed, by tag --
/// `{date: {"alliance": [[a, b]], "cb": [[holder, target, type]], "rep": [[payee, payer]]}}`.
///
/// An alliance whose lapse date has passed by the save's own date is not in
/// force and is left out; a pair listed twice, or from either side, is one.
/// The `nocasusbelli` entries the game writes are not a casus belli and are
/// left out too. Subjects are not here: `map.subjects` has them.
fn diplomacy(parsed: &[Kept1]) -> String {
    let mut out = String::from("{");
    let mut first_date = true;
    for k in parsed {
        if k.meta.pacts.is_empty() {
            continue;
        }
        let now = year_fraction(&k.meta.date);
        let (mut alliance, mut cb, mut rep): (Vec<(Sym, Sym)>, Vec<(Sym, Sym, Sym)>, Vec<(Sym, Sym)>) =
            (Vec::new(), Vec::new(), Vec::new());
        for (kind, a, b, what) in &k.meta.pacts {
            match names::text(*kind) {
                "alliance" => {
                    let ends = names::text(*what);
                    if !ends.is_empty() && year_fraction(ends) <= now {
                        continue;
                    }
                    let pair = if names::cmp(*a, *b) == std::cmp::Ordering::Greater { (*b, *a) } else { (*a, *b) };
                    if !alliance.contains(&pair) {
                        alliance.push(pair);
                    }
                }
                "casus_belli" => {
                    if names::text(*what) == "nocasusbelli" {
                        continue;
                    }
                    let one = (*a, *b, *what);
                    if !cb.contains(&one) {
                        cb.push(one);
                    }
                }
                "reparations" => {
                    if !rep.contains(&(*a, *b)) {
                        rep.push((*a, *b));
                    }
                }
                _ => {}
            }
        }
        if !first_date {
            out.push(',');
        }
        first_date = false;
        push_json_str(&mut out, &k.meta.date);
        out.push_str(":{\"alliance\":[");
        for (i, (a, b)) in alliance.iter().enumerate() {
            if i > 0 {
                out.push(',');
            }
            out.push('[');
            push_json_str(&mut out, names::text(*a));
            out.push(',');
            push_json_str(&mut out, names::text(*b));
            out.push(']');
        }
        out.push_str("],\"cb\":[");
        for (i, (a, b, t)) in cb.iter().enumerate() {
            if i > 0 {
                out.push(',');
            }
            out.push('[');
            push_json_str(&mut out, names::text(*a));
            out.push(',');
            push_json_str(&mut out, names::text(*b));
            out.push(',');
            push_json_str(&mut out, names::text(*t));
            out.push(']');
        }
        out.push_str("],\"rep\":[");
        for (i, (a, b)) in rep.iter().enumerate() {
            if i > 0 {
                out.push(',');
            }
            out.push('[');
            push_json_str(&mut out, names::text(*a));
            out.push(',');
            push_json_str(&mut out, names::text(*b));
            out.push(']');
        }
        out.push_str("]}");
    }
    out.push('}');
    out
}

/// The payload's `industry` section: what the saves say about single
/// factories, what each province's RGO makes and how many work it, and who
/// works where, by pop type. `null` when no save held any of it (a save read
/// by the token walk, which does not read factories, has none).
///
/// Names are numbers into four lists given once (`goods`, `buildings`,
/// `popTypes`, `owners`); every row is flat, by save date:
///   rgo     province, good, workers
///   plants  state's first province, owner, building, level, workers,
///           the day's income in hundredths, subsidised (0/1)
///   jobs    owner, pop type, employed in its RGOs, employed in its factories
/// `check[date]` is [records that named a pop the province has, records that
/// did not]; the second number is not small only if the pop types were
/// numbered wrongly.
fn industry(parsed: &[Kept1]) -> String {
    let mut goods: Vec<Sym> = Vec::new();
    let mut buildings: Vec<Sym> = Vec::new();
    let mut kinds: Vec<Sym> = Vec::new();
    let mut owners: Vec<Sym> = Vec::new();
    fn at(list: &mut Vec<Sym>, s: Sym) -> i64 {
        match list.iter().position(|x| *x == s) {
            Some(i) => i as i64,
            None => {
                list.push(s);
                list.len() as i64 - 1
            }
        }
    }
    let (mut rgo, mut plants, mut jobs, mut check) =
        (String::new(), String::new(), String::new(), String::new());
    let (mut r_n, mut p_n, mut j_n) = (0, 0, 0);
    for k in parsed {
        let m = &k.meta;
        if m.province_rgo.is_empty() && m.plants.is_empty() && m.jobs.is_empty() {
            continue;
        }
        if r_n > 0 { rgo.push(','); }
        if p_n > 0 { plants.push(','); }
        if j_n > 0 { jobs.push(','); }
        if r_n > 0 { check.push(','); }
        r_n += 1;
        p_n += 1;
        j_n += 1;
        push_json_str(&mut rgo, &m.date);
        push_json_str(&mut plants, &m.date);
        push_json_str(&mut jobs, &m.date);
        push_json_str(&mut check, &m.date);
        rgo.push_str(":[");
        for (i, (pid, g, w)) in m.province_rgo.iter().enumerate() {
            if i > 0 { rgo.push(','); }
            push_int(&mut rgo, *pid);
            rgo.push(',');
            push_int(&mut rgo, at(&mut goods, *g));
            rgo.push(',');
            push_int(&mut rgo, *w);
        }
        rgo.push(']');
        plants.push_str(":[");
        for (i, (o, p)) in m.plants.iter().enumerate() {
            if i > 0 { plants.push(','); }
            for (n, v) in [p.province, at(&mut owners, *o), at(&mut buildings, p.kind), p.level,
                           p.workers, p.income, p.subsidised].iter().enumerate() {
                if n > 0 { plants.push(','); }
                push_int(&mut plants, *v);
            }
        }
        plants.push(']');
        jobs.push_str(":[");
        for (i, (o, t, a, b)) in m.jobs.iter().enumerate() {
            if i > 0 { jobs.push(','); }
            for (n, v) in [at(&mut owners, *o), at(&mut kinds, *t), *a, *b].iter().enumerate() {
                if n > 0 { jobs.push(','); }
                push_int(&mut jobs, *v);
            }
        }
        jobs.push(']');
        check.push_str(&format!(":[{},{}]", m.job_ok, m.job_bad));
    }
    if r_n == 0 {
        return String::from("null");
    }
    let list = |l: &[Sym]| {
        let mut o = String::from("[");
        for (i, s) in l.iter().enumerate() {
            if i > 0 { o.push(','); }
            push_json_str(&mut o, names::text(*s));
        }
        o.push(']');
        o
    };
    format!("{{\"goods\":{},\"buildings\":{},\"popTypes\":{},\"owners\":{},\"check\":{{{}}},\"rgo\":{{{}}},\"plants\":{{{}}},\"jobs\":{{{}}}}}",
            list(&goods), list(&buildings), list(&kinds), list(&owners), check, rgo, plants, jobs)
}

/// The payload's `trade` section: for every save and nation, whether it is civilized, its sphere of
/// influence, and per good what it made, asked for and sold at home. `null` when no save held any.
///
/// `goods` names the goods once; a row is [tag, civilized, [sphere tags], [good, made, asked, sold, ...]]
/// with the amounts in hundredths of a unit.
fn trade(parsed: &[Kept1]) -> String {
    let mut goods: Vec<Sym> = Vec::new();
    let mut rows = String::new();
    let mut n_dates = 0;
    for k in parsed {
        let meta = &k.meta;
        if !meta.politics.iter().any(|p| !p.trade.is_empty()) {
            continue;
        }
        if n_dates > 0 { rows.push(','); }
        n_dates += 1;
        push_json_str(&mut rows, &meta.date);
        rows.push_str(":[");
        let mut first = true;
        for p in &meta.politics {
            if p.trade.is_empty() && p.sphere.is_empty() {
                continue;
            }
            if !first { rows.push(','); }
            first = false;
            rows.push('[');
            push_json_str(&mut rows, names::text(p.tag));
            rows.push(',');
            push_int(&mut rows, p.civilized);
            rows.push_str(",[");
            for (j, s) in p.sphere.iter().enumerate() {
                if j > 0 { rows.push(','); }
                push_json_str(&mut rows, names::text(*s));
            }
            rows.push_str("],[");
            for (j, (good, made, asked, sold)) in p.trade.iter().enumerate() {
                if j > 0 { rows.push(','); }
                let at = match goods.iter().position(|x| x == good) {
                    Some(i) => i,
                    None => {
                        goods.push(*good);
                        goods.len() - 1
                    }
                };
                push_int(&mut rows, at as i64);
                for v in [made, asked, sold] {
                    rows.push(',');
                    push_int(&mut rows, (v * 100.0).round() as i64);
                }
            }
            rows.push_str("]]");
        }
        rows.push(']');
    }
    if n_dates == 0 {
        return String::from("null");
    }
    let mut list = String::from("[");
    for (i, g) in goods.iter().enumerate() {
        if i > 0 { list.push(','); }
        push_json_str(&mut list, names::text(*g));
    }
    list.push(']');
    format!("{{\"goods\":{},\"rows\":{{{}}}}}", list, rows)
}

/// The payload's `politics` section: for every save and every nation with land or people, its voting
/// laws, the upper house its last election gave it, its ruling party and how many people stand where
/// the laws put them. `null` when no save held any (a save read by the token walk has none).
///
/// Names are numbers into three lists given once (`words`: the laws and dates, `ideologies`, `kinds`:
/// pop types); every row is one nation, by save date:
///   [tag, ruling party number, last election, vote franchise, citizens' rights, upper house
///    composition, voting system, political parties law (the last five and the date as `words`),
///    [active party numbers], [ideology, share in ten-thousandths, ...], [pop type, class, people, ...]]
/// class: 0 the nation's primary culture, 1 an accepted culture, 2 any other.
fn politics(parsed: &[Kept1], m: &Mod, t: &Tables) -> String {
    let mut words: Vec<Sym> = Vec::new();
    let mut ideos: Vec<Sym> = Vec::new();
    let mut kinds: Vec<Sym> = Vec::new();
    fn at(list: &mut Vec<Sym>, s: Sym) -> i64 {
        match list.iter().position(|x| *x == s) {
            Some(i) => i as i64,
            None => {
                list.push(s);
                list.len() as i64 - 1
            }
        }
    }
    let mut rows = String::new();
    let mut n_dates = 0;
    for k in parsed {
        let m = &k.meta;
        if m.politics.is_empty() {
            continue;
        }
        if n_dates > 0 { rows.push(','); }
        n_dates += 1;
        push_json_str(&mut rows, &m.date);
        rows.push_str(":[");
        for (i, p) in m.politics.iter().enumerate() {
            if i > 0 { rows.push(','); }
            rows.push('[');
            push_json_str(&mut rows, names::text(p.tag));
            for v in [p.ruling, at(&mut words, p.election), at(&mut words, p.franchise), at(&mut words, p.citizens),
                      at(&mut words, p.composition), at(&mut words, p.system), at(&mut words, p.ballots)] {
                rows.push(',');
                push_int(&mut rows, v);
            }
            rows.push_str(",[");
            for (j, a) in p.active.iter().enumerate() {
                if j > 0 { rows.push(','); }
                push_int(&mut rows, *a);
            }
            rows.push_str("],[");
            for (j, (ideo, share)) in p.upper.iter().enumerate() {
                if j > 0 { rows.push(','); }
                push_int(&mut rows, at(&mut ideos, *ideo));
                rows.push(',');
                push_int(&mut rows, (share * 10000.0).round() as i64);
            }
            rows.push_str("],[");
            for (j, (kind, class, size)) in p.pops.iter().enumerate() {
                if j > 0 { rows.push(','); }
                push_int(&mut rows, at(&mut kinds, *kind));
                rows.push(',');
                push_int(&mut rows, *class);
                rows.push(',');
                push_int(&mut rows, *size);
            }
            rows.push_str("]]");
        }
        rows.push(']');
    }
    if n_dates == 0 {
        return String::from("null");
    }
    // The stratum of each pop type the saves held, as the mod's poptypes say, else as the game's do.
    let mut layers = String::from("[");
    for (i, k) in kinds.iter().enumerate() {
        if i > 0 { layers.push(','); }
        let name = names::text(*k);
        let stratum = match m.strata.get(name) {
            Some(s) => s.as_str(),
            None => t.strata.iter().find(|(_, v)| v.iter().any(|x| x == name)).map(|(n, _)| n.as_str()).unwrap_or(""),
        };
        push_json_str(&mut layers, stratum);
    }
    layers.push(']');
    let list = |l: &[Sym]| {
        let mut o = String::from("[");
        for (i, s) in l.iter().enumerate() {
            if i > 0 { o.push(','); }
            push_json_str(&mut o, names::text(*s));
        }
        o.push(']');
        o
    };
    format!("{{\"words\":{},\"ideologies\":{},\"kinds\":{},\"strata\":{},\"rows\":{{{}}}}}", list(&words), list(&ideos), list(&kinds), layers, rows)
}

/// `name_for(tag, government, localisation)`.
fn name_for(tag: &str, government: &str, m: &Mod) -> String {
    if !government.is_empty() {
        if let Some(s) = m.localisation.get(&format!("{}_{}", tag, government)) {
            if !s.is_empty() {
                return s.clone();
            }
        }
    }
    match m.localisation.get(tag) {
        Some(s) if !s.is_empty() => s.clone(),
        _ => tag.to_string(),
    }
}

/// The flag a nation flies under this government and ruling party: (the key the report knows it by, the picture).
/// Looked up once for each combination.
fn flag_for(m: &Mod, memo: &mut FxMap<String, Option<(String, String)>>, tag: &str, gov: &str, ruling: i64)
            -> Option<(String, String)> {
    let ideology = if ruling >= 1 {
        m.party_ideologies.get(ruling as usize - 1).map(|s| s.as_str()).unwrap_or("")
    } else {
        ""
    };
    let id = format!("{}\u{1}{}\u{1}{}", tag, gov, ideology);
    if let Some(hit) = memo.get(&id) {
        return hit.clone();
    }
    let out = mapflags::flag_pick(&m.flag_roots, tag, gov, &m.flag_styles, ideology).map(|(used, replaced, uri)| {
        let suffix = if replaced { used } else { mapflags::flag_suffixes(gov, &m.flag_styles)[0].clone() };
        (format!("{}|{}", tag, if suffix.is_empty() { "base" } else { suffix.as_str() }), uri)
    });
    memo.insert(id, out.clone());
    out
}

/// `flags_for(mod, parsed, war_book)`: (greatPowers JSON, flags JSON).
fn flags_for(m: &Mod, parsed: &[Kept1], book: &Book) -> (String, String, String, Vec<String>) {
    if m.country_order.is_empty() {
        return ("{}".into(), "{}".into(), "{}".into(), Vec::new());
    }
    let mut flags: OMap<String, String> = OMap::new();
    let mut memo: FxMap<String, Option<(String, String)>> = FxMap::default();
    let mut gp = String::from("{");
    let mut first = true;
    for k in parsed {
        let picks = rules::great_powers(&k.meta, m);
        if picks.is_empty() {
            continue;
        }
        let mut row = String::from("[");
        for (i, tag) in picks.iter().enumerate() {
            let (gov, ruling) = k.nations.iter().find(|n| &n.tag == tag).map(|n| (n.government.as_str(), n.ruling)).unwrap_or(("", 0));
            let suffix = mapflags::flag_suffixes(gov, &m.flag_styles)[0].clone();
            let mut key = format!("{}|{}", tag, if suffix.is_empty() { "base" } else { suffix.as_str() });
            if let Some((picked, uri)) = flag_for(m, &mut memo, tag, gov, ruling) {
                if !flags.contains_key(&picked) {
                    flags.set(picked.clone(), uri);
                }
                key = picked;
            }
            if i > 0 {
                row.push(',');
            }
            row.push('[');
            push_json_str(&mut row, tag);
            row.push(',');
            push_json_str(&mut row, &key);
            row.push(']');
        }
        row.push(']');
        if !first {
            gp.push(',');
        }
        first = false;
        push_json_str(&mut gp, &k.meta.date);
        gp.push(':');
        gp.push_str(&row);
    }
    gp.push('}');
    // Everyone else flies one flag for the whole report: the one their
    // government in the last save that holds them calls for, not the plain
    // flag a nation with no government to ask would get.
    //
    // That is every nation in every save, not only the great powers and the
    // nations that fought. The page looks a nation's flag up here wherever it
    // shows one -- the country page, the tables, the maps -- and a nation with
    // no entry gets a swatch of its colour in the flag's place, which is what a
    // peaceful country like La Plata showed. The war fighters come first so
    // their flags are in the report in the same order as before.
    let mut last_gov: FxMap<&str, (&str, i64)> = FxMap::default();
    let mut order: Vec<&str> = Vec::new();
    for k in parsed {
        for n in &k.nations {
            if last_gov.insert(n.tag.as_str(), (n.government.as_str(), n.ruling)).is_none() {
                order.push(n.tag.as_str());
            }
        }
    }
    let fighters = wars::fighters(book);
    for tag in fighters.iter().map(|t| t.as_str()).chain(order.iter().copied()) {
        let key = format!("{}|", tag);
        if !flags.contains_key(&key) {
            let (gov, ruling) = last_gov.get(tag).copied().unwrap_or(("", 0));
            if let Some((_, uri)) = flag_for(m, &mut memo, tag, gov, ruling) {
                flags.set(key, uri);
            }
        }
    }
    // The flag each nation flew at each save: the report's `tag|` flag is the
    // last one, which would put the Soviet flag on Russia in 1830. Only a nation
    // whose flag changed gets an entry; the rest keep the one flag.
    let mut hist: std::collections::BTreeMap<&str, Vec<(&str, String)>> = std::collections::BTreeMap::new();
    for k in parsed {
        for n in &k.nations {
            if let Some((key, uri)) = flag_for(m, &mut memo, &n.tag, &n.government, n.ruling) {
                if !flags.contains_key(&key) {
                    flags.set(key.clone(), uri);
                }
                hist.entry(n.tag.as_str()).or_default().push((k.meta.date.as_str(), key));
            }
        }
    }
    let mut hj = String::from("{");
    let mut firstt = true;
    for (tag, list) in &hist {
        if list.iter().all(|(_, k)| *k == list[0].1) {
            continue;
        }
        if !firstt {
            hj.push(',');
        }
        firstt = false;
        push_json_str(&mut hj, tag);
        hj.push_str(":{");
        for (i, (d, k)) in list.iter().enumerate() {
            if i > 0 {
                hj.push(',');
            }
            push_json_str(&mut hj, d);
            hj.push(':');
            push_json_str(&mut hj, k);
        }
        hj.push('}');
    }
    hj.push('}');
    // Nations left with no flag at all, and why: no file, or one that cannot be read.
    let mut missing: Vec<String> = Vec::new();
    for tag in order.iter().copied() {
        if !flags.contains_key(&format!("{}|", tag)) {
            let gov = last_gov.get(tag).map(|g| g.0).unwrap_or("");
            missing.push(format!("{}: {}", tag, mapflags::flag_problem(&m.flag_roots, tag, gov, &m.flag_styles)));
        }
    }
    let mut fj = String::new();
    obj(&mut fj, flags.iter().map(|(k, v)| (k.as_str(), v)), |o, v| push_json_str(o, v));
    (gp, fj, hj, missing)
}

pub fn growth_series(readings: &[(&str, Option<f64>)], span: f64) -> OMap<String, f64> {
    let mut out = OMap::new();
    let mut anchor: Option<(&str, f64)> = None;
    for &(date, value) in readings {
        let value = match value {
            Some(v) if v > 0.0 => v,
            _ => continue,
        };
        if let Some((adate, avalue)) = anchor {
            let gap = year_fraction(date) - year_fraction(adate);
            if gap >= span {
                out.set(date.to_string(),
                        round(((value / avalue).powf(1.0 / gap) - 1.0) * 100.0, 4));
                anchor = Some((date, value));
            }
            continue;
        }
        anchor = Some((date, value));
    }
    out
}

pub fn gain_series(readings: &[(&str, Option<f64>)]) -> OMap<String, f64> {
    let mut out = OMap::new();
    let mut last: Option<f64> = None;
    for &(date, value) in readings {
        let value = match value {
            Some(v) => v,
            None => continue,
        };
        if let Some(l) = last {
            out.set(date.to_string(), round(value - l, 4));
        }
        last = Some(value);
    }
    out
}

fn str_array(out: &mut String, v: impl Iterator<Item = impl AsRef<str>>) {
    out.push('[');
    for (i, s) in v.enumerate() {
        if i > 0 {
            out.push(',');
        }
        push_json_str(out, s.as_ref());
    }
    out.push(']');
}

fn float_array(out: &mut String, v: impl Iterator<Item = f64>) {
    out.push('[');
    for (i, x) in v.enumerate() {
        if i > 0 {
            out.push(',');
        }
        push_json_float(out, x);
    }
    out.push(']');
}

/// `html.escape(s)`.
fn html_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    for c in s.chars() {
        match c {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#x27;"),
            c => out.push(c),
        }
    }
    out
}

/// One CSV file: its heading, then `body`. False when it could not be
/// opened for writing (a table open in Excel, on Windows).
fn write_table(path: &std::path::Path, columns: &[&str], body: impl FnOnce(&mut dyn Write) -> std::io::Result<()>) -> Result<(), std::io::Error> {
    let f = std::fs::File::create(path)?;
    let mut w = std::io::BufWriter::with_capacity(1 << 20, f);
    let mut head = String::new();
    for (i, c) in columns.iter().enumerate() {
        if i > 0 {
            head.push(',');
        }
        push_csv_field(&mut head, c);
    }
    head.push_str("\r\n");
    w.write_all(head.as_bytes())?;
    body(&mut w)?;
    w.flush()
}

/// Whether a table could not be opened because something else holds it:
/// Python's `PermissionError`. On Windows that is a sharing or lock
/// violation as well as a denied access -- a table open in Excel fails with
/// the first (32), which Rust does not call `PermissionDenied`, and which
/// Python's C runtime reports as `EACCES`.
fn held_elsewhere(e: &std::io::Error) -> bool {
    if e.kind() == std::io::ErrorKind::PermissionDenied {
        return true;
    }
    cfg!(windows) && matches!(e.raw_os_error(), Some(32) | Some(33))
}

/// Every CSV table: (the paths written, the paths refused, what else failed).
/// A failure is said by the caller once the page is on disk, rather than
/// ending the process from this thread while the page is being written.
fn write_outputs(out: &str, c: &Campaign, prices: &[PriceRow], snaps: &[SnapRow],
                 t: &Tables) -> (Vec<String>, Vec<String>, Vec<String>) {
    let mut paths = Vec::new();
    let mut refused = Vec::new();
    let mut failed = Vec::new();
    // `per_save[:1] + [prices, snapshot] + per_save[1:]`, as `write_outputs` orders them.
    let mut order: Vec<(usize, &str, &Vec<String>)> = vec![(0, &t.per_save[0].0, &t.per_save[0].1),
        (100, "prices.csv", &t.price_columns), (101, "market_snapshot.csv", &t.snapshot_columns)];
    for (k, (name, cols)) in t.per_save.iter().enumerate().skip(1) {
        order.push((k, name, cols));
    }
    for (k, name, cols) in order {
        let refs: Vec<&str> = cols.iter().map(|s| s.as_str()).collect();
        let path = std::path::Path::new(out).join(name);
        let got = write_table(&path, &refs, |w| {
            match k {
                100 => {
                    let mut s = String::with_capacity(1 << 20);
                    for (d, y, g, cat, p) in prices {
                        let vals = [Val::S(d), Val::S(y), Val::S(g), Val::S(cat), Val::F(*p)];
                        line(&mut s, &vals);
                        if s.len() > 1 << 20 {
                            w.write_all(s.as_bytes())?;
                            s.clear();
                        }
                    }
                    w.write_all(s.as_bytes())
                }
                101 => {
                    let mut s = String::with_capacity(1 << 20);
                    for r in snaps {
                        let vals = [Val::S(&r.date), Val::S(&r.year), Val::S(&r.good),
                                    Val::S(r.category), Val::F(r.price), Val::F(r.world_pool),
                                    Val::F(r.supply), Val::F(r.demand), Val::F(r.real_demand),
                                    Val::F(r.actual_sold), Val::I(r.discovered)];
                        line(&mut s, &vals);
                    }
                    w.write_all(s.as_bytes())
                }
                k => {
                    for chunk in &c.text[k] {
                        w.write_all(chunk.as_bytes())?;
                    }
                    Ok(())
                }
            }
        });
        let shown = path.to_string_lossy().to_string();
        match got {
            Ok(()) => paths.push(shown),
            Err(e) if held_elsewhere(&e) => refused.push(shown),
            Err(e) => failed.push(format!("cannot write {}: {}", shown, e)),
        }
    }
    (paths, refused, failed)
}

fn line(out: &mut String, vals: &[Val]) {
    for (i, v) in vals.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        v.push_csv(out);
    }
    out.push_str("\r\n");
}

/// `_say_mod`, once the inventions are settled.
pub fn say_mod(m: &Mod, live: &FxSet<String>, held: &[&[crate::engine::finish::PreNation]], files: &[String]) {
    let seq = &m.invention_sequence;
    match m.index_base {
        None => crate::outln!("\nInvention indices could not be decoded from {} inventions; falling back \
                          to requirement matching, which overstates unlucky nations.", seq.len()),
        Some(base) => {
            let every: Vec<&crate::engine::finish::PreNation> = held.iter().flat_map(|h| h.iter()).collect();
            let (bad, total) = rules::violations(m, &rules::holdings(&every), base);
            crate::outln!("\nInvention indices decoded against {} inventions (base {}): {} of {} \
                      nation-invention pairs are unreachable ({:.1}%).", seq.len(), base, bad, total,
                     bad as f64 / total as f64 * 100.0);
            let top = seq.len() as i64 + base - 1;
            let mut odd: Vec<(String, usize, i64, i64, i64)> = Vec::new();
            let mut seen = 0i64;
            for (nations, file) in held.iter().zip(files) {
                let mut past: FxSet<i64> = FxSet::default();
                let mut lost = 0i64;
                for pn in nations.iter() {
                    for idx in &pn.nat.invention_ids {
                        seen += 1;
                        if *idx > top {
                            past.insert(*idx);
                            lost += 1;
                        }
                    }
                }
                if !past.is_empty() {
                    let name = crate::engine::basename(file).to_string();
                    let lo = *past.iter().min().unwrap();
                    let hi = *past.iter().max().unwrap();
                    odd.retain(|o| o.0 != name);
                    odd.push((name, past.len(), lost, lo, hi));
                }
            }
            if !odd.is_empty() {
                let lost: i64 = odd.iter().map(|o| o.2).sum();
                crate::outln!("  {} of {} saves name inventions past the end of that array, so {} of {} \
                          holdings ({:.1}%) cannot be read:", odd.len(), held.len(), lost, seen,
                         lost as f64 / seen as f64 * 100.0);
                odd.sort_by(|a, b| a.0.cmp(&b.0));
                for (name, count, gone, lo, hi) in &odd {
                    crate::outln!("    {}: {} indices, {}..{} ({} holdings)", name, count, lo, hi, gone);
                }
                crate::outln!("  Those saves were written by a different build than --mod-path -- \
                          another version of the mod, or one over the top of it. Their ship stats \
                          and mobilisation size are short by whatever those inventions grant; the \
                          rest of the campaign is unaffected.");
            }
        }
    }
    let rules_ = &m.invention_rules;
    crate::outln!("\nMod scan: {} techs ({} grant mobilisation_size), {} inventions grant it ({} \
              obtainable), {} event modifiers, {} triggered modifiers.", m.tech_count,
             m.tech_mob.len(), rules_.len(), live.len(), m.event_mob.len(),
             m.triggered_mob.iter().filter(|t| t.size != 0.0).count());
    let skipped: Vec<&str> = m.triggered_mob.iter()
        .filter(|t| t.size != 0.0 && unreadable(&t.trigger, m))
        .map(|t| t.name.as_str()).collect();
    if !skipped.is_empty() {
        crate::outln!("  triggered modifiers left out, because their trigger asks something this cannot \
                  answer: {}", skipped.join(", "));
    }
    let mut techs: Vec<(&String, &f64)> = m.tech_mob.iter().collect();
    techs.sort_by(|a, b| a.0.cmp(b.0));
    for (t, v) in techs {
        crate::outln!("  tech       {:<44} +{:.3}", t, v);
    }
    let mut names: Vec<&String> = rules_.keys().collect();
    names.sort();
    for n in names {
        let mark = if live.contains(n.as_str()) { "" } else { "   (unobtainable)" };
        crate::outln!("  invention  {:<44} +{:.3}{}", n, rules_.get(n.as_str()).unwrap().size, mark);
    }
}

/// `modrules._unreadable`.
pub(crate) fn unreadable(trigger: &J, m: &Mod) -> bool {
    if !matches!(trigger, J::Obj(_)) {
        return false;
    }
    let known = |k: &str| matches!(k, "civilized" | "war" | "exists" | "is_greater_power" | "ai"
        | "tag" | "government" | "primary_culture" | "nationalvalue" | "revanchism" | "badboy"
        | "prestige" | "war_exhaustion" | "plurality" | "money" | "total_pops" | "year"
        | "capital" | "owns" | "is_culture_group" | "invention" | "technology"
        | "has_country_flag" | "has_country_modifier") || m.reform_names.contains(k);
    for (key, value) in trigger.pairs() {
        if key.starts_with('_') {
            continue;
        }
        let parts: Vec<&J> = match value {
            J::List(v) => v.iter().collect(),
            one => vec![one],
        };
        for value in parts {
            if key == "AND" || key == "OR" || key == "NOT" {
                if !matches!(value, J::Obj(_)) || unreadable(value, m) {
                    return true;
                }
            } else if key == "capital_scope" {
                if !matches!(value, J::Obj(_)) {
                    return true;
                }
                for (name, inner) in value.pairs() {
                    if name.starts_with('_') {
                        continue;
                    }
                    let n = match inner { J::List(v) => v.len(), _ => 1 };
                    for _ in 0..n {
                        if !matches!(name.as_str(), "AND" | "OR" | "NOT" | "continent" | "province_id") {
                            return true;
                        }
                    }
                }
            } else if !known(key) {
                return true;
            }
        }
    }
    false
}

pub fn thousands(n: i64) -> String {
    let s = n.unsigned_abs().to_string();
    let mut out = String::new();
    for (i, c) in s.chars().enumerate() {
        if i > 0 && (s.len() - i) % 3 == 0 {
            out.push(',');
        }
        out.push(c);
    }
    if n < 0 { format!("-{}", out) } else { out }
}

fn say_summary(c: &Campaign, prices: &[PriceRow], paths: &[String]) {
    crate::outln!("\n{} nation-rows across {} saves.", c.rows.len(), c.parsed.len());
    if !prices.is_empty() {
        let mut months: Vec<&String> = Vec::new();
        let mut seen: FxSet<&String> = FxSet::default();
        for r in prices {
            if seen.insert(&r.0) {
                months.push(&r.0);
            }
        }
        months.sort_by(|a, b| date_key(a).cmp(&date_key(b)));
        let goods: FxSet<&String> = prices.iter().map(|r| &r.2).collect();
        crate::outln!("{} dated price points, {} to {}, {} goods.", months.len(), months[0],
                 months[months.len() - 1], goods.len());
    }
    let latest = &c.parsed[c.parsed.len() - 1].meta.date;
    let mut latest_rows: Vec<&Row> = c.rows.iter().filter(|r| &r.date == latest).collect();
    latest_rows.sort_by(|a, b| b.facts.total_pop.cmp(&a.facts.total_pop));
    crate::outln!("\nLargest nations at {}:", latest);
    crate::outln!("  {:<5}{:>12}{:>9}{:>7}{:>7}{:>7}", "tag", "pop", "accept%", "lit", "brig", "ships");
    for r in latest_rows.iter().take(8) {
        crate::outln!("  {:<5}{:>12}{:>9.1}{:>6.1}%{:>7}{:>7}", r.facts.tag, thousands(r.facts.total_pop),
                 r.accepted_pct, r.avg_literacy * 100.0, r.facts.brigades, r.facts.ships);
    }
    crate::outln!("\nComputed mobilisation sizes at {} (check these against the in-game military panel):",
             latest);
    for r in latest_rows.iter().take(10) {
        crate::outln!("  {}: {:.2}%", r.facts.tag, r.mobilisation_size * 100.0);
    }
    crate::outln!("\nWrote:");
    for p in paths {
        crate::outln!("  {}", p);
    }
}

/// What a run left on disk: the report, if one was built, and the tables
/// that could not be written.
pub struct Outcome {
    pub html: Option<String>,
    pub refused: Vec<String>,
    /// The run refused, in the sentence Python raises: every save refused,
    /// a mod Python cannot read.
    pub run_error: Option<String>,
    /// One campaign of a `--cross` run, read for the comparison.
    pub cross_part: Option<CrossPart>,
}

/// What `run_cross` keeps of one campaign: its finished rows as (date, the
/// nation's key, each metric's value), and the names its nations go by.
pub struct CrossPart {
    pub rows: Vec<(String, String, Vec<Option<f64>>)>,
    /// (tag, name) where the mod's localisation names a nation other than
    /// by its tag, in the order the saves give them.
    pub names: Vec<(String, String)>,
}

pub fn run(run: &Run, m: &Mod, live: &FxSet<String>, spent: Vec<Spent>) -> Outcome {
    let c = walk(spent);
    crate::engine::phase("walked");
    let metas: Vec<&Meta> = c.parsed.iter().map(|k| &k.meta).collect();
    let prices = market::merge_prices(&metas, &run.tables);
    let snaps = market::snapshot_rows(&metas, &run.tables);
    let out = &run.out;
    let _ = std::fs::create_dir_all(out);
    let mut html_path: Option<String> = None;
    let mut tables: (Vec<String>, Vec<String>, Vec<String>) = (Vec::new(), Vec::new(), Vec::new());
    let mut page_failed: Option<String> = None;
    std::thread::scope(|s| {
        let csv = s.spawn(|| write_outputs(out, &c, &prices, &snaps, &run.tables));
        if !run.no_html {
            match page(run, m, &c, &prices, &snaps) {
                Ok(p) => {
                    say(&format!("@ready {}", p));
                    html_path = Some(p);
                }
                Err(why) => page_failed = Some(why),
            }
        }
        tables = csv.join().unwrap();
        crate::engine::phase("tables written");
    });
    let _ = live;
    let (mut paths, refused, mut failed) = tables;
    if let Some(why) = page_failed {
        failed.insert(0, why);
    }
    if !failed.is_empty() {
        for line in &failed {
            crate::errln!("{}", line);
        }
        std::process::exit(1);
    }
    if let Some(h) = &html_path {
        paths.insert(0, h.clone());
    }
    if !run.quiet {
        say_summary(&c, &prices, &paths);
    }
    let _ = std::io::stdout().flush();
    say(&format!("@done html={} refused={}", html_path.is_some() as i32,
                 refused.iter().map(|p| crate::engine::basename(p).to_string())
                     .collect::<Vec<_>>().join("\t")));
    // The process ends with this run, and the system takes its memory back
    // whole: freeing the campaign a string at a time first cost ~0.3 s.
    std::mem::forget((c, prices, snaps));
    Outcome { html: html_path, refused, run_error: None, cross_part: None }
}

/// `build_html` and `build_report`: the page, written; its path.
fn page(run: &Run, m: &Mod, c: &Campaign, prices: &[PriceRow], snaps: &[SnapRow])
        -> Result<String, String> {
    let t = &run.tables;
    let rows = &c.rows;
    let mut dates: Vec<String> = Vec::new();
    let mut seen: FxSet<&str> = FxSet::default();
    for r in rows {
        if seen.insert(&r.date) {
            dates.push(r.date.clone());
        }
    }
    dates.sort_by(|a, b| year_fraction(a).partial_cmp(&year_fraction(b)).unwrap_or(std::cmp::Ordering::Equal));
    let mut tags: Vec<String> = rows.iter().map(|r| r.facts.tag.clone()).collect();
    tags.sort();
    tags.dedup();

    // The payload's sections do not depend on one another, so each is
    // made on a thread of its own and they are laid end to end after, in
    // the order Python's dict holds them.
    let (built, map, (great_powers, flags, flag_history, flags_missing), succession_json, series_facts, tables, (market, price_ends)) =
        std::thread::scope(|s| {
            let wars_job = s.spawn(|| {
                let mapping = Mapping { province_names: &m.province_names,
                                        province_regions: &m.province_regions,
                                        state_names: &m.state_names, unit_kinds: &m.unit_kinds };
                let owners: Vec<(String, Vec<(i64, Sym)>)> = c.parsed.iter()
                    .map(|k| (k.meta.date.clone(),
                              k.meta.province_owner.iter().map(|(p, o, _)| (*p, *o)).collect()))
                    .collect();
                wars::build(&c.book, &owners, &mapping)
            });
            let map_job = s.spawn(|| build_map(m, &c.parsed, run.map_scale));
            let flags_job = s.spawn(|| flags_for(m, &c.parsed, &c.book));
            let succession_job = s.spawn(|| succession(&c.parsed, m));
            let series_job = s.spawn(|| section_series_facts(run, rows, &dates, &tags));
            let tables_job = s.spawn(|| section_tables(run, c));
            let market_job = s.spawn(|| section_market(run, m, c, prices, snaps, &dates));
            (wars_job.join().unwrap(), map_job.join().unwrap(), flags_job.join().unwrap(),
             succession_job.join().unwrap(), series_job.join().unwrap(),
             tables_job.join().unwrap(), market_job.join().unwrap())
        });
    crate::engine::phase("payload sections made");
    let war_tags = wars::war_tags(&built);
    // `nation_names`: every nation of every save, the later government winning.
    let mut tag_names: FxMap<String, String> = FxMap::default();
    if !m.localisation.is_empty() {
        for k in &c.parsed {
            for n in &k.nations {
                tag_names.insert(n.tag.clone(), name_for(&n.tag, &n.government, m));
            }
        }
        for t in &war_tags {
            if !tag_names.contains_key(t) {
                tag_names.insert(t.clone(), name_for(t, "", m));
            }
        }
    }
    // Names that changed between saves (Russia, then the Soviet Union): the
    // name each nation had at each save, only for those where it differed.
    let mut name_hist = String::from("{");
    if !m.localisation.is_empty() {
        let mut per: std::collections::BTreeMap<&str, Vec<(&str, String)>> = std::collections::BTreeMap::new();
        for k in &c.parsed {
            for n in &k.nations {
                per.entry(n.tag.as_str()).or_default().push((k.meta.date.as_str(), name_for(&n.tag, &n.government, m)));
            }
        }
        let mut firstn = true;
        for (tag, list) in &per {
            if list.iter().all(|(_, n)| *n == list[0].1) {
                continue;
            }
            if !firstn {
                name_hist.push(',');
            }
            firstn = false;
            push_json_str(&mut name_hist, tag);
            name_hist.push_str(":{");
            for (i, (d, n)) in list.iter().enumerate() {
                if i > 0 {
                    name_hist.push(',');
                }
                push_json_str(&mut name_hist, d);
                name_hist.push(':');
                push_json_str(&mut name_hist, n);
            }
            name_hist.push('}');
        }
    }
    name_hist.push('}');
    if !flags_missing.is_empty() && !run.quiet {
        crate::outln!("{} nations have no flag in the report:", flags_missing.len());
        for line in flags_missing.iter().take(10) {
            crate::outln!("  {}", line);
        }
        if flags_missing.len() > 10 {
            crate::outln!("  ... and {} more", flags_missing.len() - 10);
        }
        crate::outln!("Flags are looked for in: {}", m.flag_roots.join(" | "));
    }
    if let Some(mp) = &map {
        if mp.derived > 0 && !run.quiet {
            crate::outln!("map/positions.txt anchors no army counter for {} of the provinces holding \
                      troops; those markers sit at the middle of the province instead.", mp.derived);
        }
    }

    let mut p = String::with_capacity(series_facts.len() + tables.len() + market.len() + (8 << 20));

    p.push_str("{\"dates\":");
    str_array(&mut p, dates.iter());
    p.push_str(",\"years\":");
    float_array(&mut p, dates.iter().map(|d| year_fraction(d)));
    p.push_str(",\"tags\":");
    str_array(&mut p, tags.iter());
    // `_names_shown`
    p.push_str(",\"tagNames\":{");
    let mut shown: FxSet<&str> = FxSet::default();
    for (i, t) in tags.iter().enumerate() {
        if i > 0 {
            p.push(',');
        }
        push_json_str(&mut p, t);
        p.push(':');
        push_json_str(&mut p, tag_names.get(t).map(|s| s.as_str()).unwrap_or(t));
        shown.insert(t);
    }
    for t in &war_tags {
        if !shown.contains(t.as_str()) {
            if let Some(n) = tag_names.get(t) {
                if !tags.is_empty() || shown.len() > 0 {
                    p.push(',');
                }
                push_json_str(&mut p, t);
                p.push(':');
                push_json_str(&mut p, n);
                shown.insert(t);
            }
        }
    }
    p.push_str("},\"nameHistory\":");
    p.push_str(&name_hist);
    p.push_str(",\"cultureNames\":");
    m.culture_names.write(&mut p);
    p.push_str(",\"names\":");
    m.display_names.write(&mut p);
    p.push_str(&series_facts);
    p.push_str(&tables);
    p.push_str(",\"map\":");
    let mut chunks_text = "[]".to_string();
    match &map {
        None => p.push_str("null"),
        Some(mp) => {
            let (a, b) = mp.json.split_once("\u{0}CHUNKS\u{0}").unwrap();
            p.push_str(a);
            if run.split {
                p.push_str(",\"populationStateChunks\":");
                p.push_str(&mp.chunks);
            } else if mp.chunks == "[]" {
                // `_state_chunks` leaves an empty list where it was.
                p.push_str(",\"populationStateChunks\":[]");
            } else {
                chunks_text = escape_angles(&mp.chunks);
            }
            p.push_str(b);
        }
    }
    p.push_str(",\"basePrices\":");
    m.base_prices.write(&mut p);
    p.push_str(",\"greatPowers\":");
    p.push_str(&great_powers);
    p.push_str(",\"flags\":");
    p.push_str(&flags);
    p.push_str(",\"flagHistory\":");
    p.push_str(&flag_history);
    p.push_str(",\"technology\":");
    m.technology.write(&mut p);
    p.push_str(",\"wars\":[");
    for (i, w) in built.iter().enumerate() {
        if i > 0 {
            p.push(',');
        }
        p.push_str(&w.json);
    }
    p.push_str("],\"succession\":");
    p.push_str(&succession_json);
    p.push_str(",\"diplomacy\":");
    p.push_str(&diplomacy(&c.parsed));
    p.push_str(",\"industry\":");
    p.push_str(&industry(&c.parsed));
    p.push_str(",\"politics\":");
    p.push_str(&politics(&c.parsed, m, t));
    p.push_str(",\"trade\":");
    p.push_str(&trade(&c.parsed));
    p.push_str(&market);
    p.push_str(",\"growthSpan\":");
    push_json_float(&mut p, t.growth_span);
    p.push_str(",\"cross\":");
    match &run.cross {
        Some(x) if x != "null" && x != "{}" && x != "[]" && !x.is_empty() => p.push_str(x),
        _ => p.push_str("null"),
    }
    p.push('}');

    let span = if dates.is_empty() { "—".to_string() }
               else { html_escape(&format!("{} – {}", dates[0], dates[dates.len() - 1])) };
    let price_span = match &price_ends {
        None => "no price data".to_string(),
        Some((a, b)) => html_escape(&format!("{} – {}", a, b)),
    };
    let fill = |html: String| -> String {
        html.replace("__SAVECOUNT__", &dates.len().to_string())
            .replace("__NATIONCOUNT__", &tags.len().to_string())
            .replace("__SPAN__", &span)
            .replace("__PRICESPAN__", &price_span)
    };
    std::fs::create_dir_all(&run.out).ok();
    if std::env::var_os("VIC2_ENGINE_PAYLOAD").is_some() {
        std::fs::write(std::path::Path::new(&run.out).join("payload.json"), escape_angles(&p)).ok();
    }
    crate::engine::phase("payload assembled");
    let packed = pack_bytes(&p);
    crate::engine::phase("payload gzipped");
    let html = if run.split {
        let data_name = "report.data.gz";
        std::fs::write(std::path::Path::new(&run.out).join(data_name), &packed)
            .map_err(|e| format!("cannot write {}: {}", data_name, e))?;
        fill(t.template.replace("__DATA__", "").replace("__DATAURL__", data_name)
             .replace("__STATES__", "[]"))
    } else {
        let html = fill(t.template.clone()).replace("__DATAURL__", "")
            .replace("__STATES__", &chunks_text);
        let mut b64 = String::with_capacity(packed.len() * 4 / 3 + 4);
        crate::deflate::base64_into(&mut b64, &packed);
        html.replace("__DATA__", &b64)
    };
    let path = std::path::Path::new(&run.out).join("report.html");
    crate::engine::phase("page filled");
    std::fs::write(&path, html.as_bytes())
        .map_err(|e| format!("cannot write {}: {}", path.display(), e))?;
    Ok(path.to_string_lossy().to_string())
}

/// `metrics` to `factKeys`: the measures, their columns and the facts.
fn section_series_facts(run: &Run, rows: &[Row], dates: &[String], tags: &[String]) -> String {
    let t = &run.tables;
    let metric_keys: Vec<&str> = if rows.is_empty() { Vec::new() }
                                 else { t.metrics.iter().map(|m| m.0.as_str()).collect() };
    // series[tag][key][date]
    let mut series: FxMap<&str, Vec<OMap<String, f64>>> = tags.iter()
        .map(|t| (t.as_str(), (0..metric_keys.len()).map(|_| OMap::new()).collect())).collect();
    for r in rows {
        let slot = series.get_mut(r.facts.tag.as_str()).unwrap();
        for (i, key) in metric_keys.iter().enumerate() {
            if let Some(v) = r.get(key).float() {
                slot[i].set(r.date.clone(), v);
            }
        }
    }
    let mut growth_keys: Vec<&str> = Vec::new();
    let mut extra: FxMap<&str, Vec<OMap<String, f64>>> = tags.iter().map(|t| (t.as_str(), Vec::new())).collect();
    let gains: FxSet<&str> = t.gain.iter().map(|g| g.0.as_str()).collect();
    let span = t.growth_span;
    for (key, source, _) in t.growth.iter().chain(t.gain.iter()) {
        let (key, source) = (key.as_str(), source.as_str());
        let si = match metric_keys.iter().position(|k| *k == source) {
            Some(i) => i,
            None => continue,
        };
        growth_keys.push(key);
        let is_gain = gains.contains(key);
        for t in tags.iter() {
            let have = &series[t.as_str()][si];
            let readings: Vec<(&str, Option<f64>)> = dates.iter()
                .map(|d| (d.as_str(), have.get(d.as_str()).copied())).collect();
            let got = if is_gain { gain_series(&readings) } else { growth_series(&readings, span) };
            extra.get_mut(t.as_str()).unwrap().push(got);
        }
    }
    let mut p = String::with_capacity(8 << 20);
    p.push_str(",");
    p.push_str("\"metrics\":[");
    let mut first = true;
    let mut sep = |p: &mut String| {
        if !first {
            p.push(',');
        }
        first = false;
    };
    for (key, label, fmt) in t.metrics.iter() {
        if metric_keys.contains(&key.as_str()) {
            sep(&mut p);
            p.push_str("{\"key\":");
            push_json_str(&mut p, key);
            p.push_str(",\"label\":");
            push_json_str(&mut p, label);
            p.push_str(",\"fmt\":");
            push_json_str(&mut p, fmt);
            p.push('}');
        }
    }
    for (key, _, label) in t.growth.iter() {
        if growth_keys.contains(&key.as_str()) {
            sep(&mut p);
            p.push_str("{\"key\":");
            push_json_str(&mut p, key);
            p.push_str(",\"label\":");
            push_json_str(&mut p, label);
            p.push_str(",\"fmt\":\"percent\",\"rate\":1}");
        }
    }
    for (key, _, label) in t.gain.iter() {
        if growth_keys.contains(&key.as_str()) {
            sep(&mut p);
            p.push_str("{\"key\":");
            push_json_str(&mut p, key);
            p.push_str(",\"label\":");
            push_json_str(&mut p, label);
            p.push_str(",\"fmt\":\"count\",\"delta\":1}");
        }
    }
    p.push_str("],\"series\":{");
    for (ti, t) in tags.iter().enumerate() {
        if ti > 0 {
            p.push(',');
        }
        push_json_str(&mut p, t);
        p.push_str(":{");
        let cols = series[t.as_str()].iter().zip(metric_keys.iter())
            .chain(extra[t.as_str()].iter().zip(growth_keys.iter()));
        for (ki, (dated, key)) in cols.enumerate() {
            if ki > 0 {
                p.push(',');
            }
            push_json_str(&mut p, key);
            p.push_str(":[");
            for (di, d) in dates.iter().enumerate() {
                if di > 0 {
                    p.push(',');
                }
                match dated.get(d.as_str()) {
                    Some(v) => push_json_float(&mut p, *v),
                    None => p.push_str("null"),
                }
            }
            p.push(']');
        }
        p.push('}');
    }
    p.push('}');
    // facts, thinned of what series holds.
    const FACTS: [(&str, char); 31] = [
        ("total_pop", 'i'), ("pop_noncolonial", 'i'), ("accepted_pop", 'i'), ("accepted_pct", 'f'), ("avg_literacy", 'f'),
        ("avg_literacy_stated", 'f'), ("life_unmet", 'i'), ("life_unmet_pct", 'f'),
        ("starving", 'i'), ("starving_pct", 'f'), ("avg_militancy", 'f'),
        ("avg_consciousness", 'f'), ("brigades", 'i'), ("regular_brigades", 'i'),
        ("mobilized_brigades", 'i'), ("mobilizing", 'i'), ("brigade_cap", 'i'),
        ("mobilization_pool", 'i'), ("mobilization_brigades", 'i'), ("mobilisation_size", 'f'),
        ("is_mobilized", 'i'), ("ships", 'i'), ("factory_levels", 'i'), ("provinces", 'i'),
        ("prestige", 'f'), ("primary_culture", 's'), ("is_player", 'i'),
        ("soldiers_noncolonial", 'i'), ("techs", 'i'), ("army_techs", 'i'), ("navy_techs", 'i'),
    ];
    let held: FxSet<&str> = if tags.is_empty() { FxSet::default() }
        else { metric_keys.iter().chain(growth_keys.iter()).copied().collect() };
    let mut taken: Vec<&str> = if rows.is_empty() { Vec::new() }
        else { FACTS.iter().map(|f| f.0).filter(|k| held.contains(k)).collect() };
    taken.sort();
    p.push_str(",\"facts\":{");
    let mut by_date: OMap<&str, Vec<&Row>> = OMap::new();
    for r in rows {
        by_date.entry(r.date.as_str(), Vec::new).push(r);
    }
    for (di, (date, rs)) in by_date.iter().enumerate() {
        if di > 0 {
            p.push(',');
        }
        push_json_str(&mut p, date);
        p.push_str(":{");
        // A tag met twice in one save keeps its first place and its last row.
        let mut per_tag: OMap<&str, &Row> = OMap::new();
        for r in rs {
            per_tag.set(r.facts.tag.as_str(), r);
        }
        for (ti, (tag, r)) in per_tag.iter().enumerate() {
            if ti > 0 {
                p.push(',');
            }
            push_json_str(&mut p, tag);
            p.push_str(":{");
            let mut firstk = true;
            for (key, kind) in FACTS.iter() {
                if taken.contains(key) {
                    continue;
                }
                if !firstk {
                    p.push(',');
                }
                firstk = false;
                push_json_str(&mut p, key);
                p.push(':');
                let v = r.get(key);
                match kind {
                    'i' => {
                        let f = if v.truthy() { v.float().unwrap_or(0.0) } else { 0.0 };
                        push_int(&mut p, f.trunc() as i64);
                    }
                    'f' => {
                        let f = if v.truthy() { v.float().unwrap_or(0.0) } else { 0.0 };
                        push_json_float(&mut p, f);
                    }
                    _ => match v {
                        Val::S(s) => push_json_str(&mut p, s),
                        _ => p.push_str("\"\""),
                    },
                }
            }
            p.push('}');
        }
        p.push('}');
    }
    p.push_str("},\"factKeys\":");
    str_array(&mut p, taken.iter());
    p
}

/// `ships` to `colours`: the per-nation tables.
fn section_tables(run: &Run, c: &Campaign) -> String {
    let t = &run.tables;
    let mut p = String::with_capacity(8 << 20);
    // the per-nation tables
    let date_map_i = |p: &mut String, t: &ByTag<Vec<(Sym, i64)>>| {
        obj(p, t.iter().map(|(k, v)| (k.as_str(), v)), |o, by| {
            obj(o, by.iter().map(|(d, v)| (d.as_str(), v)), |o, v| {
                obj(o, v.iter().map(|(k, n)| (names::text(*k), *n)), |o, n| push_int(o, n))
            })
        });
    };
    p.push_str(",\"ships\":");
    date_map_i(&mut p, &c.ships);
    p.push_str(",\"crews\":");
    obj(&mut p, c.crews.iter().map(|(k, v)| (k.as_str(), v)), |o, by| {
        obj(o, by.iter().map(|(d, v)| (d.as_str(), v)), |o, v| {
            obj(o, v.iter().map(|(k, n)| (names::text(*k), *n)), |o, n| push_json_float(o, n))
        })
    });
    let types_of = |t: &ByTag<Vec<(Sym, i64)>>| -> Vec<String> {
        let mut v: Vec<Sym> = t.values().flat_map(|by| by.values())
            .flat_map(|h| h.iter().map(|(k, _)| *k)).collect();
        v.sort_by(|a, b| names::cmp(*a, *b));
        v.dedup();
        v.into_iter().map(|s| names::text(s).to_string()).collect()
    };
    p.push_str(",\"shipTypes\":");
    str_array(&mut p, types_of(&c.ships).iter());
    p.push_str(",\"brigades\":");
    date_map_i(&mut p, &c.brigades);
    p.push_str(",\"regimentTypes\":");
    str_array(&mut p, types_of(&c.brigades).iter());
    let mut tech_order: Vec<String> = Vec::new();
    let mut tech_meta: Vec<(String, String)> = Vec::new();
    for branch in ["army", "navy"] {
        for l in run.tech_lines.at(branch).list() {
            let name = l.list()[0].str();
            for t in l.list()[1].list() {
                tech_order.push(t.str().to_string());
                tech_meta.push((branch.to_string(), name.to_string()));
            }
        }
    }
    let known: FxSet<String> = tech_order.iter().cloned().collect();
    let mut extra_techs: Vec<String> = c.techs.values().flat_map(|by| by.values())
        .flat_map(|names| names.iter().cloned()).filter(|t| !known.contains(t)).collect();
    extra_techs.sort();
    extra_techs.dedup();
    for t in extra_techs {
        tech_order.push(t);
        tech_meta.push(("other".into(), "Other".into()));
    }
    let tech_index: FxMap<&str, usize> = tech_order.iter().enumerate().map(|(i, t)| (t.as_str(), i)).collect();
    p.push_str(",\"techOrder\":");
    str_array(&mut p, tech_order.iter());
    p.push_str(",\"techMeta\":[");
    for (i, (b, l)) in tech_meta.iter().enumerate() {
        if i > 0 {
            p.push(',');
        }
        p.push('[');
        push_json_str(&mut p, b);
        p.push(',');
        push_json_str(&mut p, l);
        p.push(']');
    }
    p.push_str("],\"techsBy\":{");
    let mut firstt = true;
    for (tag, by) in c.techs.iter() {
        let mut dated = String::new();
        let mut firstd = true;
        for (d, names) in by.iter() {
            let mut held: Vec<usize> = names.iter().filter_map(|t| tech_index.get(t.as_str()).copied()).collect();
            if held.is_empty() {
                continue;
            }
            held.sort();
            if !firstd {
                dated.push(',');
            }
            firstd = false;
            push_json_str(&mut dated, d);
            dated.push_str(":[");
            for (i, h) in held.iter().enumerate() {
                if i > 0 {
                    dated.push(',');
                }
                push_int(&mut dated, *h as i64);
            }
            dated.push(']');
        }
        if firstd {
            continue;
        }
        if !firstt {
            p.push(',');
        }
        firstt = false;
        push_json_str(&mut p, tag);
        p.push_str(":{");
        p.push_str(&dated);
        p.push('}');
    }
    p.push_str("},\"worldPop\":");
    obj(&mut p, c.parsed.iter().filter(|k| !k.meta.date.is_empty())
        .map(|k| (k.meta.date.as_str(), k.meta.world_pop)), |o, v| push_int(o, v));
    p.push_str(",\"pops\":");
    date_map_i(&mut p, &c.pops);
    p.push_str(",\"popTypes\":");
    str_array(&mut p, types_of(&c.pops).iter());
    p.push_str(",\"religions\":");
    date_map_i(&mut p, &c.religions);
    p.push_str(",\"cultures\":");
    obj(&mut p, c.cultures.iter().map(|(k, v)| (k.as_str(), v)), |o, by| {
        obj(o, by.iter().map(|(d, v)| (d.as_str(), v)), |o, v| {
            o.push('[');
            for (i, (cu, n, a)) in v.iter().enumerate() {
                if i > 0 {
                    o.push(',');
                }
                o.push('[');
                push_json_str(o, cu);
                o.push(',');
                push_int(o, *n);
                o.push(',');
                push_int(o, *a);
                o.push(']');
            }
            o.push(']');
        })
    });
    p.push_str(",\"colours\":");
    str_array(&mut p, t.colours.iter());
    p
}

/// `priceDates` to `supply`: the market; and the first and last price dates.
fn section_market(run: &Run, m: &Mod, c: &Campaign, prices: &[PriceRow], snaps: &[SnapRow],
                  dates: &[String]) -> (String, Option<(String, String)>) {
    let t = &run.tables;
    let mut p = String::with_capacity(8 << 20);
    let mut price_dates: Vec<&str> = Vec::new();
    let mut pseen: FxSet<&str> = FxSet::default();
    let mut goods_meta: OMap<&str, &str> = OMap::new();
    let mut by_good: OMap<&str, FxMap<&str, f64>> = OMap::new();
    for (d, _y, g, cat, price) in prices {
        if pseen.insert(d) {
            price_dates.push(d);
        }
        goods_meta.entry(g.as_str(), || cat);
        by_good.entry(g.as_str(), FxMap::default).insert(d.as_str(), *price);
    }
    price_dates.sort_by(|a, b| year_fraction(a).partial_cmp(&year_fraction(b)).unwrap_or(std::cmp::Ordering::Equal));
    p.push_str(",\"priceDates\":");
    str_array(&mut p, price_dates.iter());
    p.push_str(",\"priceYears\":");
    float_array(&mut p, price_dates.iter().map(|d| year_fraction(d)));
    p.push_str(",\"prices\":");
    obj(&mut p, by_good.iter().map(|(g, by)| (*g, by)), |o, by| {
        o.push('[');
        for (i, d) in price_dates.iter().enumerate() {
            if i > 0 {
                o.push(',');
            }
            match by.get(d) {
                Some(v) => push_json_float(o, *v),
                None => o.push_str("null"),
            }
        }
        o.push(']');
    });
    let mut goods: Vec<&str> = by_good.keys().copied().collect();
    goods.sort();
    p.push_str(",\"goods\":");
    str_array(&mut p, goods.iter());
    p.push_str(",\"goodCategory\":");
    obj(&mut p, goods_meta.iter().map(|(g, c)| (*g, *c)), |o, c| push_json_str(o, c));
    p.push_str(",\"categoryLabels\":");
    obj(&mut p, t.category_labels.iter().map(|(k, v)| (k.as_str(), v)), |o, v| push_json_str(o, v));
    p.push_str(",\"movement\":");
    obj(&mut p, by_good.iter().map(|(g, by)| (*g, by)), |o, by| {
        let vals: Vec<f64> = price_dates.iter().filter_map(|d| by.get(d).copied()).collect();
        let v = if vals.len() >= 2 && vals[0] != 0.0 {
            (vals[vals.len() - 1] - vals[0]).abs() / vals[0]
        } else {
            0.0
        };
        push_json_float(o, v);
    });
    p.push_str(",\"snapshot\":{");
    let mut snap_dates: OMap<&str, ()> = OMap::new();
    let mut by_date: OMap<&str, OMap<&str, &SnapRow>> = OMap::new();
    for r in snaps {
        by_date.entry(r.date.as_str(), OMap::new).set(r.good.as_str(), r);
        snap_dates.set(r.date.as_str(), ());
    }
    for (di, (d, goods)) in by_date.iter().enumerate() {
        if di > 0 {
            p.push(',');
        }
        push_json_str(&mut p, d);
        p.push(':');
        obj(&mut p, goods.iter().map(|(g, r)| (*g, *r)), |o, r| {
            o.push_str("{\"price\":");
            push_json_float(o, r.price);
            o.push_str(",\"supply\":");
            push_json_float(o, r.supply);
            o.push_str(",\"demand\":");
            push_json_float(o, r.real_demand);
            o.push_str(",\"actual_sold\":");
            push_json_float(o, r.actual_sold);
            o.push_str(",\"pegged\":");
            push_int(o, (r.demand > 1e9) as i64);
            o.push_str(",\"discovered\":");
            push_int(o, r.discovered);
            o.push('}');
        });
    }
    p.push('}');
    let mut sd: Vec<&str> = snap_dates.keys().copied().collect();
    sd.sort_by(|a, b| year_fraction(a).partial_cmp(&year_fraction(b)).unwrap_or(std::cmp::Ordering::Equal));
    p.push_str(",\"snapshotDates\":");
    str_array(&mut p, sd.iter());
    p.push_str(",\"naval\":");
    if c.naval_profiles.is_empty() {
        p.push_str("null");
    } else {
        p.push_str("{\"profiles\":[");
        for (i, prof) in c.naval_profiles.iter().enumerate() {
            if i > 0 {
                p.push(',');
            }
            obj(&mut p, prof.iter().map(|(n, st, h)| (n.as_str(), (st, h))), |o, (st, h)| {
                o.push('{');
                for (k, key) in rules::SHIP_KEYS.iter().enumerate() {
                    push_json_str(o, key);
                    o.push(':');
                    push_json_float(o, st[k]);
                    o.push(',');
                }
                o.push_str("\"heavy\":");
                push_int(o, *h);
                o.push('}');
            });
        }
        p.push_str("],\"of\":");
        obj(&mut p, c.naval_of.iter().map(|(t, by)| (t.as_str(), by)), |o, by| {
            obj(o, by.iter().map(|(d, i)| (d.as_str(), *i)), |o, i| push_int(o, i as i64))
        });
        p.push_str(",\"exact\":");
        p.push_str(if m.index_base.is_some() { "true" } else { "false" });
        p.push('}');
    }
    // `_trim_supply`
    p.push_str(",\"supply\":{");
    let keep: FxSet<&str> = dates.iter().map(|d| d.as_str()).collect();
    let mut firstg = true;
    for (good, by_date) in c.supply.iter() {
        let mut rowsj = String::new();
        let mut firstd = true;
        for (d, by_tag) in by_date.iter() {
            if !keep.contains(d.as_str()) {
                continue;
            }
            let total = crate::pyfmt::py_sum(by_tag.values().copied()).unwrap_or(0.0);
            if total <= 0.0 {
                continue;
            }
            let mut top: Vec<(&String, &f64)> = by_tag.iter().collect();
            top.sort_by(|a, b| b.1.partial_cmp(a.1).unwrap_or(std::cmp::Ordering::Equal));
            top.truncate(t.supply_named);
            if !firstd {
                rowsj.push(',');
            }
            firstd = false;
            push_json_str(&mut rowsj, d);
            rowsj.push_str(":{\"t\":");
            push_json_float(&mut rowsj, round(total, 2));
            rowsj.push_str(",\"n\":[");
            for (i, (t, a)) in top.iter().enumerate() {
                if i > 0 {
                    rowsj.push(',');
                }
                rowsj.push('[');
                push_json_str(&mut rowsj, t);
                rowsj.push(',');
                push_json_float(&mut rowsj, round(**a, 2));
                rowsj.push(']');
            }
            rowsj.push_str("]}");
        }
        if firstd {
            continue;
        }
        if !firstg {
            p.push(',');
        }
        firstg = false;
        push_json_str(&mut p, good);
        p.push_str(":{");
        p.push_str(&rowsj);
        p.push('}');
    }
    p.push('}');
    // `econ`: what each nation produced, offered to the world market and dug
    // up, good by good, at a thinned set of saves (a century of monthly saves
    // would triple the file for a detail page nobody scrubs through).
    {
        let kept: Vec<&(String, Vec<(String, String, f64, f64, f64, f64)>)> =
            c.econ.iter().filter(|(d, rows)| keep.contains(d.as_str()) && !rows.is_empty()).collect();
        let cap = 24usize;
        let step = if kept.len() <= cap { 1.0 } else { (kept.len() - 1) as f64 / (cap - 1) as f64 };
        let mut picked: Vec<usize> = Vec::new();
        if !kept.is_empty() {
            let n = kept.len().min(cap);
            for i in 0..n {
                let at = if i + 1 == n { kept.len() - 1 } else { (i as f64 * step).round() as usize };
                if picked.last() != Some(&at) {
                    picked.push(at);
                }
            }
        }
        p.push_str(",\"econ\":{");
        for (n, at) in picked.iter().enumerate() {
            let (d, rows) = kept[*at];
            if n > 0 {
                p.push(',');
            }
            push_json_str(&mut p, d);
            p.push_str(":{");
            let mut cur: Option<&str> = None;
            for (tag, good, s, pool, rgo, sold) in rows {
                if cur != Some(tag.as_str()) {
                    if cur.is_some() {
                        p.push_str("},");
                    }
                    push_json_str(&mut p, tag);
                    p.push_str(":{");
                    cur = Some(tag.as_str());
                } else {
                    p.push(',');
                }
                push_json_str(&mut p, good);
                p.push_str(":[");
                push_json_float(&mut p, round(*s, 2));
                p.push(',');
                push_json_float(&mut p, round(*pool, 2));
                p.push(',');
                push_json_float(&mut p, round(*rgo, 1));
                p.push(',');
                push_json_float(&mut p, round(*sold, 2));
                p.push(']');
            }
            if cur.is_some() {
                p.push('}');
            }
            p.push('}');
        }
        p.push('}');
    }
    // `govs`: each nation's government at every kept save, by an index into
    // `govNames` (the mod's own name for it, where it has one).
    {
        let mut order: Vec<&str> = Vec::new();
        let mut body = String::new();
        let mut firstd = true;
        for k in c.parsed.iter().filter(|k| keep.contains(k.meta.date.as_str())) {
            let mut row = String::new();
            for n in &k.nations {
                if n.government.is_empty() {
                    continue;
                }
                let at = match order.iter().position(|g| *g == n.government.as_str()) {
                    Some(i) => i,
                    None => { order.push(n.government.as_str()); order.len() - 1 }
                };
                if !row.is_empty() { row.push(','); }
                push_json_str(&mut row, &n.tag);
                row.push(':');
                push_int(&mut row, at as i64);
            }
            if row.is_empty() { continue; }
            if !firstd { body.push(','); }
            firstd = false;
            push_json_str(&mut body, &k.meta.date);
            body.push_str(":{");
            body.push_str(&row);
            body.push('}');
        }
        p.push_str(",\"govList\":[");
        for (i, g) in order.iter().enumerate() {
            if i > 0 { p.push(','); }
            push_json_str(&mut p, g);
        }
        p.push_str("],\"govNames\":{");
        for (i, g) in order.iter().enumerate() {
            if i > 0 { p.push(','); }
            push_json_str(&mut p, g);
            p.push(':');
            push_json_str(&mut p, m.localisation.get(*g).map(|s| s.as_str()).unwrap_or(""));
        }
        p.push_str("},\"govs\":{");
        p.push_str(&body);
        p.push('}');
    }
    let ends = if price_dates.is_empty() { None }
               else { Some((price_dates[0].to_string(), price_dates[price_dates.len() - 1].to_string())) };
    (p, ends)
}


/// `pack_bytes`: the payload's `<` and `>` made look-alikes, gzipped on
/// every core.
fn pack_bytes(payload: &str) -> Vec<u8> {
    let raw = escape_angles(payload);
    let threads = std::thread::available_parallelism().map(|n| n.get()).unwrap_or(1).clamp(1, 16);
    crate::deflate::gzip_parallel(raw.as_bytes(), threads)
}

