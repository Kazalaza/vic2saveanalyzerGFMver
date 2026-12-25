// A faster province scanner for the Victoria 2 campaign analyzer.
// Copyright (C) 2026 vic2tools
//
// This program is free software: you can redistribute it and/or modify it
// under the terms of the GNU Affero General Public License as published by the
// Free Software Foundation, either version 3 of the License, or (at your
// option) any later version. It is distributed WITHOUT ANY WARRANTY; without
// even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
// PURPOSE. See <https://www.gnu.org/licenses/> for the full text.
//
// The province blocks: most of the file, and every pop in the game. What one
// province adds to its owner, read by the rules `readsave.read_province`
// reads it by, and the save-wide bookkeeping -- who owns what, each pop's
// type by its id, the world's people -- that no one nation's record holds.

use crate::text::{find, find_pair, is_number_b, to_float_b, to_int_b, trim_b, trim_end_b,
                  unquote_b};
use crate::fx::{FxMap, FxSet};
use crate::names::{self, Sym};



pub(crate) const STARVING_BELOW: f64 = 0.05;

/// The fields a pop can hold other than its culture line: a field not in
/// here, whose value does not parse as a number, is the culture -- which is
/// how the game writes it, `french=catholic`, with no key of its own. A
/// match, which the compiler turns into a few length and byte tests; held
/// to Python's `v2parse.POP_KNOWN_FIELDS` by `testkit/record.py`.
pub(crate) fn pop_known(key: &[u8]) -> bool {
    matches!(key,
        b"id" | b"size" | b"money" | b"ideology" | b"issues" | b"mil" | b"con" | b"literacy"
        | b"bank" | b"con_factor" | b"luxury_needs" | b"everyday_needs" | b"life_needs"
        | b"size_changes" | b"movement" | b"promoted" | b"demoted" | b"days_of_loss"
        | b"converted" | b"local_migration" | b"external_migration" | b"colonial_migration"
        | b"assimilated" | b"type" | b"faction" | b"random" | b"political_movement"
        | b"social_movement" | b"supported_regiment" | b"employed" | b"stockpile"
        | b"movement_tag" | b"movement_issue" | b"need" | b"production_type"
        | b"last_spending" | b"current_producing" | b"percent_afforded"
        | b"percent_sold_domestic" | b"percent_sold_export" | b"leftover" | b"throttle"
        | b"needs_cost" | b"production_income" | b"promotion" | b"literacy_change"
        | b"con_change" | b"mil_change")
}


/// A count per name that remembers the order names first appeared.
#[derive(Default)]
pub(crate) struct Counter {
    pub(crate) order: Vec<Sym>,
    pub(crate) index: FxMap<Sym, usize>,
    pub(crate) total: Vec<i64>,
}

impl Counter {
    pub(crate) fn add(&mut self, name: Sym, by: i64) {
        match self.index.get(&name) {
            Some(&i) => self.total[i] += by,
            None => {
                self.index.insert(name, self.order.len());
                self.order.push(name);
                self.total.push(by);
            }
        }
    }
}

