"""Живое тело: плечевой пояс, мягкое плечо, пальцы, дыхание в записях, правка поз."""
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# --- плечевой пояс: ключица и лопатка идут за рукой
rep("  // frame from an axis (pointing from distal to proximal = local +Y) and a preferred front\n","""  // Shoulder girdle. The collarbone and the shoulder blade follow the arm: a hanging arm lets the shoulder drop and roll
  // in, an arm on its way up lifts it (about one degree for every two of the arm), a reach forward or back carries it along.
  const GD = { on: true };
  function girdle(Ft, S, to, s) {
    if (!GD.on) return S;
    const d = norm(sub(to, S)), x = (d[0] * Ft[0] + d[1] * Ft[3] + d[2] * Ft[6]) * s, y = d[0] * Ft[1] + d[1] * Ft[4] + d[2] * Ft[7], z = d[0] * Ft[2] + d[1] * Ft[5] + d[2] * Ft[8];
    const e = Math.acos(clamp(-y, -1, 1)) * 57.3, k = clamp((e - 20) / 140, 0, 1), up = k * k * (3 - 2 * k), low = 1 - clamp(e / 45, 0, 1);
    return add(S, mv(Ft, [(-1.5 * low - 3.2 * up + 0.8 * Math.max(0, x) * (1 - up)) * s, -2.6 * low + 6.4 * up, 0.6 * low + (z > 0 ? 3.4 : 2.6) * z]));
  }
  // frame from an axis (pointing from distal to proximal = local +Y) and a preferred front
""")
rep("""      const S = at(C7, Ft, [B.sh[0] * s, B.sh[1] + sc[0], B.sh[2] + sc[1]]);
      const ikH = relT(p['H' + side]);""","""      let S = at(C7, Ft, [B.sh[0] * s, B.sh[1] + sc[0], B.sh[2] + sc[1]]);
      const ikH = relT(p['H' + side]);
      S = girdle(Ft, S, ikH ? ikH.t : add(S, mv(mm(Ft, JL(p['a' + side], s)), [0, -1, 0])), s);""")
rep("MCN.forEach((n, i) => { sk[n] = qMat(o, i * 4); });","MCN.forEach((n, i) => { sk[n] = qMat(o, i * 4); }); const br = o[78] || 0; if (br) sk.Ft = mm(sk.Ft, rx(-0.9 * br));")
rep("sk['T' + d] = at(sk['W' + d], sk['Fw' + d], [0, -B.hand, 0]);","""sk['T' + d] = at(sk['W' + d], sk['Fw' + d], [0, -B.hand, 0]);
      { const S0 = sk['S' + d], S1 = add(girdle(sk.Ft, S0, sk['W' + d], g), [0, 0.35 * br, 0]), dl = sub(S1, S0);
        if (o[77]) { // the hands hold something or stand on the floor: they stay, the elbow gives
          const W = sk['W' + d], q = ik(S1, W, B.ua, B.fa, sub(sk['E' + d], mul(add(S0, W), 0.5))); sk['Fu' + d] = frameFrom(sub(S1, q[0]), colZ(sk['Fu' + d])); sk['Ff' + d] = frameFrom(sub(q[0], q[1]), colZ(sk['Ff' + d])); sk['E' + d] = q[0]; sk['W' + d] = q[1]; sk['T' + d] = at(q[1], sk['Fw' + d], [0, -B.hand, 0]);
        } else ['E', 'W', 'T'].forEach(q => { sk[q + d] = add(sk[q + d], dl); });
        sk['S' + d] = S1; }""")
