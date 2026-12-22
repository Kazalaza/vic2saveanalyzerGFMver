import re, sys, os
P = '/home/claude/an/template.py'
T = open('/tmp/template_pre50.py', encoding='utf8').read()
D = '/home/claude/an/tools/'
def rd(n):
    return open(D + n, encoding='utf8').read() if os.path.exists(D + n) else ''
def once(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:80])
    return s.replace(old, new)

# 1. the tab buttons, in the order of the groups
tabs = [('nations', 'World', 'true'), ('chronicle', 'Chronicle', 'false'), ('geo', 'Geopolitics', 'false'),
        ('country', 'Countries', 'false'), ('compare', 'Compare', 'false'), ('pops', 'Population', 'false'), ('stability', 'Stability', 'false'),
        ('economy', 'Economy', 'false'), ('industry', 'Industry', 'false'), ('market', 'Market', 'false'),
        ('military', 'Military', 'false'), ('wars', 'Wars', 'false'), ('tech', 'Technology', 'false')]
mods = {'chronicle': 'chron2.js', 'geo': 'geo.js', 'stability': 'stab.js', 'industry': 'ind.js'}
tabs = [t for t in tabs if t[0] not in mods or os.path.exists(D + mods[t[0]])]
m = re.search(r'    <button class="tab" role="tab" id="tab-nations".*?(?=    <button type="button" class="themebtn")', T, re.S)
assert m
T = T[:m.start()] + ''.join('    <button class="tab" role="tab" id="tab-%s" aria-controls="panel-%s" aria-selected="%s">%s</button>\n' % (k, k, sel, lab) for k, lab, sel in tabs) + T[m.end():]
# 2. panels
shells = rd('shells.html')
keep = [k for k in mods if os.path.exists(D + mods[k])]
parts = re.split(r'(?=  <!-- ============ )', shells)
shells = ''.join(p for p in parts if not p.strip() or any(('============ %s ============' % {'geo': 'GEOPOLITICS'}.get(k, k.upper()) in p) for k in keep))
T = once(T, '  <!-- ============ MILITARY ============ -->\n', shells + '  <!-- ============ MILITARY ============ -->\n')
# 3. css
T = once(T, '.mk-matrix thead th{white-space:normal;vertical-align:bottom}\n', '.mk-matrix thead th{white-space:normal;vertical-align:bottom}\n' + rd('s50.css') + rd('s50_more.css') + rd('ch.css'))
# 4. the saves each view follows
T = once(T, "'tab-country': 'ctsave'};", "'tab-country': 'ctsave', 'tab-industry': 'indsave', 'tab-stability': 'stsave', 'tab-geo': 'geosave'};")
# 5. navigation hooks
T = once(T, "    document.getElementById(t.getAttribute('aria-controls')).hidden = !on;\n  });\n}\n",
         "    document.getElementById(t.getAttribute('aria-controls')).hidden = !on;\n  });\n  if (typeof navSync === 'function') navSync(id);\n  if (id === 'tab-chronicle' && typeof chShow === 'function') chShow();\n}\n")
T = once(T, "      if (!tabs[at].hidden) break;", "      if (!tabs[at].hidden && !tabs[at].classList.contains('off')) break;")
# 6. javascript
js = ''.join(rd(f) + '\n' for f in ['s5.js', 'nav.js', 'ind.js', 'stab.js', 'geo.js', 'chron.js', 'chron2.js', 'elect.js', 'atl_geo.js', 'atl_text.js', 'atl_map.js', 'atl_style.js', 'atl_page.js'])
assert '"""' not in js
T = once(T, '\ngoodsPicker.set(topMovers(6));\ndrawChart();\ndrawMilPies();', '\n' + js + 'goodsPicker.set(topMovers(6));\ndrawChart();\ndrawMilPies();')
inits = 'navInit(); ' + ''.join(f + '(); ' for f, k in [('stInit', 'stability'), ('geoInit', 'geo'), ('indInit', 'industry'), ('chInit', 'chronicle')] if k in keep)
T = once(T, 'mkInit(); ctInit();\n', 'mkInit(); ctInit();\n' + inits.strip() + '\n')
# 7. the country map export: the atlas plate, with the old picture as a fallback (its states now one colour)
T = once(T, "const cv=await populationExportDraw();", "let cv;try{cv=await atlasExportEncoded();}catch(e){console.warn('atlas export, falling back',e);cv=await populationExportDraw();}")
T = once(T, "else table[p]=shade(populationRegionOf(p)??p);", "else table[p]=base;")
T = once(T, 'title="Save a styled picture of this view as a PNG: the map on a poster with a title, shallows round the coast and a halo round the country, with the names and shading you have switched on"',
         'title="Save this view as an atlas plate (PNG): the country in one colour on aged paper, with coasts, boundaries, railways between the large cities, lettering and a key"')
