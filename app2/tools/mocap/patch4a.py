import json
s=open('/home/claude/app/index5.html',encoding='utf8').read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a); assert n==cnt,(n,a[:120]); s=s.replace(a,b)
clips=json.load(open('/home/claude/mc/clips.json'))
rep("  function solve(p) {\n","""  /* ---------- recorded human motion ----------
     Clips from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu, free for any use), carried over to this
     skeleton by tools/mocap: world rotations of 17 bones, the pelvis and the shoulders, evenly spaced over a loop. */
  const MCN = ['Fp', 'Fl', 'Ft', 'Fn', 'Fh', 'FuL', 'FfL', 'FwL', 'FthL', 'FshL', 'FaL', 'FuR', 'FfR', 'FwR', 'FthR', 'FshR', 'FaR'];
  const MCD = {};
  function mcClip(name) {
    if (MCD[name]) return MCD[name];
    const c = (window.OS3_CLIPS || {})[name]; if (!c) return null;
    const b = atob(c.d), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
    return (MCD[name] = { n: c.n, ms: c.ms, v: new Int16Array(u.buffer), w: 77 });
  }
  // smooth in time: a cubic through four neighbouring frames, so the recorded curve keeps its natural speed changes
  function mcAt(c, ms) {
    const x = (((ms / c.ms) % 1) + 1) % 1 * c.n, i = Math.floor(x) % c.n, f = x - Math.floor(x), W = c.w, v = c.v, o = new Array(W);
    const I = [(i - 1 + c.n) % c.n, i, (i + 1) % c.n, (i + 2) % c.n].map(k => k * W);
    const f2 = f * f, f3 = f2 * f, k0 = -0.5 * f3 + f2 - 0.5 * f, k1 = 1.5 * f3 - 2.5 * f2 + 1, k2 = -1.5 * f3 + 2 * f2 + 0.5 * f, k3 = 0.5 * f3 - 0.5 * f2;
    for (let b = 0; b < 17; b++) {
      const q = b * 4, ref = I[1] + q, sg = I.map(k => (v[k + q] * v[ref] + v[k + q + 1] * v[ref + 1] + v[k + q + 2] * v[ref + 2] + v[k + q + 3] * v[ref + 3]) < 0 ? -1 : 1);
      let l = 0; for (let j = 0; j < 4; j++) { const z = v[I[0] + q + j] * sg[0] * k0 + v[I[1] + q + j] * k1 + v[I[2] + q + j] * sg[2] * k2 + v[I[3] + q + j] * sg[3] * k3; o[q + j] = z; l += z * z; }
      l = Math.sqrt(l) || 1; for (let j = 0; j < 4; j++) o[q + j] /= l;
    }
    for (let j = 68; j < W; j++) o[j] = (v[I[0] + j] * k0 + v[I[1] + j] * k1 + v[I[2] + j] * k2 + v[I[3] + j] * k3) / 100;
    return o;
  }
  const qMat = (o, k) => { const x = o[k], y = o[k + 1], z = o[k + 2], w = o[k + 3]; return [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]; };
  function solveMC(o) {
    const at = (base, F, v) => add(base, mv(F, v)), sk = {}, r = o.slice(68, 71);
    MCN.forEach((n, i) => { sk[n] = qMat(o, i * 4); });
    sk.P0 = r; sk.SB = at(r, sk.Fp, B.sb); sk.L1 = at(sk.SB, sk.Fl, [0, B.lum, 0]); sk.C7 = at(sk.L1, sk.Ft, [0, B.tho, 0]); sk.HB = at(sk.C7, sk.Fn, [0, B.neck, 0]); sk.HC = at(sk.HB, sk.Fh, B.headC); sk.fwd = mv(sk.Fp, [0, 0, 1]);
    [['L', 1, 71], ['R', -1, 74]].forEach(([d, g, q]) => {
      sk['S' + d] = at(sk.C7, sk.Ft, [o[q], o[q + 1], o[q + 2]]); sk['E' + d] = at(sk['S' + d], sk['Fu' + d], [0, -B.ua, 0]); sk['W' + d] = at(sk['E' + d], sk['Ff' + d], [0, -B.fa, 0]); sk['T' + d] = at(sk['W' + d], sk['Fw' + d], [0, -B.hand, 0]);
      sk['H' + d] = at(r, sk.Fp, [B.hipW * g, 0, 0]); sk['K' + d] = at(sk['H' + d], sk['Fth' + d], [0, -B.th, 0]); sk['A' + d] = at(sk['K' + d], sk['Fsh' + d], [0, -B.sn, 0]); sk['Toe' + d] = at(sk['A' + d], sk['Fa' + d], B.toe); sk['Heel' + d] = at(sk['A' + d], sk['Fa' + d], B.heel);
    });
    return sk;
  }

  function solve(p) {
    if (p.MC) return solveMC(p.MC);
""")
rep("    if (def._pr) return def._pr;\n","    if (def._pr) return def._pr;\n    const clip = def.mc && mcClip(def.mc);\n")
rep("    def._pr = { def, kfs, total, tmpl: kfs[0].p, dirs, avo };","    def._pr = { def, kfs, total: clip ? clip.ms / (def.mcs || 1) : total, tmpl: kfs[0].p, dirs, avo, clip };")
rep("    const { kfs, total } = pr;\n    const n = kfs.length;\n","    const { kfs, total } = pr;\n    const n = kfs.length;\n    if (pr.clip) { const p = unflat(kfs[0].v, pr.tmpl); p.MC = mcAt(pr.clip, ms * (pr.def.mcs || 1)); return { p, a: kfs[0].a, i: 0, k: 0 }; }\n")
rep("    return (s, ms) => {\n      LAGS.forEach","    return (s, ms) => {\n      if (s.p.MC) return;\n      LAGS.forEach")
# перевод упражнений на записи живого движения
rep("  const sit = o => Object.assign({ ground: 'torso', mat: true }, o);\n","""  const sit = o => Object.assign({ ground: 'torso', mat: true }, o);
  // движения, снятые с живых людей (без записи остаётся прежняя анимация)
  const live = (id, mc, o) => { if (!(window.OS3_CLIPS || {})[mc]) return; const d = MOVES[id] || {}; MOVES[id] = Object.assign({ cam: d.cam || { yaw: 25, pitch: 4 }, m: d.m || [], props: d.props, mat: d.mat, kf: [{ p: PZ.STAND, d: 1000, a: 0.75 }], floor: false, footlock: false, mc }, o); };
""")
rep("    MOVES.me_sit = {","    live('me_stand', 'idle', { cam: { yaw: 14, pitch: 3 } });\n    live('me_walk', 'walk', { cam: { yaw: 32, pitch: 4 }, grip: 0.45 });\n    MOVES.me_sit = {")
k=s.index("      { p: up(9, 14, {}), d: 1500, a: 0 }"); k=s.index("] };",k)+4
s=s[:k]+"\n    live('me_win', 'win', { cam: { yaw: 12, pitch: 3 }, grip: 0.14 });"+s[k:]
k=s.index("<script>/* src/engine/mannequin.js */") if "<script>/* src/engine/mannequin.js */" in s else s.index("<script>",s.index("body-male-4.js"))
s=s[:k]+"<script>/* src/data/clips.js — записи движений живых людей */\nwindow.OS3_CLIPS = "+json.dumps(clips,separators=(',',':'))+";\n</script>\n"+s[k:]
open('/home/claude/app/index6.html','w',encoding='utf8').write(s); print('ok',len(s))