#[derive(Default)]
pub(crate) struct Nation {
    pub(crate) provinces: i64,
    pub(crate) cores: Vec<i64>,
    pub(crate) colonial: Vec<(i64, i64)>,
    pub(crate) occupied: Vec<i64>,
    pub(crate) ports: i64,
    pub(crate) naval_base_levels: f64,
    pub(crate) max_naval_base: f64,
    pub(crate) fort_levels: f64,
    pub(crate) railroad_levels: f64,
    pub(crate) total_pop: i64,
    pub(crate) life_unmet: i64,
    pub(crate) starving: i64,
    pub(crate) literacy_weighted: f64,
    pub(crate) con_weighted: f64,
    pub(crate) mil_weighted: f64,
    pub(crate) money_total: f64,
    /// Σ the provinces' RGO `last_income`, and what each good's RGOs made.
    pub(crate) rgo_income: f64,
    pub(crate) rgo_by_good: Vec<(Sym, f64)>,
    /// Who works the nation's RGOs, by pop type: Σ the `count` of the RGO
    /// `employment` records of its provinces.
    pub(crate) rgo_jobs: Counter,
    /// Σ the artisans' `production_income`.
    pub(crate) artisan_income: f64,
    // Insertion-ordered, not sorted: the report sorts cultures by size with
    // a stable sort, so two cultures of equal size come out in the order the
    // file first mentioned them. A HashMap emitted alphabetically silently
    // reorders those ties, which is a difference of one line in a table and
    // took a whole-campaign hash to notice.
    pub(crate) pop_by_type: Counter,
    pub(crate) pop_by_culture: Counter,
    /// Every pop's own faith, minorities included.
    pub(crate) pop_by_religion: Counter,
    /// People by pop type and culture together, under the key `type|culture`: who may vote depends on both.
    pub(crate) pop_by_type_culture: Counter,
    pub(crate) population_by_state: FxMap<i64, Population>,
    pub(crate) population_order: Vec<i64>,
    pub(crate) soldiers_noncolonial: i64,
    pub(crate) pop_noncolonial: i64,
    pub(crate) literacy_noncolonial: f64,
    pub(crate) mob_excluded_culture: i64,
    pub(crate) soldier_pops_at: FxMap<i64, Vec<i64>>,
    // (pop type, culture, size, province): a campaign has a dozen pop types
    // and a few hundred cultures, and this list holds tens of thousands of
    // entries per save, so each is a name's number, not its text.
    pub(crate) mobilizable: Vec<(Sym, Sym, i64, i64)>,
}

#[derive(Default)]
pub(crate) struct Population {
    pub(crate) total: i64,
    pub(crate) literate: f64,
    pub(crate) types: Counter,
    pub(crate) cultures: Counter,
    pub(crate) provinces: i64,
}

#[derive(Default)]
pub(crate) struct PopulationRules {
    pub(crate) accepted: FxSet<Sym>,
    pub(crate) colonial: FxSet<i64>,
}

/// One pop, as the scan fills it in: every field is text until it is wanted.
#[derive(Default)]
pub(crate) struct Pop<'a> {
    pub(crate) kind: &'a [u8],
    pub(crate) id: Option<&'a [u8]>,
    pub(crate) size: Option<&'a [u8]>,
    pub(crate) culture: Option<&'a [u8]>,
    /// What the culture's own line says: `swedish=protestant`.
    pub(crate) religion: Option<&'a [u8]>,
    pub(crate) money: Option<&'a [u8]>,
    pub(crate) con: Option<&'a [u8]>,
    pub(crate) mil: Option<&'a [u8]>,
    pub(crate) literacy: Option<&'a [u8]>,
    pub(crate) life: Option<&'a [u8]>,
    /// An artisan pop's output for the day, which is what it sells.
    pub(crate) production_income: Option<&'a [u8]>,
    /// The inside of the pop's `ideology = { 3=15.9 4=30.4 ... }` block.
    pub(crate) ideology: Option<&'a [u8]>,
}

/// The most ideologies a pop's block is read for: the numbers the game gives
/// them run from 1, and a mod has a handful.
pub(crate) const IDEOLOGIES: usize = 16;

/// `3=15.99 4=30.45 ...`, however the lines are laid out: (number, percent).
pub(crate) fn parse_ideology(body: &[u8]) -> Vec<(usize, f64)> {
    let mut out = Vec::new();
    let mut words = body
        .split(|&c| c.is_ascii_whitespace() || c == b'=')
        .filter(|w| !w.is_empty());
    while let Some(k) = words.next() {
        if k == b"}" || k == b"{" {
            break;
        }
        let Some(v) = words.next() else { break };
        if v == b"}" {
            break;
        }
        if is_number_b(k) && is_number_b(v) {
            let n = to_int_b(k);
            if n >= 1 && (n as usize) <= IDEOLOGIES {
                out.push((n as usize, to_float_b(v)));
            }
        }
    }
    out
}

