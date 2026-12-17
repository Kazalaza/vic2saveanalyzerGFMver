"""Build a test report: the template in this folder + the data of a finished report.   usage: mk.py [DEST] [SRC_REPORT]"""
import re, sys, importlib.util, os
here = os.path.dirname(os.path.abspath(__file__)) + '/..'
dest = sys.argv[1] if len(sys.argv) > 1 else here + '/out/report.html'
src = open(sys.argv[2] if len(sys.argv) > 2 else '/home/claude/work/user/report_new.html', encoding='utf8').read()
spec = importlib.util.spec_from_file_location('template', here + '/template.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
T = m.TEMPLATE
T = T.replace('mkInit(); ctInit();\n', 'mkInit(); ctInit();\nwindow.__ev = s => eval(s);\n', 1)  # test hook only
def grab(pat, flags=0):
    r = re.search(pat, src, flags); assert r, pat; return r.group(1)
vals = {
 '__DATA__': grab(r'const PACKED = "([^"]*)";'),
 '__DATAURL__': grab(r'const PACKED_URL = "([^"]*)";'),
 '__STATES__': grab(r'const STATE_CHUNKS = (\[.*?\]);\n', re.S),
 '__SPAN__': grab(r'<div class="tb-label">Span</div><div class="tb-value mono">(.*?)</div>'),
 '__SAVECOUNT__': grab(r'<div class="tb-label">Saves</div><div class="tb-value mono">(.*?)</div>'),
 '__NATIONCOUNT__': grab(r'<div class="tb-label">Nations</div><div class="tb-value mono">(.*?)</div>'),
 '__PRICESPAN__': grab(r'<h2>World prices &middot; <span>(.*?)</span>'),
}
for k, v in vals.items(): T = T.replace(k, v)
open(dest, 'w', encoding='utf8').write(T); print('wrote', dest, len(T))