rep("p.MC = mcAt(pr.clip, ms * (pr.def.mcs || 1)); return","p.MC = mcAt(pr.clip, ms * (pr.def.mcs || 1)); p.MC[77] = pr.def.keepW ? 1 : 0; p.MC[78] = 0; return")
rep("return { mount, still, render, points, prep, sample,","return { GD, mount, still, render, points, prep, sample,")
i=s.index("  function restModel() {"); j=s.index("\n  }",i)
print(s[i:j+4])
body=s[i:j+4]; s=s[:i]+body.replace("function restModel()","function restModel0()")+"\n  // the body was modelled with resting shoulders: its bind pose is solved without the shoulder girdle\n  function restModel() { const w = OS3D.GD.on; OS3D.GD.on = false; try { return restModel0(); } finally { OS3D.GD.on = w; } }"+s[j+4:]
# --- дыхание в записях движения
rep("      if (s.p.MC) return;\n","""      if (s.p.MC) { const q = ms / 1000, u = (q / 4.4) % 1; s.p.MC[78] = (u < 0.42 ? -Math.cos(Math.PI * u / 0.42) : Math.cos(Math.PI * (u - 0.42) / 0.58)); return; }
      // the weight never stands dead still over the feet
      if (s.p.FL && s.p.FR && !s.p.HL && !s.p.HR && s.p.r && s.p.r[1] > 45) { const q = ms / 1000; s.p.r = [s.p.r[0] + Math.sin(q * 0.83) * 0.45 + Math.sin(q * 0.37 + 1) * 0.35, s.p.r[1], s.p.r[2] + Math.sin(q * 0.59 + 2) * 0.35]; }
""")
# --- мягкое плечо: без «надутого» сустава
rep("  vec3 n = qrot(r, aN);\n  p.x *= uMir;","""  vec3 n = qrot(r, aN);
  { float wa = dot(aBW, vec4(equal(bi, ivec4(5)))) + dot(aBW, vec4(equal(bi, ivec4(11)))), wt = dot(aBW, vec4(lessThan(bi, ivec4(4)))), k = clamp(wa * wt * 5.0, 0.0, 1.0) * uShl;
    if (k > 0.01) { vec3 l = vec3(0.0); for (int i = 0; i < 4; i++) { vec4 q = uDQ[bi[i] * 2], e = uDQ[bi[i] * 2 + 1]; l += aBW[i] * (qrot(q, aP) + 2.0 * (q.w * e.xyz - e.w * q.xyz + cross(q.xyz, e.xyz))); } p = mix(p, l, k); } }
  p.x *= uMir;""")
rep("uniform vec3 uHO[2]; uniform mat3 uHF[2]; uniform vec2 uCurl;","uniform vec3 uHO[2]; uniform mat3 uHF[2]; uniform vec2 uCurl; const float uShl = 0.85;")
# --- пальцы: каждый сгибается по-своему, мизинец сильнее, большой палец лежит свободно
rep("void fingers(inout vec3 p, inout vec3 n, float curl) {\n  float y0 = p.y;","void fingers(inout vec3 p, inout vec3 n, float curl) {\n  float y0 = p.y, rl = 1.0 - smoothstep(0.55, 0.85, curl);\n  float cf = curl * mix(1.0, clamp(0.9 - 0.07 * p.z, 0.7, 1.2), rl);")
rep("float a = 0.78 * curl * tm,","float a = 0.78 * curl * mix(1.0, 0.62, rl) * tm,")
for a in("1.08","1.68","1.36"): rep(a+" * curl * fm",a+" * cf * fm")
# --- позы
for a,b in(("B.ua + B.fa, 0.968]","B.ua + B.fa, 0.991]"),("B.th + B.sn, 0.988]","B.th + B.sn, 0.994]")): rep(a,b,2)
rep("const SOFT_ARM = 0.03, SOFT_LEG = 0.015;","const SOFT_ARM = 0.009, SOFT_LEG = 0.007;")
rep("const QUAD = { r: [0, 52, 0], o: [0, 84, 0]","const QUAD = { r: [0, 52.5, 0], o: [0, 78.5, 0]")
rep("P(HK, Object.assign({ o: [0, -117, 0] }, FLOOR_ARMS)), { up: 1100, down: 1700, hb: 1200 })","P(HK, Object.assign({ o: [0, -111, 0], sp: [5, 0, 0], ch: [3, 0, 0] }, FLOOR_ARMS)), { up: 1100, down: 1700, hb: 1200 })")
rep("const PLANK = { r: [0, 41, -2], o: [0, 75, 0]","const PLANK = { r: [0, 45, -2], o: [0, 68, 0], sp: [2, 0, 0], ch: [-1, 0, 0]")
rep("floor: false, footlock: false, soles: d.soles, mc,","floor: false, footlock: false, soles: d.soles, keepW: /sun|squat|rdl|dead|swing/.test(mc), mc,")
rep("<script>/* упражнения с записью живого движения */\n","<script>/* упражнения с записью живого движения */\n['wall_angels', 'wall_elong', 'pushup'].forEach(k => { if (MOVES[k]) MOVES[k].grip = 0.08; });\n")
open(P,'w',encoding='utf8').write(s); print('ok8d',len(s))
