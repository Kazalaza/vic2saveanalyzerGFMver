import re, sys
P = '/home/claude/an/template.py'
T = open('/tmp/template_pre49.py', encoding='utf8').read()
rd = lambda n: open('/home/claude/an/tools/' + n, encoding='utf8').read()

def once(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:70])
    return s.replace(old, new)

# 1. tab button
T = once(T, '    <button class="tab" role="tab" id="tab-nations" aria-controls="panel-nations" aria-selected="true">World</button>\n',
 '    <button class="tab" role="tab" id="tab-nations" aria-controls="panel-nations" aria-selected="true">World</button>\n'
 '    <button class="tab" role="tab" id="tab-country" aria-controls="panel-country" aria-selected="false">Countries</button>\n')
# 2. countries panel, before the military panel
T = once(T, '  <!-- ============ MILITARY ============ -->\n', rd('ctry.html') + '  <!-- ============ MILITARY ============ -->\n')
# 3. military view bar and the three new sections
T = once(T, '  <div role="tabpanel" id="panel-military" aria-labelledby="tab-military" hidden>\n    <section id="miloverview">',
 '  <div role="tabpanel" id="panel-military" aria-labelledby="tab-military" hidden>\n' + rd('mil.html') + '    <section id="miloverview">')
T = once(T, '      <div id="military-country" hidden></div>\n    </section>\n  </div>\n',
 '      <div id="military-country" hidden></div>\n    </section>\n' + rd('mil_sections.html') + '  </div>\n')
# 4. css
T = once(T, '.econ-history .chart-toolbar{margin-bottom:8px}\n', '.econ-history .chart-toolbar{margin-bottom:8px}\n' + rd('ctry.css'))
# 5. which select a view's dates follow
T = once(T, "'tab-tech': 'techsave', 'tab-economy': 'econsave', 'tab-market': 'prodsave'};",
 "'tab-tech': 'techsave', 'tab-economy': 'econsave', 'tab-market': 'prodsave', 'tab-country': 'ctsave'};")
# 6. javascript, then init
js = rd('mil.js') + '\n' + rd('ctry.js') + '\n'
T = once(T, '\ngoodsPicker.set(topMovers(6));\ndrawChart();\ndrawMilPies();', '\n' + js + 'goodsPicker.set(topMovers(6));\ndrawChart();\ndrawMilPies();')
T = once(T, 'econInit();\nsearchSelect(document.getElementById(\'prodgood\')', 'econInit();\nmkInit(); ctInit();\nsearchSelect(document.getElementById(\'prodgood\')')
# 7. links back to the country page from the military dossier and the economy page
T = once(T, "  header.append(back,nationFlag(row.tag),name,stamp);\n",
 "  const pageBtn = document.createElement('button'); pageBtn.type = 'button'; pageBtn.textContent = 'Country page →';\n"
 "  pageBtn.onclick = () => openCountry(row.tag, date);\n  header.append(back,nationFlag(row.tag),name,stamp,pageBtn);\n")
T = once(T, "    econH('span', {class: 'note', text: econ.date}));\n  page.append(header);",
 "    econH('span', {class: 'note', text: econ.date}),\n    econH('button', {type: 'button', text: 'Country page →', onclick: () => openCountry(tag, econ.date)}));\n  page.append(header);")
assert '"""' not in js
open(P, 'w', encoding='utf8').write(T)
print('patched', len(T))