/// Every top-level block, as (key, content start, stop).
///
/// Found from the braces rather than the keys, exactly as Python does it: a
/// top-level block opens with `{` alone at column zero and its key is the
/// line above. Returns None if any brace has something other than a bare
/// `key=` above it -- a save reflowed by a text editor -- and then the caller
/// reads it a token at a time instead (`engine/walk.rs`), slower but coping.
pub(crate) fn top_level_blocks(bytes: &[u8]) -> Option<Vec<(&[u8], usize, usize)>> {
    let mut found: Vec<(&[u8], usize, usize)> = Vec::new();
    let mut pos = 0usize;
    while let Some(hit) = find_pair(bytes, b'\n', b'{', pos, bytes.len()) {
        let line = bytes[..hit].iter().rposition(|&c| c == b'\n').map_or(0, |i| i + 1);
        let mut key = &bytes[line..hit];
        if key.last() == Some(&b'\r') {
            key = &key[..key.len() - 1];
        }
        if key.last() != Some(&b'=') {
            return None;
        }
        let bare = &key[..key.len() - 1];
        if bare.is_empty() || !bare.iter().all(|&c| {
            c.is_ascii_alphanumeric() || c == b'_' || c == b'-' || c == b'.'
        }) {
            return None;
        }
        found.push((bare, hit + 2, line));
        pos = hit + 2;
    }
    if found.is_empty() {
        return None;
    }
    let mut out = Vec::with_capacity(found.len());
    for i in 0..found.len() {
        let stop = if i + 1 < found.len() { found[i + 1].2 } else { bytes.len() };
        out.push((found[i].0, found[i].1, stop));
    }
    Some(out)
}


/// A building's level, from either `{ 6.000 6.000 }` or `{ level=6 }`.
pub(crate) fn building_level(bytes: &[u8], open: usize, stop: usize) -> f64 {
    let close = match find(bytes, b"}", open, bytes.len()) {
        Some(i) if i <= stop => i,
        _ => return 0.0,
    };
    let inner = &bytes[open + 1..close];
    for line in inner.split(|&c| c == b'\n') {
        let line = trim_b(line);
        if let Some(eq) = line.iter().position(|&c| c == b'=') {
            let k = trim_b(&line[..eq]);
            let v = trim_b(&line[eq + 1..]);
            if k == b"level" || k == b"building_level" {
                return to_float_b(v);
            }
        }
    }
    // A bare pair: the first number in the block is the level.
    for word in inner.split(|&c| (c as char).is_ascii_whitespace()) {
        if !word.is_empty() && is_number_b(word) {
            return to_float_b(word);
        }
    }
    0.0
}

pub(crate) struct Scan {
    pub(crate) world_pop: i64,
    pub(crate) owners: Vec<(i64, Sym, Sym)>,
    /// (province, the name the save gives it), for owned provinces.
    pub(crate) names: Vec<(i64, Sym)>,
    pub(crate) nations: FxMap<Vec<u8>, Nation>,
    // The order nations were first seen, which is the order the file names
    // them. Python builds its dict that way and rows are written by walking
    // it, so emitting them alphabetically reordered every CSV in the run
    // while leaving the report -- which aggregates -- looking identical.
    pub(crate) seen: Vec<Vec<u8>>,
    pub(crate) pop_ids: Vec<i64>,
    pub(crate) pop_kinds: Vec<Sym>,
    /// One row per owned province that holds people: (province, its biggest
    /// culture, its biggest religion, `layer_pack`). The map layers read it.
    pub(crate) layers: Vec<(i64, Sym, Sym, i64)>,
    /// (province, railroad level, fort level, what its RGO and artisans made
    /// in a day, in hundredths) for the same provinces.
    pub(crate) extra: Vec<(i64, i64, i64, i64)>,
    /// (province, each ideology's share of its people in thousandths, from
    /// ideology number 1 up) for the same provinces.
    pub(crate) ideology: Vec<(i64, Vec<i64>)>,
    /// (province, the good its RGO makes, how many work it) for every
    /// province with an RGO that names a good.
    pub(crate) rgo: Vec<(i64, Sym, i64)>,
    /// How many RGO employment records named a pop that the province has
    /// (and that is big enough to hold that many workers), and how many did
    /// not. Pop types are numbered from 1 in the order of `pop_types`; a
    /// run where the second count is not small is reading the numbers wrong.
    pub(crate) job_ok: i64,
    pub(crate) job_bad: i64,
}

