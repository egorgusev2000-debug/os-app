"""Гладкая сетка, мягкие суставы, мышцы настоящей формы."""
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
rep("out vec4 vLm; out vec2 vUV;`;","out vec4 vLm; out vec2 vUV; out vec2 vMu;`;")
rep("vLm = vec4(0.0, -1.0, 0.0, 0.0);`;","vLm = vec4(0.0, -1.0, 0.0, 0.0); vMu = vec2(0.0);`;")
rep("in float aRel; in vec2 aUV;\n","in float aRel; in vec2 aUV; in vec2 aMu;\n")
rep("vLm = aLm; vUV = aUV;\n","vLm = aLm; vUV = aUV; vMu = aMu;\n")
rep("in vec4 vCl; in vec4 vLm; in vec2 vUV;\n","in vec4 vCl; in vec4 vLm; in vec2 vUV; in vec2 vMu; uniform int uMuOn;\n")
rep("gl.bindAttribLocation(p, 8, 'aUV');","gl.bindAttribLocation(p, 8, 'aUV'); gl.bindAttribLocation(p, 9, 'aMu');")
rep("    if (i >= uNM2) break;\n","    if (i >= uNM2 || uMuOn == 1) break;\n")
rep("""  if (uAnat == 1) {
    // the whole working muscle is filled""","""  float mfib = 0.0;
  if (uMuOn == 1 && uMode == 4) { g = vMu.x; mfib = 0.5 + 0.5 * sin(vMu.y * 7.5 + sin(vMu.y * 2.3) * 0.8); }
  if (uCine == 1 && uMuOn == 1) {
    // a working muscle glows from inside with its own shape: warm fibres under the glass of the body
    float gm = smoothstep(0.12, 0.62, g), kd = clamp(dot(N, uL1) * 0.75 + 0.25, 0.0, 1.0), nv = max(dot(N, V), 0.0), lv = uGlowAmt;
    float edge = 1.0 - smoothstep(0.0, 1.0, abs(g - 0.34) / max(fwidth(g) * 1.3, 0.05));
    // deep ember in the shade, bright where the light falls; the fibres are fine dark lines that open as the muscle works
    vec3 em = mix(vec3(0.085, 0.0080, 0.0030), vec3(0.78, 0.150, 0.018), kd * kd * (0.35 + 0.65 * lv)) * (0.50 + 0.50 * mfib);
    float px = fwidth(vMu.y) * 7.5; em = mix(em, em / (0.50 + 0.50 * mfib) * 0.75, smoothstep(1.2, 2.8, px));
    c = mix(c, em * (0.55 + 0.45 * nv) + dot(c, vec3(0.2, 0.5, 0.3)) * vec3(0.75, 0.34, 0.16) * 0.5, gm * (0.62 + 0.36 * lv));
    c += vec3(0.75, 0.16, 0.04) * edge * 0.05 * lv * step(0.01, g);
    g = 0.0;
  } else if (uAnat == 1) {
    // the whole working muscle is filled""")
