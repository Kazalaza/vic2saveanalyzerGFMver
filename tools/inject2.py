"""Test data for step 52: a finished report's data with the `industry` section of a scanner-made report placed on one of its saves,
and that save's pop-type figures (for the nations both reports know) replaced by the scanner report's, so jobs and people fit.
usage: inject2.py SRC_REPORT SCANNER_REPORT DEST_REPORT [DATE]"""
import re, sys, base64, gzip, json
src_p, sc_p, dest_p = sys.argv[1:4]
src = open(src_p, encoding='utf8').read()
m = re.search(r'const PACKED = "([^"]*)";', src)
d = json.loads(gzip.decompress(base64.b64decode(m.group(1))))
sc = json.loads(gzip.decompress(base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{5000,})"', open(sc_p, encoding='utf8').read()).group(1))))
when = sys.argv[4] if len(sys.argv) > 4 else d['dates'][-1]
ind = sc['industry']
(old,) = ind['plants'].keys()
for k in ('check', 'rgo', 'plants', 'jobs'): ind[k] = {when: ind[k][old]}
d['industry'] = ind
n = 0
for tag, by in sc['pops'].items():
    if tag in d['pops'] and old in by:
        d['pops'][tag][when] = by[old]; n += 1
packed = base64.b64encode(gzip.compress(json.dumps(d, separators=(',', ':')).encode('utf8'), 6)).decode()
open(dest_p, 'w', encoding='utf8').write(src[:m.start(1)] + packed + src[m.end(1):])
print('ok', when, 'pops replaced for', n, 'nations; plants', len(ind['plants'][when]) // 7)