# 8. the plate follows the State names and Country name switches; both start on (a plate without names is not an atlas), and a choice already made is kept
T = once(T, "let popShowCountryName=popSwitch('popcname','popCountryName',false);", "let popShowCountryName=popSwitch('popcname','popCountryName',true);")
T = once(T, "try{popShowStates=localStorage.getItem('popStateNames')==='1';}catch(e){}", "popShowStates=true;try{const sn=localStorage.getItem('popStateNames');if(sn!==null)popShowStates=sn==='1';}catch(e){}")
T = once(T, 'title="Write each state\'s name on the map, as it is called in this save">State names', 'title="Write each state\'s name on the map and on the exported plate, as it is called in this save">State names')
T = once(T, 'title="Write the country\'s own name across its land">Country name', 'title="Write the country\'s own name across its land, on the map and on the exported plate">Country name')
# 9. a switch of its own for the names of seas (the Names switch is for the neighbouring countries)
T = once(T, '<button id="popnames" aria-pressed="true" title="Name the neighbouring countries on the map">Names</button>', '<button id="popnames" aria-pressed="true" title="Name the neighbouring countries on the map">Names</button>\n              <button id="popseas" aria-pressed="true" title="Name the seas, straits and lakes on the exported plate, in blue italics">Seas</button>')
T = once(T, "else if(id==='popinsets')popInsets=now;else popShowCities=now;", "else if(id==='popinsets')popInsets=now;else if(id==='popseas')popShowSeas=now;else popShowCities=now;")
T = once(T, "let popInsets=popSwitch('popinsets','popInsets',true);", "let popInsets=popSwitch('popinsets','popInsets',true);\nlet popShowSeas=popSwitch('popseas','popSeas',true);")
# 10. the Electorate card on the Countries tab, after the government card; the page no longer says every reform is missing
T = once(T, "host.append(econH('div', {class: 'ct-grid'}, govBox, popBox, ecoBox, milBox, techBox, dipBox));", "host.append(econH('div', {class: 'ct-grid'}, govBox, ctElectorate(tag, date), popBox, ecoBox, milBox, techBox, dipBox));")
T = once(T, "'Ruling party and the reforms passed are not stored in this report yet.'", "'The ruling party and the reforms other than the voting laws are not stored in this report yet.'")
# 11. the plate carries the vote too (a switch of its own, on by default)
T = once(T, '<button id="popseas" aria-pressed="true"', '<button id="popvote" aria-pressed="true" title="Add the upper house result and who may vote to the exported plate">Vote</button>\n              <button id="popseas" aria-pressed="true"')
T = once(T, "else if(id==='popseas')popShowSeas=now;", "else if(id==='popseas')popShowSeas=now;else if(id==='popvote')popShowVote=now;")
T = once(T, "let popShowSeas=popSwitch('popseas','popSeas',true);", "let popShowSeas=popSwitch('popseas','popSeas',true);\nlet popShowVote=popSwitch('popvote','popVote',true);")
# 12. GDP and GDP per capita in place of the game-unit output layers (the nation layers and the state ones)
T = once(T, "  // What a nation made, from the Economy tab: the dollar estimate, and the game's own output beside it\n", "  // What a nation made, from the Economy tab: the dollar estimate\n")
T = once(T, "  {key: 'e:output', label: 'Output (game units)', scale: 'log', kind: 'count'},\n  {key: 'e:pc', label: 'Output per capita (game units)', scale: 'lin', kind: 'num3'},\n", "")
T = once(T, ", 'e:output': 'output', 'e:pc': 'pc'};", "};")
T = once(T, "{key: 'p:gdp', label: 'Output by state', level: 'province', kind: 'count', scale: 'log', output: true}", "{key: 'p:gdp', label: 'GDP by state (estimated, 1990 $)', level: 'province', kind: 'usd', scale: 'log', output: true}")
T = once(T, "{key: 'p:gdppc', label: 'Output per 1,000 people (by state)', level: 'province', kind: 'count', scale: 'lin', output: true}", "{key: 'p:gdppc', label: 'GDP per capita by state (estimated, 1990 $)', level: 'province', kind: 'usdpc', scale: 'lin', output: true}")
T = once(T, """    out = new Map();
    for (const s of states.values()) {
      const e = {g: s.made + s.fac, made: s.made, fac: s.fac, pop: s.pop, pc: s.pop > 0 ? (s.made + s.fac) / s.pop * 1000 : 0};
      for (const pid of s.pids) out.set(pid, e);
    }""", """    // The dollar estimate of the Economy tab, spread over the nation's states so that they add up to its GDP: the
    // subsistence-and-services floor goes by people, the rest by what each state made.
    const eco = econData(date), made = new Map();
    for (const [key, s] of states) { const o = +key.split('|')[0]; made.set(o, (made.get(o) || 0) + s.made + s.fac); }
    out = new Map();
    for (const [key, s] of states) {
      const o = +key.split('|')[0], g = s.made + s.fac, r = eco.byTag.get(MAP.tags[o]), T = made.get(o) || 0;
      const gdp = eco.floor * s.pop * ECON_PEOPLE + (r && T > 0 ? (r.gdp - r.gdpO) * g / T : eco.k * g);
      const e = {g, made: s.made, fac: s.fac, pop: s.pop, pc: s.pop > 0 ? g / s.pop * 1000 : 0, gdp, gdppc: s.pop > 0 ? gdp / (s.pop * ECON_PEOPLE) : 0};
      for (const pid of s.pids) out.set(pid, e);
    }""")