# --- данные
rep("""    return { P, N, BI, BW, CL, LM, RL, IDX, UV, tex: src.tex || null, parts, nv, nt: IDX.length / 3, glb: src.feat };
  }""","""    softWeights(P, BI, BW, IDX, nv);
    const m = denser({ P, N, BI, BW, CL, LM, RL, IDX, UV, nv });
    return Object.assign(m, { tex: src.tex || null, parts, nv0: nv, nt: m.IDX.length / 3, glb: src.feat });
  }
  // Joints bend over a wider stretch of skin: the influence of every bone spreads a little over the surface, more along
  // the trunk (the back bends as one curve), not at all on the head, the hands and the feet.
  function softWeights(P, BI, BW, IDX, nv) {
    const id = new Int32Array(nv), map = new Map(); let n = 0;
    for (let v = 0; v < nv; v++) { const k = P[v * 3].toFixed(2) + ',' + P[v * 3 + 1].toFixed(2) + ',' + P[v * 3 + 2].toFixed(2); let i = map.get(k); if (i === undefined) { i = n++; map.set(k, i); } id[v] = i; }
    const nb = Array.from({ length: n }, () => []), NB = 17, W = new Float32Array(n * NB), Q = new Float32Array(n * NB), stiff = new Float32Array(n), trunk = new Float32Array(n);
    const link = (a, b) => { if (a !== b && nb[a].indexOf(b) < 0) { nb[a].push(b); nb[b].push(a); } };
    for (let i = 0; i < IDX.length; i += 3) { const a = id[IDX[i]], b = id[IDX[i + 1]], c = id[IDX[i + 2]]; link(a, b); link(b, c); link(c, a); }
    for (let v = 0; v < nv; v++) { const o = id[v] * NB; for (let k = 0; k < NB; k++) W[o + k] = 0; for (let k = 0; k < 4; k++) W[o + BI[v * 4 + k]] += BW[v * 4 + k]; }
    for (let i = 0; i < n; i++) { const o = i * NB; stiff[i] = clamp(W[o + 4] + W[o + 7] + W[o + 13] + W[o + 10] + W[o + 16], 0, 1); trunk[i] = W[o] + W[o + 1] + W[o + 2]; }
    for (let it = 0; it < 14; it++) {
      for (let i = 0; i < n; i++) {
        const L = nb[i], o = i * NB, a = L.length ? 0.5 * (1 - stiff[i]) * (it < 4 ? 1 : trunk[i] > 0.9 ? 1 : 0) : 0;
        if (!a) { for (let k = 0; k < NB; k++) Q[o + k] = W[o + k]; continue; }
        for (let k = 0; k < NB; k++) { let q = 0; for (let j = 0; j < L.length; j++) q += W[L[j] * NB + k]; Q[o + k] = W[o + k] * (1 - a) + q / L.length * a; }
      }
      W.set(Q);
    }
    for (let v = 0; v < nv; v++) {
      const o = id[v] * NB, r = []; for (let k = 0; k < NB; k++) if (W[o + k] > 0.004) r.push([W[o + k], k]);
      r.sort((a, b) => b[0] - a[0]); let t = 0; for (let k = 0; k < 4 && k < r.length; k++) t += r[k][0];
      for (let k = 0; k < 4; k++) { BI[v * 4 + k] = k < r.length ? r[k][1] : 0; BW[v * 4 + k] = k < r.length ? r[k][0] / t : 0; }
    }
  }
  // Four triangles from each one. The new points are lifted onto the curved surface that the normals describe, so the
  // outline of the body is round, not cut from planes; the old points stay where they are.
  function denser(d) {
    const nv = d.nv, I = d.IDX, nt = I.length / 3, key = new Map(), A = []; const mid = (a, b) => { const k = a < b ? a * 65536 + b : b * 65536 + a; let m = key.get(k); if (m === undefined) { m = nv + A.length / 2; A.push(a, b); key.set(k, m); } return m; };
    const X = new Uint32Array(nt * 12);
    for (let t = 0, o = 0; t < nt; t++) { const a = I[t * 3], b = I[t * 3 + 1], c = I[t * 3 + 2], p = mid(a, b), q = mid(b, c), r = mid(c, a); X.set([a, p, r, p, b, q, r, q, c, p, q, r], o); o += 12; }
    const n = nv + A.length / 2, out = { nv: n, IDX: X };
    const grow = (S, w) => { const o = new Float32Array(n * w); o.set(S); for (let e = 0; e < A.length; e += 2) for (let k = 0; k < w; k++) o[(nv + e / 2) * w + k] = (S[A[e] * w + k] + S[A[e + 1] * w + k]) / 2; return o; };
    ['P', 'N'].forEach(k => { out[k] = grow(d[k], 3); }); ['CL', 'LM'].forEach(k => { out[k] = grow(d[k], 4); }); out.RL = grow(d.RL, 1); out.UV = grow(d.UV, 2);
    out.BI = new Float32Array(n * 4); out.BW = new Float32Array(n * 4); out.BI.set(d.BI); out.BW.set(d.BW);
    const N = d.N, V = d.P;
    for (let e = 0; e < A.length; e += 2) {
      const a = A[e], b = A[e + 1], v = nv + e / 2, o = v * 3;
      const dx = V[b * 3] - V[a * 3], dy = V[b * 3 + 1] - V[a * 3 + 1], dz = V[b * 3 + 2] - V[a * 3 + 2];
      const ha = (dx * N[a * 3] + dy * N[a * 3 + 1] + dz * N[a * 3 + 2]) * 0.25, hb = -(dx * N[b * 3] + dy * N[b * 3 + 1] + dz * N[b * 3 + 2]) * 0.25;
      for (let k = 0; k < 3; k++) out.P[o + k] -= 0.72 * (ha * N[a * 3 + k] + hb * N[b * 3 + k]) * 1.0;
      const l = Math.hypot(out.N[o], out.N[o + 1], out.N[o + 2]) || 1; for (let k = 0; k < 3; k++) out.N[o + k] /= l;
      const w = {}; for (let k = 0; k < 4; k++) { const x = d.BW[a * 4 + k], y = d.BW[b * 4 + k]; if (x) w[d.BI[a * 4 + k]] = (w[d.BI[a * 4 + k]] || 0) + x; if (y) w[d.BI[b * 4 + k]] = (w[d.BI[b * 4 + k]] || 0) + y; }
      const r = Object.keys(w).map(k => [w[k], +k]).sort((x, y) => y[0] - x[0]).slice(0, 4), t = r.reduce((x, y) => x + y[0], 0);
      r.forEach(([x, k], i) => { out.BI[v * 4 + i] = k; out.BW[v * 4 + i] = x / t; });
    }
    return out;
  }
  // ---------- the shape of every muscle on the body at rest ----------
  // Left half; the right one mirrors it. Views of the trunk: f front and b back [distance from the middle, height],
  // s side [depth, height], all in cm. Limbs: [angle round the bone (0 front, 90 outer, 180 back, -90 inner), share of its
  // length]. to: the point the fibres run to; dir: parallel fibres.
  const SHAPES = {
    abs: [{ v: 'f', p: [[0.5, 92], [2.6, 92], [5.2, 103], [6.4, 112], [7.4, 122], [6.2, 126], [0.5, 125]], dir: [0, 1], cut: [121.4, 115.4, 109.2] }],
    chest: [{ v: 'f', p: [[0.8, 144], [0.8, 130], [2.5, 126.5], [7, 125.2], [12.5, 127.5], [16.8, 133.5], [19.5, 138], [18.5, 142], [13.5, 145.2], [6, 147.2]], to: [23, 138] }],
    serratus: [{ v: 's', p: [[-3, 134], [3, 134.5], [7.5, 129], [8.5, 122], [5, 117], [0, 119], [-4, 126]], to: [-9, 138] }],
    obliques: [{ v: 's', p: [[-7, 118], [0, 123], [8, 121], [11, 112], [11, 101], [4, 97.5], [-6, 100]], dir: [0.8, 1] }, { v: 'f', p: [[7.6, 121], [12, 123], [14.5, 112], [14, 100], [9, 95.5], [6.6, 101], [7.2, 112]], dir: [-0.8, 1] }],
    hipflex: [{ v: 'f', p: [[4.5, 90], [4.8, 97], [9, 103], [13, 101], [13, 93], [10, 84], [6, 82]], dir: [0.4, 1], leg: 1 }],
    traps: [{ v: 'b', p: [[0, 164], [2.4, 163], [3.2, 156], [6, 151.5], [12, 149.5], [18.5, 147], [17.5, 143], [10, 141], [5.5, 133], [2, 122], [0, 118]], to: [19, 145.5] }, { v: 'f', p: [[4.6, 156], [6.4, 152], [13, 149.8], [14, 148.4], [7.5, 148.4], [4.4, 151]], to: [18, 147] }],
    rhomboids: [{ v: 'b', p: [[0.7, 147.5], [0.7, 135.5], [6.5, 129.5], [7.8, 134], [7.2, 143]], dir: [1, -0.65] }],
    lats: [{ v: 'b', p: [[0.7, 127], [5, 128.5], [10, 131], [15.5, 138], [19, 140], [18, 131], [14.5, 119], [10.5, 109], [5, 103], [0.7, 101]], to: [22, 140] }, { v: 's', p: [[-9, 137], [-3.5, 135], [-3.8, 124], [-6, 112], [-10, 110]], dir: [0.25, 1] }],
    erectors: [{ v: 'b', p: [[0.7, 97], [0.7, 146], [2.8, 146], [4.4, 128], [5.2, 112], [3.6, 97]], dir: [0, 1] }],
    glutes: [{ v: 'b', p: [[0.8, 99], [4, 104.5], [10, 104.5], [15.5, 98], [16.5, 89], [12.5, 81.5], [5, 79.5], [1, 84]], to: [21, 82], leg: 1 }, { v: 's', p: [[-12, 101], [-4, 100], [-4.5, 88], [-12, 83]], dir: [0.7, -1], leg: 1 }],
    rotator: [{ v: 'b', p: [[5.2, 141.5], [12, 141.8], [18, 140], [14, 135.5], [8.6, 128.6], [6.2, 131]], to: [20, 141] }],
    neckExt: [{ v: 'b', p: [[0, 165.5], [4.2, 164], [4.8, 156], [5.4, 151], [0, 148]], dir: [0.15, 1] }],
    neckFlex: [{ v: 'f', p: [[6.8, 163.5], [4.6, 162], [2.6, 154.5], [0.6, 148.6], [3.6, 148.4], [5.6, 155]], dir: [0.45, 1], w: 1 }],
    neckSide: [{ v: 's', p: [[-5.5, 163], [-0.5, 163], [2.8, 156], [4.5, 149.5], [-3, 150.5], [-6.5, 153]], dir: [0.35, -1] }],
    pelvicFloor: [{ v: 'f', p: [[0, 90], [3.6, 91], [5.6, 86], [3, 81.5], [0, 81]], dir: [1, 0.3], leg: 1 }, { v: 'b', p: [[0, 90], [3, 89], [4.6, 84], [3, 80.5], [0, 80]], dir: [1, 0.3], leg: 1 }],
    abductors: [{ v: 's', p: [[-8, 104], [3, 104.5], [5.5, 97], [2, 88], [-4, 86], [-8, 94]], to: [-1, 84], leg: 1 }],
    delts: [{ b: 'ua', p: [[-42, 0.02], [0, -0.14], [80, -0.2], [160, -0.12], [198, 0.04], [150, 0.34], [96, 0.54], [66, 0.54], [6, 0.34]], to: [82, 0.62] }],
    rearDelts: [{ b: 'ua', p: [[118, -0.17], [165, -0.12], [205, 0.04], [160, 0.34], [106, 0.5], [104, 0.15]], to: [90, 0.6] }],
    biceps: [{ b: 'ua', p: [[-12, 0.16], [-46, 0.42], [-46, 0.68], [-18, 0.97], [18, 0.97], [46, 0.7], [46, 0.45], [22, 0.18]], dir: [0, 1] }],
    triceps: [{ b: 'ua', p: [[160, 0.1], [124, 0.36], [128, 0.62], [168, 0.92], [192, 0.92], [234, 0.62], [236, 0.34], [204, 0.1]], dir: [0, 1] }],
    forearms: [{ b: 'fa', p: [[-150, 0.02], [-150, 0.34], [-100, 0.62], [-20, 0.8], [60, 0.78], [130, 0.5], [130, 0.04], [0, 0.06]], dir: [0, 1] }],
    quads: [{ b: 'th', p: [[-14, 0.1], [-52, 0.42], [-62, 0.74], [-44, 0.92], [-12, 0.95], [12, 0.95], [44, 0.9], [84, 0.68], [94, 0.36], [62, 0.1], [20, 0.04]], dir: [0, 1] }],
    hams: [{ b: 'th', p: [[150, 0.17], [126, 0.42], [122, 0.74], [138, 0.99], [156, 0.99], [180, 0.82], [204, 0.99], [224, 0.99], [238, 0.7], [226, 0.36], [205, 0.17]], dir: [0, 1] }],
    adductors: [{ b: 'th', p: [[-46, -0.02], [-60, 0.3], [-80, 0.66], [-104, 0.7], [-136, 0.4], [-138, 0.04]], dir: [0.2, 1] }],
    calves: [{ b: 'sh', p: [[196, 0.02], [236, 0.12], [252, 0.32], [232, 0.52], [204, 0.6], [182, 0.72], [162, 0.56], [124, 0.46], [108, 0.26], [126, 0.08], [164, 0.02], [180, 0.1]], dir: [0, 1] }],
    tibialis: [{ b: 'sh', p: [[10, 0.06], [48, 0.1], [62, 0.34], [38, 0.66], [12, 0.82], [2, 0.6], [4, 0.24]], dir: [0, 1] }],
    feet: [{ sole: 1 }]
  };
  const MMAP = {};
  function muscleMap(d, names) {
    const key = names.join('|'); if (MMAP[key]) return MMAP[key];
    const nv = d.nv, out = new Float32Array(nv * 2); if (!names.length) return (MMAP[key] = out);
    const sk = OS3R.restModel().sk, BO = { ua: ['SL', 'EL', 'FuL', 5, 5.0], fa: ['EL', 'WL', 'FfL', 6, 4.2], th: ['HL', 'KL', 'FthL', 8, 8.0], sh: ['KL', 'AL', 'FshL', 9, 5.6] };
    const smooth = q => { let p = q; for (let it = 0; it < 2; it++) { const r = []; p.forEach((a, i) => { const b = p[(i + 1) % p.length]; r.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]); }); p = r; } return p; };
    // signed distance to a closed outline, positive inside
    const sd = (p, x, y) => { let m = 1e9, c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[j], b = p[i], ex = b[0] - a[0], ey = b[1] - a[1], wx = x - a[0], wy = y - a[1], h = clamp((wx * ex + wy * ey) / (ex * ex + ey * ey || 1), 0, 1), qx = wx - ex * h, qy = wy - ey * h; m = Math.min(m, qx * qx + qy * qy); if ((a[1] > y) !== (b[1] > y) && x < ex * (y - a[1]) / ey + a[0]) c = !c; } return Math.sqrt(m) * (c ? 1 : -1); };
    const st = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
    names.forEach(nm => (SHAPES[nm] || []).forEach(S => {
      let Lb = null, F, O, L, r, poly = null, to = S.to;
      if (S.b) { const q = BO[S.b]; O = sk[q[0]]; F = sk[q[2]]; L = len(sub(sk[q[1]], O)); r = q[4]; Lb = q; const k = r * D2R; poly = smooth(S.p.map(a => [a[0] * k, a[1] * L])); if (to) to = [to[0] * k, to[1] * L]; }
      else if (S.p) poly = smooth(S.p);
      for (let v = 0; v < nv; v++) {
        const sg = d.P[v * 3] < 0 ? -1 : 1, x = Math.abs(d.P[v * 3]), y = d.P[v * 3 + 1], z = d.P[v * 3 + 2], nx = d.N[v * 3] * sg, ny = d.N[v * 3 + 1], nz = d.N[v * 3 + 2];
        let g = 0, f = 0;
        if (S.sole) { if (y > 5) continue; g = st(0.15, 0.6, -ny); f = x * 1.0; }
        else if (S.b) {
          const q = [x - O[0], y - O[1], z - O[2]], lx = F[0] * q[0] + F[3] * q[1] + F[6] * q[2], ly = F[1] * q[0] + F[4] * q[1] + F[7] * q[2], lz = F[2] * q[0] + F[5] * q[1] + F[8] * q[2];
          const t = -ly; if (t < -0.25 * L || t > 1.12 * L || lx * lx + lz * lz > (S.b === 'th' ? 300 : 120)) continue;
          let wb = 0; for (let k = 0; k < 4; k++) { const b = d.BI[v * 4 + k], bb = b > 10 ? b - 6 : b; if (bb === Lb[3] || (S.b === 'ua' && (bb === 2 || bb === 6)) || (S.b === 'th' && (bb === 0 || bb === 9)) || (S.b === 'sh' && bb === 8) || (S.b === 'fa' && bb === 5)) wb += d.BW[v * 4 + k]; }
          if (wb < 0.5) continue;
          let a = Math.atan2(lx, lz), best = -1e9; const k = r;
          for (const w of [0, 2 * Math.PI, -2 * Math.PI]) { const e = sd(poly, (a + w) * k, t); if (e > best) { best = e; f = (a + w) * k; } }
          g = st(-0.9, 0.9, best);
          if (g > 0) f = to ? Math.atan2(f - to[0], t - to[1]) * 9 : f * (S.dir[1] || 1) - t * (S.dir[0] || 0);
        } else {
          let arm = 0, leg = 0, hd = 0; for (let k = 0; k < 4; k++) { const b = d.BI[v * 4 + k], bb = b > 10 ? b - 6 : b, w = d.BW[v * 4 + k]; if (bb >= 5 && bb <= 7) arm += w; if (bb >= 8) leg += w; if (bb === 4) hd += w; }
          if (y < 76 || (x > 24) || (y > 170)) continue;
          const u = S.v === 's' ? z : x, side = S.v === 'f' ? st(S.w ? -0.75 : -0.15, 0.4, nz) : S.v === 'b' ? st(-0.15, 0.4, -nz) : st(0.05, 0.55, nx);
          if (side <= 0) continue;
          g = st(-0.9, 0.9, sd(poly, u, y)) * side * (1 - st(0.55, 0.95, arm)) * (S.leg ? 1 : 1 - st(0.7, 1, leg)) * (1 - st(0.75, 1, hd) * 0.8);
          if (g > 0) { if (S.cut) S.cut.forEach(c => { g *= 1 - 0.62 * Math.exp(-(y - c) * (y - c) / 0.5); }); f = to ? Math.atan2(y - to[1], u - to[0]) * 12 : (u * S.dir[1] - y * S.dir[0]) / Math.hypot(S.dir[0], S.dir[1]); }
        }
        if (g > out[v * 2]) { out[v * 2] = g; out[v * 2 + 1] = f; }
      }
    }));
    return (MMAP[key] = out);
  }""")
