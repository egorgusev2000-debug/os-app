"""Рентген-неон: тёмное тело, светящиеся контуры каждой мышцы, вылепленный рельеф, гладкая голова."""
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# --- поле мышц: одна функция и для свечения, и для лепки
rep("  function muscleMap(d, names) {\n    const key = names.join('|'); if (MMAP[key]) return MMAP[key];\n    const nv = d.nv, out = new Float32Array(nv * 2); if (!names.length) return (MMAP[key] = out);",
"""  // the finer division of the surface, for the relief: every head of a muscle by itself
  const RELIEF = {
    traps: SHAPES.traps, chest: SHAPES.chest, abs: SHAPES.abs, obl: SHAPES.obliques, serr: SHAPES.serratus, lats: SHAPES.lats, glutes: SHAPES.glutes, rot: SHAPES.rotator, scm: SHAPES.neckFlex,
    erect: [{ v: 'b', p: [[0.8, 97], [0.8, 122], [3.0, 122], [4.8, 112], [3.6, 97]], dir: [0, 1] }],
    dF: [{ b: 'ua', p: [[-42, 0.02], [0, -0.14], [38, -0.17], [52, 0.12], [72, 0.52], [40, 0.42], [6, 0.32]], dir: [0, 1] }],
    dM: [{ b: 'ua', p: [[42, -0.18], [112, -0.18], [112, 0.12], [88, 0.54], [76, 0.54], [56, 0.12]], dir: [0, 1] }],
    dR: [{ b: 'ua', p: [[116, -0.17], [165, -0.12], [205, 0.04], [160, 0.34], [94, 0.52], [116, 0.12]], dir: [0, 1] }],
    bi: SHAPES.biceps,
    brach: [{ b: 'ua', p: [[52, 0.52], [84, 0.6], [92, 0.8], [66, 0.98], [52, 0.86]], dir: [0, 1] }],
    triL: [{ b: 'ua', p: [[146, 0.22], [108, 0.4], [112, 0.62], [150, 0.8], [172, 0.62], [172, 0.3]], dir: [0, 1] }],
    triM: [{ b: 'ua', p: [[178, 0.16], [178, 0.62], [200, 0.82], [236, 0.62], [240, 0.32], [208, 0.08]], dir: [0, 1] }],
    fBr: [{ b: 'fa', p: [[30, -0.1], [76, -0.12], [92, 0.16], [62, 0.5], [34, 0.66], [22, 0.3]], dir: [0, 1] }],
    fFl: [{ b: 'fa', p: [[14, 0.06], [16, 0.34], [2, 0.7], [-44, 0.72], [-92, 0.42], [-84, 0.08], [-30, 0.02]], dir: [0, 1] }],
    fEx: [{ b: 'fa', p: [[98, 0.02], [98, 0.3], [84, 0.68], [126, 0.72], [168, 0.4], [156, 0.08]], dir: [0, 1] }],
    qR: [{ b: 'th', p: [[-6, 0.1], [-20, 0.34], [-19, 0.64], [0, 0.86], [21, 0.64], [26, 0.34], [16, 0.08]], dir: [0, 1] }],
    qL: [{ b: 'th', p: [[34, 0.12], [30, 0.5], [26, 0.72], [22, 0.88], [44, 0.92], [76, 0.76], [92, 0.44], [72, 0.12]], dir: [0, 1] }],
    qM: [{ b: 'th', p: [[-24, 0.52], [-24, 0.72], [-14, 0.9], [-26, 0.98], [-52, 0.93], [-64, 0.76], [-48, 0.52]], dir: [0, 1] }],
    sart: [{ b: 'th', p: [[-14, 0.04], [-32, 0.34], [-34, 0.48], [-58, 0.48], [-70, 0.7], [-88, 0.66], [-66, 0.24], [-36, 0.0]], dir: [0, 1] }],
    hB: [{ b: 'th', p: [[176, 0.2], [142, 0.36], [118, 0.6], [118, 0.9], [138, 1.0], [156, 0.84], [174, 0.62]], dir: [0, 1] }],
    hS: [{ b: 'th', p: [[184, 0.2], [184, 0.62], [204, 0.84], [220, 1.0], [240, 0.88], [242, 0.56], [220, 0.32]], dir: [0, 1] }],
    cL: [{ b: 'sh', p: [[176, 0.05], [138, 0.04], [112, 0.2], [116, 0.38], [146, 0.52], [176, 0.44]], dir: [0, 1] }],
    cM: [{ b: 'sh', p: [[184, 0.05], [220, 0.03], [250, 0.2], [246, 0.42], [214, 0.58], [184, 0.46]], dir: [0, 1] }],
    tib: SHAPES.tibialis,
    per: [{ b: 'sh', p: [[70, 0.06], [100, 0.12], [104, 0.44], [92, 0.74], [74, 0.74], [68, 0.36]], dir: [0, 1] }]
  };
  const HIGH = { chest: 0.75, abs: 0.5, glutes: 0.55, obl: 0.3, serr: 0.35, traps: 0.4, lats: 0.5, rot: 0.35, scm: 0.35, erect: 0.5, tib: 0.25, per: 0.25, sart: 0.25, fBr: 0.4, fFl: 0.35, fEx: 0.35, brach: 0.3 };
  // The body as a sculptor sees it: each muscle head rises a little over its outline and a groove runs round it.
  function sculpt(d) {
    const nv = d.nv, m = new Float32Array(nv).fill(-9), h = new Float32Array(nv);
    muscleMap(d, Object.keys(RELIEF), RELIEF, (v, dd, fd, nm) => {
      const e = Math.min(dd, (fd - 0.3) * 7); if (e > m[v]) m[v] = e;
      const x = Math.max(0, e), q = (HIGH[nm] || 0.45) * (1 - Math.exp(-x * x / 5.5)); if (q > h[v]) h[v] = q;
    });
    const P0 = d.P, id = new Int32Array(nv), map = new Map(); let n = 0;
    for (let v = 0; v < nv; v++) { const k = Math.round((P0[v * 3] + 100) * 50) * 4e8 + Math.round((P0[v * 3 + 1] + 20) * 50) * 2e4 + Math.round((P0[v * 3 + 2] + 60) * 50); let i = map.get(k); if (i === undefined) { i = n++; map.set(k, i); } id[v] = i; }
    const P = new Float32Array(P0), I = d.IDX, A = new Float32Array(n * 3), B = new Float32Array(n * 3);
    for (let v = 0; v < nv; v++) { const g = h[v] * 1.35 - 0.24 * Math.exp(-m[v] * m[v] / 0.5); for (let k = 0; k < 3; k++) P[v * 3 + k] += d.N[v * 3 + k] * g; }
    // the light follows the new surface: the normals turn exactly as much as the surface did
    const face = (Q, T) => { for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ux = Q[b] - Q[a], uy = Q[b + 1] - Q[a + 1], uz = Q[b + 2] - Q[a + 2], wx = Q[c] - Q[a], wy = Q[c + 1] - Q[a + 1], wz = Q[c + 2] - Q[a + 2], x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx; for (let j = 0; j < 3; j++) { const o = id[I[t + j]] * 3; T[o] += x; T[o + 1] += y; T[o + 2] += z; } } };
    face(P0, A); face(P, B);
    for (let v = 0; v < nv; v++) {
      const o = id[v] * 3, la = Math.hypot(A[o], A[o + 1], A[o + 2]) || 1, lb = Math.hypot(B[o], B[o + 1], B[o + 2]) || 1, r = [0, 1, 2].map(k => d.N[v * 3 + k] + 1.9 * (B[o + k] / lb - A[o + k] / la)), l = Math.hypot(r[0], r[1], r[2]) || 1;
      for (let k = 0; k < 3; k++) d.N[v * 3 + k] = r[k] / l;
    }
    d.P = P; d.ML = m; return d;
  }
  function muscleMap(d, names, T, sink) {
    const key = names.join('|'); if (!sink && MMAP[key]) return MMAP[key];
    const nv = d.nv, out = new Float32Array(sink ? 0 : nv * 3); if (!sink) for (let v = 0; v < nv; v++) out[v * 3 + 2] = d.ML ? d.ML[v] : -9; if (!names.length) return (MMAP[key] = out);""")