/// A province's figures in one number: its pops (up to 2^26), its literacy in
/// thousandths, and the shares its biggest culture and religion hold, also in
/// thousandths. Ten bits each, so none can spill into the next.
pub(crate) fn layer_pack(size: i64, literacy: f64, culture: f64, religion: f64) -> i64 {
    let m = |x: f64| ((x * 1000.0).round() as i64).clamp(0, 1023);
    (size.clamp(0, (1 << 26) - 1) << 30) | (m(literacy) << 20) | (m(culture) << 10) | m(religion)
}



/// One province block, attributing its pops to the owner.
///
/// The line shapes are the ones Python's `PROVINCE_FIELDS` matches, and the
/// depth is load-bearing: one tab is the province's own fields and the line
/// that opens a pop, two tabs are that pop's numbers. A save written at any
/// other depth is not one the game wrote.
pub(crate) fn read_province(
    bytes: &[u8],
    at: usize,
    stop: usize,
    pid: i64,
    pop_types: &[Vec<u8>],
    mob_types: &[Vec<u8>],
    scan: &mut Scan,
    rules: &FxMap<Vec<u8>, PopulationRules>,
    referenced_pops: &FxSet<i64>,
    population_groups: &FxMap<i64, i64>,
) {
    let mut owner: Option<&[u8]> = None;
    let mut controller: Option<&[u8]> = None;
    let mut colonial_flag: i64 = 0;
    let mut cores: Vec<&[u8]> = Vec::new();
    let mut pops: Vec<Pop> = Vec::new();
    let mut naval_base = 0.0f64;
    let mut fort = 0.0f64;
    let mut railroad = 0.0f64;
    let mut current: Option<usize> = None;
    let mut in_rgo = false;
    let mut rgo_income = 0.0f64;
    let mut rgo_goods: Option<&[u8]> = None;
    let mut rgo_jobs: Vec<(Sym, i64, i64)> = Vec::new();
    let (mut job_type, mut job_index) = (0i64, 0i64);
    let mut pname: Option<&[u8]> = None;

    let mut i = at;
    while i < stop {
        let nl = match find(bytes, b"\n\t", i, bytes.len()) {
            Some(n) if n < stop => n,
            _ => break,
        };
        let mut p = nl + 1;
        let mut depth = 0usize;
        while p < stop && bytes[p] == b'\t' {
            depth += 1;
            p += 1;
        }
        let end = crate::text::find_newline(bytes, p, stop).unwrap_or(stop);
        let line = &bytes[p..end];
        i = end;
        // Python's province pattern reaches exactly two levels -- one tab for
        // the province's own fields, two for a pop's -- so a deeper line is
        // passed over whole, before anything looks inside it. Most of a
        // province is deeper: every pop's ideology and issues, twenty-odd
        // lines of numbers nothing here reads, which used to be searched for
        // an `=` and have their key checked only to be dropped after.
        if depth > 2 {
            // Inside an RGO, a worker record is five tabs in:
            //   province_pop_id={ province_id=1  index=1  type=9 }   count=1129
            // `type` counts pop types from 1 in `pop_types`' order, `index`
            // is the pop's place among the province's pops of that type.
            if in_rgo && depth == 5 {
                if let Some(v) = line.strip_prefix(b"type=") {
                    job_type = to_int_b(trim_b(v));
                } else if let Some(v) = line.strip_prefix(b"index=") {
                    job_index = to_int_b(trim_b(v));
                } else if let Some(v) = line.strip_prefix(b"count=") {
                    let n = to_int_b(trim_b(v));
                    if n > 0 && job_type >= 1 && (job_type as usize) <= pop_types.len() {
                        rgo_jobs.push((names::intern(&pop_types[job_type as usize - 1]), job_index, n));
                    }
                    job_type = 0;
                    job_index = 0;
                }
            }
            continue;
        }
        let eq = match line.iter().position(|&c| c == b'=') {
            Some(e) => e,
            None => continue,
        };
        let key = &line[..eq];
        let mut value = &line[eq + 1..];
        if value.last() == Some(&b'\r') {
            value = &value[..value.len() - 1];
        }
        if key.is_empty() || key.iter().any(|&c| {
            (c as char).is_ascii_whitespace() || c == b'{' || c == b'}' || c == b'"'
        }) {
            continue;
        }

        if depth == 2 && in_rgo {
            if key == b"last_income" {
                rgo_income = to_float_b(trim_b(value));
            } else if key == b"goods_type" {
                rgo_goods = Some(unquote_b(trim_b(value)));
            }
            continue;
        }

        if depth == 2 {
            if let Some(idx) = current {
                let slot = &mut pops[idx];
                let own = matches!(key, b"id" | b"size" | b"money" | b"con" | b"mil" | b"literacy"
                                        | b"life_needs");
                // `\t(id|size|...)=([^\r\n]+)` wants a value: with none the
                // line matches nothing, and the field keeps what it had.
                if own && value.is_empty() {
                    continue;
                }
                // Each overwrites, as `current[slot] = value` does: the last wins.
                if key == b"id" {
                    slot.id = Some(trim_end_b(value));
                } else if key == b"size" {
                    slot.size = Some(trim_end_b(value));
                } else if key == b"money" {
                    slot.money = Some(trim_end_b(value));
                } else if key == b"con" {
                    slot.con = Some(trim_end_b(value));
                } else if key == b"mil" {
                    slot.mil = Some(trim_end_b(value));
                } else if key == b"literacy" {
                    slot.literacy = Some(trim_end_b(value));
                } else if key == b"life_needs" {
                    slot.life = Some(trim_end_b(value));
                } else if key == b"production_income" {
                    slot.production_income = Some(trim_end_b(value));
                } else if key == b"ideology" {
                    // A block: its numbers sit on lines of their own, which
                    // the line scan above never stops at, so read it here.
                    if let Some(open) = find(bytes, b"{", end, bytes.len()) {
                        if open < stop {
                            if let Some(close) = find(bytes, b"}", open, bytes.len()) {
                                if close <= stop {
                                    slot.ideology = Some(&bytes[open + 1..close]);
                                }
                            }
                        }
                    }
                } else {
                    // Culture by elimination: a field the game does not name,
                    // whose value is not a number. The value must also begin
                    // with something that is neither a digit nor the end of
                    // the line, which is what Python's pattern demands, so a
                    // block opening like `ideology=` is not a culture.
                    let starts_right = match value.first().copied() {
                        Some(c) => c != b'\r' && c != b'\n' && !c.is_ascii_digit(),
                        None => false,
                    };
                    if starts_right
                        && slot.culture.is_none()
                        && !pop_known(key)
                        // `float(g4.rstrip())`: as written, quotes and all.
                        && !is_number_b(trim_end_b(value))
                    {
                        slot.culture = Some(key);
                        slot.religion = Some(unquote_b(trim_end_b(value)));
                    }
                }
            }
            continue;
        }

        // A province-level field. Anything here closes the pop above it.
        let trimmed = trim_b(value);
        in_rgo = key == b"rgo" && (trimmed.is_empty() || trimmed[0] == b'{');
        if !trimmed.is_empty() && trimmed[0] != b'{' {
            current = None;
            if key == b"owner" {
                owner = Some(unquote_b(trimmed));
            } else if key == b"controller" {
                controller = Some(unquote_b(trimmed));
            } else if key == b"core" {
                cores.push(unquote_b(trimmed));
            } else if key == b"colonial" {
                colonial_flag = to_int_b(trimmed);
            } else if key == b"name" {
                pname = Some(unquote_b(trimmed));
            }
        } else if pop_types.iter().any(|t| t.as_slice() == key) {
            pops.push(Pop { kind: key, ..Default::default() });
            current = Some(pops.len() - 1);
        } else {
            current = None;
            if key == b"naval_base" || key == b"fort" || key == b"railroad" {
                if let Some(brace) = find(bytes, b"{", end, bytes.len()) {
                    if brace < stop {
                        let level = building_level(bytes, brace, stop);
                        if key == b"naval_base" {
                            naval_base = level;
                        } else if key == b"fort" {
                            fort = level;
                        } else {
                            railroad = level;
                        }
                    }
                }
            }
        }
    }

    let parts = Parts { owner, controller, colonial_flag, cores, pops, naval_base, fort, railroad, rgo_income, rgo_goods, rgo_jobs, name: pname };
    accumulate(parts, pid, mob_types, scan, rules, referenced_pops, population_groups);
}