rep("const d = e.data, n = d.nv, P = d.P, BI = d.BI, BW = d.BW, rest = e.rest;","const d = e.data, n = d.nv0 || d.nv, P = d.P, BI = d.BI, BW = d.BW, rest = e.rest;")
rep("      const sk = SK;\n      if (d.tex)","""      const sk = SK;
      if (e.glb && d.nv0) { gl.bindVertexArray(v.o); sk.mu = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, sk.mu); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d.nv * 2), gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(9); gl.vertexAttribPointer(9, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null); sk.data = d; sk.muKey = null; }
      if (d.tex)""")
rep("          gl.bindVertexArray(skin.vao.o); gl.drawElements(gl.TRIANGLES, skin.n, skin.type, 0);\n","""          if (skin.mu) { const nm = st.glow || st.anat ? (def.m || []) : [], k = nm.join('|'); if (skin.muKey !== k) { gl.bindBuffer(gl.ARRAY_BUFFER, skin.mu); gl.bufferSubData(gl.ARRAY_BUFFER, 0, muscleMap(skin.data, nm)); skin.muKey = k; } }
          gl.uniform1i(gsk.u.uMuOn, skin.mu ? 1 : 0);
          gl.bindVertexArray(skin.vao.o); gl.drawElements(gl.TRIANGLES, skin.n, skin.type, 0);
""")
rep("            if (!pt.tex) return;\n","            if (!pt.tex) return; gl.uniform1i(gsk.u.uMuOn, 0);\n")
open(P,'w',encoding='utf8').write(s); print('ok8e',len(s))
