"""Руки не проходят сквозь тело; правка поз; схема «начало — работа» в общем стиле."""
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
rep("  // frame from an axis (pointing from distal to proximal = local +Y) and a preferred front\n","""  // The arms are solid: a forearm or a hand that ends up inside the head, the chest or a thigh is moved out to the skin.
  // Where the hand holds something or stands on the floor it stays, and only the elbow gives way.
  const inv = (F, d) => [F[0] * d[0] + F[3] * d[1] + F[6] * d[2], F[1] * d[0] + F[4] * d[1] + F[7] * d[2], F[2] * d[0] + F[5] * d[1] + F[8] * d[2]];
  function solidArm(sk, q, lock) {
    if (!GD.on) return;
    const ell = (F, o, p, r, m) => { const l = inv(F, sub(p, o)), a = [r[0] + m, r[1] + m, r[2] + m], e = Math.hypot(l[0] / a[0], l[1] / a[1], l[2] / a[2]); if (e >= 1 || e < 1e-3) return null; const n = norm([l[0] / (a[0] * a[0]), l[1] / (a[1] * a[1]), l[2] / (a[2] * a[2])]), dp = (1 - e) * Math.min(a[0], a[2]); return mv(F, mul(n, dp)); };
    const hit = (p, m) => {
      let b = null, bl = 0; const take = v => { if (v) { const l = len(v); if (l > bl) { bl = l; b = v; b.th = tg; } } }; let tg = 0;
      take(ell(sk.Fh, sk.HC, p, [7.6, 11.6, 9.8], m));
      { const l = inv(sk.Ft, sub(p, sk.L1)); if (l[1] > 0 && l[1] < 27) { const w = Math.min(1, l[1] / 5, (27 - l[1]) / 5), v = ell(sk.Ft, add(sk.L1, mv(sk.Ft, [0, l[1], 0])), p, [14.2, 50, 10.4], m); if (v) take(mul(v, w)); } }
      tg = 1; ['L', 'R'].forEach(g => { const A = sk['H' + g], B2 = sk['K' + g], ab = sub(B2, A), L2 = dot(ab, ab), k = clamp(dot(sub(p, A), ab) / L2, 0.12, 1), c = add(A, mul(ab, k)), d = sub(p, c), l = len(d), r = 8.3 - 2.9 * k + m; if (l < r && l > 1e-3) take(mul(d, (r - l) / l)); });
      return b;
    };
    for (let it = 0; it < 2; it++) {
      const E = sk['E' + q], W = sk['W' + q], T = sk['T' + q]; let pw = null, pl = 0, pt = null, tl = 0;
      [[0.45, 3.2], [0.75, 2.7], [1, 2.2]].forEach(([k, m]) => { const v = hit(add(E, mul(sub(W, E), k)), m); if (v) { const l = len(v); if (l > pl) { pl = l; pw = mul(v, k < 0.6 ? 1.25 : 1); pw.th = v.th; } } });
      [[0.45, 1.3], [0.9, 0.9]].forEach(([k, m]) => { const v = hit(add(W, mul(sub(T, W), k)), m); if (v) { const l = len(v); if (l > tl) { tl = l; pt = mul(v, k < 0.6 ? 1.4 : 1); pt.th = v.th; } } });
      const lw = lock && !(pw && !pw.th), lt = lock && !(pt && !pt.th); if (!pw && !(pt && !lt)) break;
      const S = sk['S' + q], md = mul(add(S, W), 0.5); let pole = sub(E, md); if (len(pole) < 1) pole = colZ(sk['Fu' + q]).map(v => -v);
      if (pw) pole = add(pole, mul(pw, 1.6));
      const W2 = lw || !pw ? W : add(W, pw), r = ik(S, W2, B.ua, B.fa, pole, 0);
      sk['Fu' + q] = frameFrom(sub(S, r[0]), colZ(sk['Fu' + q])); sk['Ff' + q] = frameFrom(sub(r[0], r[1]), colZ(sk['Ff' + q])); sk['E' + q] = r[0]; sk['W' + q] = r[1];
      let hd = sub(T, W); if (pt && !lt) hd = add(hd, pw ? mul(pt, 0.6) : pt);
      sk['Fw' + q] = frameFrom(mul(hd, -1), colZ(sk['Fw' + q])); sk['T' + q] = add(r[1], mul(norm(hd), B.hand));
    }
    // a hand on the head turns its palm to it, and half of that turn happens in the forearm, as in a real arm
    const H = mul(add(sk['W' + q], sk['T' + q]), 0.5), hd = norm(sub(sk['T' + q], sk['W' + q])), c = sub(sk.HC, H), dc = len(c), w = clamp((21 - dc) / 5, 0, 1);
    if (w > 0) {
      let n = sub(c, mul(hd, dot(c, hd))); if (len(n) > 1) {
        n = mul(norm(n), q === 'L' ? -1 : 1); const y = mul(hd, -1), z = cross(n, y), z0 = colZ(sk['Fw' + q]), zb = add(mul(z0, 1 - w), mul(z, w));
        if (len(zb) > 0.2) { sk['Fw' + q] = frameFrom(y, zb); const up = sub(sk['E' + q], sk['W' + q]), m = add(norm(colZ(sk['Ff' + q])), mul(norm(zb), 0.9 * w)); if (len(m) > 0.3) sk['Ff' + q] = frameFrom(up, m); }
      }
    }
  }
  // frame from an axis (pointing from distal to proximal = local +Y) and a preferred front
""")
rep("sk['Fth' + side] = Fth; sk['Fsh' + side] = Fsh; sk['Fa' + side] = Fa;\n    });\n    return sk;","sk['Fth' + side] = Fth; sk['Fsh' + side] = Fsh; sk['Fa' + side] = Fa;\n    });\n    ['L', 'R'].forEach(q => solidArm(sk, q, !!(p['H' + q] && !p['H' + q].rel)));\n    return sk;")
i=s.index("  function solveMC(o) {"); j=s.index("    return sk;",i); s=s[:j]+"    ['L', 'R'].forEach(q => solidArm(sk, q, !!o[77]));\n"+s[j:]
for a in("[k, root, L, max]",): assert a in s
s=s.replace("B.th + B.sn, 0.994]","B.th + B.sn, 0.9985]"); s=s.replace("SOFT_LEG = 0.007;","SOFT_LEG = 0.002;")
# позы
i=s.index("    neck_stretch: {"); j=s.index("    neck_iso: {"); s=s[:i]+"""    neck_stretch: {
      cam: { yaw: 14, pitch: 6 }, focus: 'upper', side: true, m: ['traps', 'neckSide'],
      kf: (() => { const f = (a, x) => P(ST, Object.assign({ aL: [2, 12, 0, 0], eL: 4, HR: { t: [0.5, 13.6, 1], rel: 'H', p: [-1, 0.25, 0.1], d: [0.72, -0.72, 0.05] } }, x, { nk: [a > 0 ? 4 : 0, -a, 0] })); return [{ p: f(3, {}), d: 1900, h: 500, a: 0.15 }, { p: f(33, { sL: [-2, 0] }), d: 1900, h: 3800, a: 1 }]; })()
    },
"""+s[j:]
rep("lR: [52, 34, 22, 0], kL: 88, kR: 92,","lR: [48, 0, 0, 0], kL: 88, kR: 88, FR: { t: [-63.1, 25, 5.8], p: [-0.2, 1.0, 0.75], d: [-0.87, 0.05, 0.48], u: [0.1, 0.95, 0.2] },")
rep("lR: [48, 0, 0, 0], kL: 88, kR: 88, aL: [172, 0, 0, 0], eL: 120, aR: [10, 30, 0, 0], eR: 80, nk: [0, 16, 0] }),\n","lR: [48, 0, 0, 0], kL: 88, kR: 88, FR: { t: [-63.1, 25, 5.8], p: [-0.2, 0.05, 1], d: [-0.87, 0, 0.48], u: [0, 1, 0] }, aL: [172, 0, 0, 0], eL: 120, aR: [10, 30, 0, 0], eR: 80, nk: [0, 16, 0] }),\n")
rep("      cam: { yaw: 15, pitch: 30 }, side: true, m: ['glutes', 'abductors']","      cam: { yaw: 172, pitch: 34 }, side: true, m: ['glutes', 'abductors']")
i=s.index("    clamshell: sit({"); j=s.index("hb: 500 })",i); b=s[i:j]; assert b.count("aR: [10, 30, 0, 0], eR: 80")==2; s=s[:i]+b.replace("aR: [10, 30, 0, 0], eR: 80","HR: { t: [38, 5, 27], p: [-0.3, 0.4, 1], d: [0.7, -0.05, 0.5] }")+s[j:]
rep("const STAND = { r: [0, 97.5, 0]","const STAND = { r: [0, 97.9, -0.6]")
rep("{ t: [s * 22, -62, 0], rel: 'H', p: [s, -1, -0.5], d: [s * 0.1, -1, 0.15] }","{ t: [s * 22, -75, 3], rel: 'H', p: [s, 0, -1], d: [0, -1, 0.12] }")
rep("    const gap = r && r.hgap;","    ['L', 'R'].forEach((q, i) => { if (!held[i]) { const c = [0, 1, 2].map(k => (sk['W' + q][k] + sk['T' + q][k]) / 2 - sk.HC[k]), d = Math.hypot(c[0], c[1], c[2]), k = clamp((21 - d) / 5, 0, 1); out[i] = out[i] * (1 - k) + 0.24 * k; } });\n    const gap = r && r.hgap;")
# схема
rep("{ paused: true, interactive: false, pad: 0.12, anatomy: true, palette: SCHEME_PAL });\n  if (!m || !m.drawNow) { try { m && m.destroy(); } catch (e) { } cv.remove(); return null; }\n  return (TH.scheme = m);","{ paused: true, interactive: false, pad: 0.1, cine: true, still: true });\n  if (!m || !m.drawNow) { try { m && m.destroy(); } catch (e) { } cv.remove(); return null; }\n  return (TH.scheme = m);")
rep("if (cine && skin) drawSpine(sk, cam, X, mir);","if (cine && skin && !opts.still) drawSpine(sk, cam, X, mir);")
rep("background: linear-gradient(180deg, #F3F5F8, #DCE2E8); color: #1A2230; }","background: radial-gradient(120% 90% at 50% 40%, #0C1730 0%, #050914 70%); color: #E8E4F5; }")
rep("letter-spacing: .06em; color: #5A6577; }","letter-spacing: .06em; color: #9FB0D0; }")
rep(".sch-a svg { width: 22px; height: 22px; color: #C0322B; }",".sch-a svg { width: 22px; height: 22px; color: #F08A4B; }")
rep("font-size: 13.5px; color: #2B3544; padding: 2px 4px 0; }","font-size: 13.5px; color: #D5DAE8; padding: 2px 4px 0; }")
rep(".sch-m b { color: #C0322B; }",".sch-m b { color: #F08A4B; }")
rep("const front = { HL: { t: [3, 4, 11], rel: 'H', p: [1, -0.6, 0.4], d: [-0.3, 0.4, -0.8] }, HR: { t: [-3, 4, 11], rel: 'H', p: [-1, -0.6, 0.4], d: [0.3, 0.4, -0.8] } };","const front = { HL: { t: [8.5, -3, 13], rel: 'H', p: [1, -0.8, 0.3], d: [-0.55, 1, -0.12] }, HR: { t: [-8.5, -3, 13], rel: 'H', p: [-1, -0.8, 0.3], d: [0.55, 1, -0.12] } };")
rep("const back = { HL: { t: [4, 2, -10], rel: 'H', p: [1, 0.5, 0], d: [-0.6, 0.3, 0.6] }, HR: { t: [-4, 2, -10], rel: 'H', p: [-1, 0.5, 0], d: [0.6, 0.3, 0.6] } };","const back = { HL: { t: [11, 0, -8], rel: 'H', p: [1, 0.3, 0.1], d: [-1, 0.35, -0.3] }, HR: { t: [-11, 0, -8], rel: 'H', p: [-1, 0.3, 0.1], d: [1, 0.35, -0.3] } };")
rep("HL: { t: [9.5, 2, 1], rel: 'H', p: [1, -1, 0], d: [0, 1, 0] }","HL: { t: [12, -4, 3], rel: 'H', p: [1, -1, 0], d: [-0.12, 1, 0] }")
rep("HR: { t: [-9.5, 2, 1], rel: 'H', p: [-1, -1, 0], d: [0, 1, 0] }","HR: { t: [-12, -4, 3], rel: 'H', p: [-1, -1, 0], d: [0.12, 1, 0] }")
rep("aL: [176, 18, 0, 0], aR: [176, 18, 0, 0], eL: 4, eR: 4 })), { up: 1800, down: 1800, hb: 1200 })","aL: [172, -7, 0, 0], aR: [172, -7, 0, 0], eL: 4, eR: 4 })), { up: 1800, down: 1800, hb: 1200 })")
rep("aL: [80, 0, 0, -20], aR: [80, 0, 0, -20], eL: 20, eR: 20 }), { d: 1100, hb: 500 })","aL: [80, 4, 0, -4], aR: [80, 4, 0, -4], eL: 20, eR: 20 }), { d: 1100, hb: 500 })")
rep("o: [0, 95, -2]" if False else "r: [0, 95, -2], o: [0, 138, 0], sp: [-4, 0, 0], ch: [-6, 0, 0], nk: [-6, 0, 0]","r: [0, 95, -2], o: [0, 146, 0], sp: [-2, 0, 0], ch: [-2, 0, 0], nk: [4, 0, 0]")
rep("o: [0, 52, 0], sp: [18, 0, 0], ch: [14, 0, 0], nk: [24, 0, 0], sL: [0, 3], sR: [0, 3] }), { up: 1500","o: [0, 46, 0], sp: [24, 0, 0], ch: [22, 0, 0], nk: [30, 0, 0], sL: [0, 3], sR: [0, 3] }), { up: 1500")
rep("P(HK, Object.assign({ o: [0, -114, 0] }, FLOOR_ARMS))","P(HK, Object.assign({ o: [0, -110, 0], sp: [5, 0, 0], ch: [3, 0, 0] }, FLOOR_ARMS))")
s=s.replace("Object.assign({ o: [0, -116, 0]","Object.assign({ sp: [5, 0, 0], ch: [3, 0, 0], o: [0, -111, 0]")
rep("const MUSCLE_RU = { ","const MUSCLE_RU = { neckFlex: 'передние мышцы шеи', neckExt: 'задние мышцы шеи', neckSide: 'боковые мышцы шеи', pelvicFloor: 'мышцы тазового дна', rearDelts: 'задние дельтовидные', ")
open(P,'w',encoding='utf8').write(s); print('ok8f',len(s))
