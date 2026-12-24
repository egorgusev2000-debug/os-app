"""Живые упоры: рука, на которую опираются, почти прямая; лопатка под весом не уезжает к кисти."""
import json,os
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
rep("S = girdle(Ft, S, ikH ? ikH.t : add(S, mv(mm(Ft, JL(p['a' + side], s)), [0, -1, 0])), s);","{ const g0 = girdle(Ft, S, ikH ? ikH.t : add(S, mv(mm(Ft, JL(p['a' + side], s)), [0, -1, 0])), s), ld = ikH && ikH.t[1] < 9 ? clamp((S[1] - ikH.t[1] - 26) / 12, 0, 1) * 0.8 : 0; S = ld ? add(S, mul(sub(g0, S), 1 - ld)) : g0; }")
# кошка-корова: спина действительно гнётся, волна идёт от таза к голове
rep("P(Q, { o: [0, 100, 0], sp: [-14, 0, 0], ch: [-10, 0, 0], nk: [-30, 0, 0] })","P(Q, { o: [0, 104, 0], sp: [-22, 0, 0], ch: [-17, 0, 0], nk: [-24, 0, 0], hd: [-10, 0, 0], sL: [0, -2], sR: [0, -2] })")
rep("P(Q, { r: [0, 51, 0], o: [0, 46, 0], sp: [24, 0, 0], ch: [22, 0, 0], nk: [30, 0, 0], sL: [0, 3], sR: [0, 3] }), { up: 1500, down: 1500, ha: 300, hb: 300 }","P(Q, { r: [0, 51, 0], o: [0, 40, 0], sp: [30, 0, 0], ch: [31, 0, 0], nk: [30, 0, 0], hd: [12, 0, 0], sL: [0, 4], sR: [0, 4] }), { up: 2100, down: 2100, ha: 350, hb: 350 }")
# запястье стоит на толщине ладони, а не на 4 см
rep("if (sp && !sp.rel && sp.t[1] <= (k[0] === 'H' ? 12 : 24)) lim.push({ t: sp.t, root,","if (sp && !sp.rel && sp.t[1] <= (k[0] === 'H' ? 12 : 24)) lim.push({ t0: sp.t, t: k[0] === 'H' && sp.t[1] < 6 ? [sp.t[0], 9.2, sp.t[2]] : sp.t, root,")
rep("!lim.some(l => l.t === sp.t)","!lim.some(l => l.t0 === sp.t)")
# темп чуть дышит: повторы не похожи на метроном
rep("st.t += dt * st.speed;","st.t += dt * st.speed * (1 + 0.05 * Math.sin(now * 0.00041) + 0.035 * Math.sin(now * 0.00103 + 1));",2)
f='/home/claude/app/new/strut.json'
if os.path.exists(f):
    o,h=json.load(open(f))
    rep("<script>/* src/engine/rig.js */","<script>/* supporting arms: found by tools/check/strut.py — [pelvis height, trunk pitch, pelvis depth] for every key pose, and the place of the hands */\n(function (K, H) {\n  const up = (p, x) => Object.assign({}, p, { r: [p.r[0], p.r[1] + x[0], p.r[2] + x[2]], o: [p.o[0], p.o[1] + x[1], p.o[2]] });\n  for (const id in K) { const d = MOVES[id]; if (d) d.kf = d.kf.map((k, i) => K[id][i] ? Object.assign({}, k, { p: up(k.p, K[id][i]) }) : k); }\n  for (const id in H) { const d = MOVES[id]; if (d) d.kf = d.kf.map(k => { const p = Object.assign({}, k.p); ['HL', 'HR'].forEach(h => { if (p[h] && p[h].t && p[h].t[1] < 9) p[h] = Object.assign({}, p[h], { t: [p[h].t[0] + (h === 'HL' ? 1 : -1) * H[id][0], p[h].t[1], p[h].t[2] + H[id][1]] }); }); return Object.assign({}, k, { p }); }); }\n})("+json.dumps(o,separators=(',',':'))+", "+json.dumps(h,separators=(',',':'))+");</script>\n<script>/* src/engine/rig.js */")
open(P,'w',encoding='utf8').write(s); print('ok8i',len(s))