rep("names.forEach(nm => (SHAPES[nm] || []).forEach(S => {","names.forEach(nm => ((T || SHAPES)[nm] || []).forEach(S => {")
rep("        let g = 0, f = 0;\n        if (S.sole)","        let g = 0, f = 0, dd = -9, fd = 1;\n        if (S.sole)")
rep("          g = st(-0.9, 0.9, best);\n","          g = st(-0.9, 0.9, best); dd = best;\n")
rep("          g = st(-0.9, 0.9, sd(poly, u, y)) * side * (1 - st(0.55, 0.95, arm)) * (S.leg ? 1 : 1 - st(0.7, 1, leg)) * (1 - st(0.75, 1, hd) * 0.8);",
"          dd = sd(poly, u, y); fd = side * (1 - st(0.55, 0.95, arm)) * (S.leg ? 1 : 1 - st(0.7, 1, leg)) * (1 - st(0.75, 1, hd) * 0.8);\n          if (sink && S.cut) S.cut.forEach(c => { dd = Math.min(dd, Math.abs(y - c) - 0.25); });\n          g = st(-0.9, 0.9, dd) * fd;")
rep("        if (g > out[v * 2]) { out[v * 2] = g; out[v * 2 + 1] = f; }","        if (sink) { if (dd > -4) sink(v, dd, fd, nm); } else if (g > out[v * 3]) { out[v * 3] = g; out[v * 3 + 1] = f; }")
rep("    return (MMAP[key] = out);\n  }","    return sink ? null : (MMAP[key] = out);\n  }")
rep("return Object.assign(m, { tex: src.tex","sculpt(m);\n    return Object.assign(m, { tex: src.tex")
rep("new Float32Array(d.nv * 2), gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(9); gl.vertexAttribPointer(9, 2,","muscleMap(d, []), gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(9); gl.vertexAttribPointer(9, 3,")
rep("in vec2 aMu;","in vec3 aMu;"); s=s.replace("out vec2 vMu;","out vec3 vMu;"); rep("in vec2 vMu;","in vec3 vMu;"); rep("vMu = vec2(0.0);","vMu = vec3(0.0, 0.0, -9.0);")
# --- вид
i=s.index("      // a body made of light and glass: a dark blue volume"); j=s.index("      // light passes slowly over the body",i)
s=s[:i]+"""      // X-ray light: the inside is almost black, everything that turns away from the eye glows, and a line of light
      // runs round every muscle; a working muscle does the same in ember
      float gm = uMuOn == 1 && uMode == 4 ? smoothstep(0.12, 0.62, vMu.x) * (0.25 + 0.75 * uGlowAmt) : 0.0;
      float mfb = 0.5 + 0.5 * sin(vMu.y * 7.5 + sin(vMu.y * 2.3) * 0.8); mfb = mix(mfb, 0.5, smoothstep(1.2, 2.8, fwidth(vMu.y) * 7.5));
      float fn = 1.0 - max(dot(N, V), 0.0), kd = clamp(dot(N, uL1) * 0.6 + 0.4, 0.0, 1.0);
      float ln = 0.0, lw = 0.0;
      if (uMuOn == 1 && uMode == 4) { float q = vMu.z, w = max(0.16, fwidth(q) * 0.9); ln = exp(-q * q / (w * w)) * min(1.0, 0.30 / w); lw = exp(-q * q / 1.1); }
      float fa = smoothstep(0.02, 0.45, dot(Ng, V));
      vec3 deep2 = mix(vec3(0.0008, 0.0035, 0.018), vec3(0.030, 0.0022, 0.0006), gm);
      vec3 mid2 = mix(vec3(0.010, 0.095, 0.62), vec3(0.80, 0.075, 0.008), gm);
      vec3 hot2 = mix(vec3(0.30, 0.66, 1.0), vec3(1.0, 0.44, 0.17), gm);
      c = deep2 + mid2 * (0.006 + 0.022 * kd * kd * ao + 0.80 * pow(fn, 2.5) + (0.10 * lw + 0.17 * ln) * fa * (0.35 + 0.65 * kd));
      c += hot2 * (0.42 * pow(fr, 4.5) * mix(0.45, 1.0, ao) + 0.12 * pow(fn, 6.0) + 0.045 * ln * fa * kd);
      c += mid2 * gm * (0.018 + 0.085 * mfb * mfb) * (0.25 + 0.75 * kd * kd);
      c += hot2 * pow(max(dot(N, H), 0.0), 40.0) * 0.05 * ao;
      vec3 ice = hot2;
"""+s[j:]
rep("c += ice * sweep * (0.05 + 0.35 * fr) * ao;","c += ice * sweep * (0.004 + 0.07 * fr) * ao;")
i=s.index("  if (uCine == 1 && uMuOn == 1) {"); j=s.index("  } else if (uAnat == 1) {",i)
s=s[:i]+"  if (uCine == 1 && uMuOn == 1 && uAnat == 0) {\n    g = 0.0;\n"+s[j:]
rep("smoothstep(0.38, 1.0, l)","smoothstep(0.20, 0.85, l)")
rep("texture(uB, vQ).rgb * 0.30 + texture(uB2, vQ).rgb * 0.42","texture(uB, vQ).rgb * 0.42 + texture(uB2, vQ).rgb * 0.62")
rep("            if (!pt.tex) return; gl.uniform1i(gsk.u.uMuOn, 0);","            if (!pt.tex || (cine && !st.anat)) return; gl.uniform1i(gsk.u.uMuOn, 0);")
open(P,'w',encoding='utf8').write(s); print('ok8g',len(s))