/// What a province block says, however it was read: the flat scan above or
/// the token walk (`engine::walk`).
pub(crate) struct Parts<'a> {
    pub(crate) owner: Option<&'a [u8]>,
    pub(crate) controller: Option<&'a [u8]>,
    pub(crate) colonial_flag: i64,
    pub(crate) cores: Vec<&'a [u8]>,
    pub(crate) pops: Vec<Pop<'a>>,
    pub(crate) naval_base: f64,
    pub(crate) fort: f64,
    pub(crate) railroad: f64,
    pub(crate) rgo_income: f64,
    pub(crate) rgo_goods: Option<&'a [u8]>,
    /// The RGO's employment records: (pop type, the pop's place among the
    /// province's pops of that type, how many of it work there).
    pub(crate) rgo_jobs: Vec<(Sym, i64, i64)>,
    pub(crate) name: Option<&'a [u8]>,
}

/// A province's pops to its owner's record, and its owner, its pop ids and
/// its people to the save's own bookkeeping.
#[allow(clippy::too_many_arguments)]
pub(crate) fn accumulate(
    parts: Parts,
    pid: i64,
    mob_types: &[Vec<u8>],
    scan: &mut Scan,
    rules: &FxMap<Vec<u8>, PopulationRules>,
    referenced_pops: &FxSet<i64>,
    population_groups: &FxMap<i64, i64>,
) {
    let Parts { owner, controller, colonial_flag, cores, pops, naval_base, fort, railroad, rgo_income, rgo_goods, rgo_jobs, name } = parts;
    // Counted before the owner check: land nobody has colonised still holds
    // people, and they are still part of the world.
    for pop in &pops {
        scan.world_pop += pop.size.map_or(0, to_int_b);
    }
    let owner = match owner {
        Some(o) if !o.is_empty() => o,
        _ => return,
    };
    // Who works this province's RGO: each record names a pop by its type and
    // its place among the province's pops of that type, so one that is not
    // there, or is smaller than the count, says the type numbers were read wrong.
    let mut employed = 0i64;
    for (kind, index, count) in &rgo_jobs {
        employed += *count;
        let kind_name = names::text(*kind).as_bytes();
        let size = pops.iter().filter(|p| p.kind == kind_name).nth(*index as usize)
            .map(|p| p.size.map_or(0, to_int_b));
        if size.is_some_and(|s| s >= *count) { scan.job_ok += 1 } else { scan.job_bad += 1 }
    }
    let held = controller.filter(|c| !c.is_empty()).unwrap_or(owner);
    let owner_name = names::intern(owner);
    let held_name = if held == owner { owner_name } else { names::intern(held) };
    scan.owners.push((pid, owner_name, held_name));
    if let Some(n) = name {
        if !n.is_empty() {
            scan.names.push((pid, names::intern(n)));
        }
    }

    if !scan.nations.contains_key(owner) {
        scan.seen.push(owner.to_vec());
    }
    let nat = scan.nations.entry(owner.to_vec()).or_default();
    nat.provinces += 1;
    if cores.iter().any(|c| *c == owner) {
        nat.cores.push(pid);
    }
    if colonial_flag != 0 {
        nat.colonial.push((pid, colonial_flag));
    }
    if held != owner {
        nat.occupied.push(pid);
    }
    if naval_base > 0.0 {
        nat.ports += 1;
        nat.naval_base_levels += naval_base;
        if naval_base > nat.max_naval_base {
            nat.max_naval_base = naval_base;
        }
    }
    nat.fort_levels += fort;
    nat.railroad_levels += railroad;
    for (kind, _, count) in &rgo_jobs {
        nat.rgo_jobs.add(*kind, *count);
    }
    if let Some(g) = rgo_goods.filter(|g| !g.is_empty()) {
        scan.rgo.push((pid, names::intern(g), employed));
    }
    let nat = scan.nations.get_mut(owner).unwrap();
    if rgo_income != 0.0 {
        nat.rgo_income += rgo_income;
        let good = names::intern(rgo_goods.unwrap_or(b""));
        match nat.rgo_by_good.iter_mut().find(|(g, _)| *g == good) {
            Some(slot) => slot.1 += rgo_income,
            None => nat.rgo_by_good.push((good, rgo_income)),
        }
    }
    for pop in &pops {
        nat.artisan_income += pop.production_income.map_or(0.0, to_float_b);
    }

    let country = rules.get(owner);
    let home = !country.is_some_and(|r| r.colonial.contains(&pid));
    let group = *population_groups.get(&pid).unwrap_or(&pid);
    let mut province_pop = 0;
    let mut province_literate = 0.0;
    let mut by_culture: Vec<(Sym, i64)> = Vec::new();
    let mut by_religion: Vec<(Sym, i64)> = Vec::new();
    let mut by_ideology = [0.0f64; IDEOLOGIES + 1];
    let mut joint: Vec<u8> = Vec::with_capacity(48);

    for pop in &pops {
        if let Some(id) = pop.id {
            let id = to_int_b(id);
            if referenced_pops.contains(&id) {
                scan.pop_ids.push(id);
                scan.pop_kinds.push(names::intern(pop.kind));
            }
        }
        let size = pop.size.map_or(0, to_int_b);
        if size <= 0 {
            continue;
        }
        // Each name is looked up once for the pop, here, and then handed on.
        let kind = names::intern(pop.kind);
        let culture = pop.culture.map(names::intern);
        let candidate = culture.is_some()
            && mob_types.iter().any(|t| t.as_slice() == pop.kind);
        let accepted = culture.is_some_and(|c|
            country.is_some_and(|r| r.accepted.contains(&c)));
        let mob = match culture {
            Some(culture) if candidate && accepted => Some((kind, culture)),
            _ => None,
        };
        let nat = scan.nations.get_mut(owner).unwrap();
        nat.total_pop += size;
        nat.pop_by_type.add(kind, size);
        if province_pop == 0 {
            if !nat.population_by_state.contains_key(&group) {
                nat.population_order.push(group);
            }
            nat.population_by_state.entry(group).or_default().provinces += 1;
        }
        let state = nat.population_by_state.get_mut(&group).unwrap();
        state.types.add(kind, size);
        if let Some(culture) = culture { state.cultures.add(culture, size); }
        if let Some(culture) = culture {
            match by_culture.iter_mut().find(|(c, _)| *c == culture) {
                Some(slot) => slot.1 += size,
                None => by_culture.push((culture, size)),
            }
            if let Some(religion) = pop.religion.map(names::intern) {
                match by_religion.iter_mut().find(|(c, _)| *c == religion) {
                    Some(slot) => slot.1 += size,
                    None => by_religion.push((religion, size)),
                }
            }
        }
        if pop.kind == b"soldiers" {
            if home { nat.soldiers_noncolonial += size; }
            nat.soldier_pops_at.entry(pid).or_default().push(size);
        }
        province_pop += size;
        if let Some(body) = pop.ideology {
            for (n, v) in parse_ideology(body) {
                by_ideology[n] += v * size as f64 / 100.0;
            }
        }
        if let Some(life) = pop.life {
            let got = to_float_b(life);
            if got < 1.0 {
                nat.life_unmet += size;
            }
            if got < STARVING_BELOW {
                nat.starving += size;
            }
        }
        if let Some(c) = pop.culture {
            joint.clear();
            joint.extend_from_slice(pop.kind);
            joint.push(b'|');
            joint.extend_from_slice(c);
            nat.pop_by_type_culture.add(names::intern(&joint), size);
        }
        if let Some(culture) = culture {
            nat.pop_by_culture.add(culture, size);
            if let Some(religion) = pop.religion.map(names::intern) {
                nat.pop_by_religion.add(religion, size);
            }
            if let Some((k, c)) = mob {
                nat.mobilizable.push((k, c, size, pid));
            } else if candidate && !accepted {
                nat.mob_excluded_culture += size;
            }
        }
        let literate = pop.literacy.map_or(0.0, to_float_b) * size as f64;
        nat.literacy_weighted += literate;
        province_literate += literate;
        nat.con_weighted += pop.con.map_or(0.0, to_float_b) * size as f64;
        nat.mil_weighted += pop.mil.map_or(0.0, to_float_b) * size as f64;
        nat.money_total += pop.money.map_or(0.0, to_float_b);
    }
    if province_pop > 0 {
        // The first of equals wins, which is file order and so repeatable.
        let top = |v: &[(Sym, i64)]| v.iter().fold(None::<(Sym, i64)>, |best, &(k, n)|
            match best { Some((_, m)) if m >= n => best, _ => Some((k, n)) });
        let share = |v: Option<(Sym, i64)>| v.map_or(0.0, |(_, n)| n as f64 / province_pop as f64);
        let (c, r) = (top(&by_culture), top(&by_religion));
        let none = names::intern(b"");
        scan.layers.push((pid, c.map_or(none, |x| x.0), r.map_or(none, |x| x.0),
            layer_pack(province_pop, province_literate / province_pop as f64, share(c), share(r))));
        let made = rgo_income + pops.iter().map(|p| p.production_income.map_or(0.0, to_float_b)).sum::<f64>();
        scan.extra.push((pid, railroad as i64, fort as i64, (made * 100.0).round() as i64));
        let mut shares: Vec<i64> = (1..=IDEOLOGIES)
            .map(|n| (by_ideology[n] / province_pop as f64 * 1000.0).round() as i64)
            .collect();
        while shares.last() == Some(&0) {
            shares.pop();
        }
        scan.ideology.push((pid, shares));
    }
    let nat = scan.nations.get_mut(owner).unwrap();
    if province_pop > 0 {
        let state = nat.population_by_state.get_mut(&group).unwrap();
        state.total += province_pop;
        state.literate += province_literate;
    }
    if home {
        nat.pop_noncolonial += province_pop;
        nat.literacy_noncolonial += province_literate;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn scan() -> Scan {
        Scan { world_pop: 0, owners: Vec::new(), names: Vec::new(), nations: FxMap::default(), pop_ids: Vec::new(),
               pop_kinds: Vec::new(), seen: Vec::new(), layers: Vec::new(), extra: Vec::new(), ideology: Vec::new(),
               rgo: Vec::new(), job_ok: 0, job_bad: 0 }
    }

    /// As `PROVINCE_FIELDS` reads a pop: a field with no value is no field,
    /// the last of a repeated one stands, and the culture test is `float()`
    /// of the value as written, quotes and all.
    #[test]
    fn pop_lines_are_read_as_python_reads_them() {
        let block = b"1=\n{\n\towner=\"ENG\"\n\tfarmers=\n\t{\n\t\tid=5\n\t\tid=7\n\t\tsize=100\n\t\tsize=\n\t\tlife_needs=\n\t\tbritish=\"1\"\n\t}\n}\n";
        let mut s = scan();
        let mut referenced = FxSet::default();
        referenced.insert(7);
        read_province(block, 3, block.len(), 1, &[b"farmers".to_vec()], &[], &mut s,
                      &FxMap::default(), &referenced, &FxMap::default());
        let nat = &s.nations[&b"ENG".to_vec()];
        assert_eq!(nat.total_pop, 100);
        assert_eq!(nat.starving, 0);
        assert_eq!(s.pop_ids, vec![7]);
        assert_eq!(nat.pop_by_culture.order, vec![names::intern(b"british")]);
    }
}
