"""Женская фигура: та же анатомия на женском теле (MakeHuman CC0 + BodyParts3D CC BY 4.0)."""
import json
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read(); W=json.load(open('/home/claude/anat/metaw.json')); V='5'
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
rep("  const BODY = { sex: 'm' };","  const BODY = { sex: 'm', fig: 'm' };")
rep("    if (BODY.sex === sex) return false;\n","    // with the real body there are two figures on one skeleton; only the drawn one needs other proportions\n    if (typeof window !== 'undefined' && window.OS3H_M && window.OS3H_M.P) { if (BODY.fig === sex) return false; BODY.fig = sex; return true; }\n    if (BODY.sex === sex) return false;\n")
rep("      const sex = OS3D.BODY.sex;\n      if (SK","      const sex = OS3D.BODY.fig === 'f' ? 'w' : OS3D.BODY.sex;\n      if (SK")
rep("const src = sex === 'm' && typeof window","const src = (sex === 'm' || sex === 'w') && typeof window")
rep("if (!anatomize(m)) sculpt(m);","if (!anatomize(m, sex)) sculpt(m);")
rep("glb: src.feat });","glb: sex === 'w' ? FEATW : src.feat });")
i=s.index("  let BODYBIN;\n  function bodyBin() {"); j=s.index("  function glbData(sex) {"); f=s[i:j]
f=f.replace("  let BODYBIN;\n  function bodyBin() {\n    if (BODYBIN !== undefined) return BODYBIN;\n    BODYBIN = null;","  const BODYBINS = {};\n  const bodyBin = () => rawPng('body.png?v=%s', %d);\n  function rawPng(url, LEN) {\n    if (BODYBINS[url] !== undefined) return BODYBINS[url];\n    BODYBINS[url] = null;"%(V,json.load(open('/home/claude/anat/meta.json'))['len']))
import re
f=re.sub(r"x\.open\('GET', 'body\.png\?v=\d+', false\)","x.open('GET', url, false)",f); f=re.sub(r"const LEN = \d+, W = 1024","const W = 1024",f); f=f.replace("BODYBIN = out;","BODYBINS[url] = out;").replace("return BODYBIN;","return BODYBINS[url];")
assert 'BODYBIN ' not in f and 'BODYBIN;' not in f; s=s[:i]+f+"  const FEATW = "+json.dumps(W['feat'],separators=(',',':'))+";\n"+s[j:]
rep("  function anatomize(d) {\n    const B = bodyBin(), n = d.nv, o = 759064;","  function anatomize(d, sex) {\n    const B = bodyBin(), n = d.nv, o = 759064, fem = sex === 'w' ? rawPng('bodyw.png?v=%s', n * 3) : null; if (sex === 'w' && !fem) return false;"%V)
rep("const D = new Int8Array(B.buffer, B.byteOffset + o, n * 3), q = 3.8 / 127,","const D = fem ? new Int8Array(fem.buffer, fem.byteOffset, n * 3) : new Int8Array(B.buffer, B.byteOffset + o, n * 3), q = fem ? %.6f : 3.8 / 127,"%W['sc'])
rep("loadTex('an.jpg?v=4'","loadTex((sex === 'w' ? 'anw' : 'an') + '.jpg?v=%s'"%V); rep("loadTex('ad.jpg?v=4'","loadTex((sex === 'w' ? 'adw' : 'ad') + '.jpg?v=%s'"%V)
s=s.replace("an.jpg?v=4","an.jpg?v="+V).replace("ad.jpg?v=4","ad.jpg?v="+V).replace("am.png?v=4","am.png?v="+V)
rep("  try { const ss = surfaceSamples('m'); if (ss && OS3D.setSurface) OS3D.setSurface('m', ss); } catch (e) { }","  // the surface that touches the floor belongs to the figure on the screen\n  const _sb = OS3D.setBody; OS3D.setBody = sex => { const ch = _sb(sex); if (ch) { try { const ss = surfaceSamples(OS3D.BODY.fig === 'f' ? 'w' : OS3D.BODY.sex); if (ss) OS3D.setSurface(OS3D.BODY.sex, ss); } catch (e) { } } return ch; };\n  try { const ss = surfaceSamples('m'); if (ss && OS3D.setSurface) OS3D.setSurface('m', ss); } catch (e) { }")
open(P,'w',encoding='utf8').write(s); print('ok8j',len(s))