T = once(T, "return e ? (key === 'p:gdp' ? e.g : e.pc) : 0;", "return e ? (key === 'p:gdp' ? e.gdp : e.gdppc) : 0;")
T = once(T, """    if (!e) return bit('Output', 'no figure');
    const f = v => mapLayerFormat({def: {kind: 'count'}}, v);
    return bit('Output in state', f(e.g) + ' a day') + bit('Per 1,000 people', f(e.pc)) + bit('Factories', f(e.fac));""", """    if (!e) return bit('GDP', 'no figure');
    return bit('GDP of the state', econMoney(e.gdp)) + bit('Per person', econMoneyPc(e.gdppc)) + bit('People', Math.round(e.pop * ECON_PEOPLE).toLocaleString());""")
T = once(T, "const fmt = v => P.def.kind === 'pct' ? (v * 100).toFixed(0) + '%' : mapLayerFormat({def: {kind: 'count'}}, v);", "const fmt = v => P.def.kind === 'pct' ? (v * 100).toFixed(0) + '%' : mapLayerFormat({def: P.def}, v);")
T = once(T, "const fmt=v=>P.def.kind==='pct'?(v*100).toFixed(0)+'%':mapLayerFormat({def:{kind:'count'}},v);", "const fmt=v=>P.def.kind==='pct'?(v*100).toFixed(0)+'%':mapLayerFormat({def:P.def},v);")
# 13. the plate follows Cities (now on by default) and has switches for Railways and Provinces
T = once(T, '<button id="popcities" aria-pressed="false" title="Mark the largest cities in view with a dot and a name: the most populous provinces of this country">Cities</button>',
         '<button id="popcities" aria-pressed="true" title="Mark the cities with a dot and a name, on the map and on the exported plate: the most populous provinces of this country and of its neighbours">Cities</button>\n              <button id="poprails" aria-pressed="true" title="Draw the railways on the exported plate: lines between the cities, from the railroad levels the save holds">Railways</button>\n              <button id="popprovs" aria-pressed="true" title="Draw the faint lines between provinces on the exported plate">Provinces</button>\n              <button id="popweb" aria-pressed="false" title="Draw the exported plate like an online map: flat colours, plain lettering, an information card on the map, instead of the atlas sheet">Web map</button>')
T = once(T, "else if(id==='popvote')popShowVote=now;", "else if(id==='popvote')popShowVote=now;else if(id==='poprails')popShowRails=now;else if(id==='popprovs')popShowProvs=now;else if(id==='popweb')popWebMap=now;")
T = once(T, "let popShowCities=popSwitch('popcities','popCities',false);", "let popShowCities=popSwitch('popcities','popCities',true);")
T = once(T, "let popShowVote=popSwitch('popvote','popVote',true);", "let popShowVote=popSwitch('popvote','popVote',true);\nlet popShowRails=popSwitch('poprails','popRails',true);\nlet popShowProvs=popSwitch('popprovs','popProvs',true);\nlet popWebMap=popSwitch('popweb','popWeb',false);")
# 14. the plate is large: say so on the button
T = once(T, 'Save this view as an atlas plate (PNG): the country', 'Save this view as a large atlas plate (PNG, up to about 16,000 pixels wide, as large as the browser can make): the country')
open(P, 'w', encoding='utf8').write(T)
print('patched', len(T), 'tabs:', [t[0] for t in tabs])
