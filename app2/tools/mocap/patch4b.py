s=open('/home/claude/app/index6.html',encoding='utf8').read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a); assert n==cnt,(n,a[:120]); s=s.replace(a,b)
# ---------- свет и материал «живой проекции»
rep("uniform vec4 uDay; uniform float uDayT;","uniform vec4 uDay; uniform float uDayT; uniform int uCine; uniform float uT;")
rep("    if (uMode >= 4 && uDayT >= 0.0) {","""    if (uCine == 1) {
      // a body made of light and glass: a dark blue volume modelled by one large soft light, a wet highlight,
      // an icy rim on one side and a faint warm one on the other; the real skin shows through as fine detail
      float kd = clamp(dot(N, uL1) * 0.80 + 0.20, 0.0, 1.0); kd = kd * kd * (3.0 - 2.0 * kd);
      float bk = clamp(dot(N, uRim) * 0.6 + 0.4, 0.0, 1.0);
      float tex = (uTexOn == 1 && uMode == 4) ? clamp(dot(skinC, vec3(0.3, 0.55, 0.15)) * 2.2, 0.0, 1.0) : 0.75;
      float skinD = mix(0.72, 1.12, tex);
      float r1 = 0.34, a2 = r1 * r1 * r1 * r1, nh = max(dot(N, H), 0.0), dn = nh * nh * (a2 - 1.0) + 1.0, ggx = a2 / (3.1416 * dn * dn);
      float fz = 0.04 + 0.96 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
      float rimS = pow(fr, 2.6), side = dot(Ng, uRim);
      vec3 ink = vec3(0.0015, 0.005, 0.022), body = vec3(0.005, 0.040, 0.205), ice = vec3(0.50, 0.80, 1.0), warm = vec3(1.0, 0.56, 0.26);
      c = ink + body * kd * skinD * mix(0.45, 1.0, ao) * 1.05 + body * bk * 0.15 * ao;
      c += ice * kd * kd * kd * 0.045 * skinD * ao;
      c += ice * min(ggx, 5.0) * (0.035 + 0.5 * fz) * kd * ao * 0.42;
      c += ice * rimS * (0.10 + 0.46 * smoothstep(-0.15, 0.7, side)) * mix(0.5, 1.0, ao);
      c += warm * pow(fr, 3.4) * smoothstep(0.0, 0.8, -side) * 0.16 * ao;
      c += ice * mline * 0.02 * ao;
      c *= clamp(1.0 + 1.35 * dot(N - Ng, normalize(vec3(0.2, 1.0, 0.1) + V * 0.45)), 0.55, 1.6);
      // light passes slowly over the body, and it is built of very fine layers, like a real projection
      float sweep = exp(-pow(vW.y - mix(-30.0, 260.0, fract(uT * 0.11)), 2.0) / 130.0);
      c += ice * sweep * (0.05 + 0.35 * fr) * ao;
      c *= 1.0 + 0.035 * sin(vW.y * 9.0);
      if (uMode == 5) c *= 0.55;
    }
    if (uMode >= 4 && uDayT >= 0.0) {""")
# золотую линию теперь рисует настоящий позвоночник
rep("float amt = (gb * on.x + gf * on.y + gm * on.z) * (0.45 + 0.55 * ndv) + all * lineY * (0.8 + 1.5 * run);","float amt = (gb * on.x + gf * on.y + gm * on.z) * (0.45 + 0.55 * ndv) * (uCine == 1 ? 0.30 - 0.12 * all : 1.0) + (uCine == 1 ? 0.0 : all * lineY * (0.8 + 1.5 * run));")
# cineGold: в «живой проекции» золото остаётся золотом, а не белым
rep("vec3(1.0, 0.8, 0.5) * amt * amt * 0.35;","(uCine == 1 ? vec3(0.0) : vec3(1.0, 0.8, 0.5) * amt * amt * 0.35);")
# ---------- позвоночник
rep("  const VS_FLOOR = `#version 300 es","""  // the spine inside the body: 24 vertebrae and the sacrum, drawn as light through the skin
  const VS_SPINE = `#version 300 es
precision highp float;
in vec3 aPos; in vec3 aNor;
uniform mat4 uVP; uniform mat3 uF; uniform vec3 uO; uniform vec3 uS;
out vec3 vW; out vec3 vN;
void main() { vec3 p = uO + uF * (aPos * uS); vW = p; vN = normalize(uF * (aNor / uS)); gl_Position = uVP * vec4(p, 1.0); }`;
  const FS_SPINE = `#version 300 es
precision highp float;
in vec3 vW; in vec3 vN;
uniform vec3 uEye; uniform vec3 uC; uniform float uK;
out vec4 frag;
void main() { vec3 V = normalize(uEye - vW); float f = 1.0 - abs(dot(normalize(vN), V)); float a = (0.16 + 0.95 * pow(f, 1.7)) * uK; frag = vec4(uC * a, 0.0); }`;
  function spineMesh(gl) {
    const v = [], n = [], idx = [];
    const ell = (c, r, NA, NB) => { const b = v.length / 3; for (let j = 0; j <= NB; j++) { const la = -Math.PI / 2 + Math.PI * j / NB; for (let i = 0; i <= NA; i++) { const lo = 2 * Math.PI * i / NA, q = 0.62, cs = (x, e) => Math.sign(x) * Math.pow(Math.abs(x), e), u = [Math.cos(la) * Math.sin(lo), cs(Math.sin(la), q), Math.cos(la) * Math.cos(lo)]; v.push(c[0] + u[0] * r[0], c[1] + u[1] * r[1], c[2] + u[2] * r[2]); const m = [u[0] / r[0], u[1] / r[1], u[2] / r[2]], l = Math.hypot(m[0], m[1], m[2]) || 1; n.push(m[0] / l, m[1] / l, m[2] / l); } } for (let j = 0; j < NB; j++) for (let i = 0; i < NA; i++) { const a = b + j * (NA + 1) + i, d = a + NA + 1; idx.push(a, a + 1, d, a + 1, d + 1, d); } };
    ell([0, 0, 0.1], [1, 0.44, 0.78], 18, 10); ell([1.2, 0, -0.72], [0.72, 0.17, 0.2], 10, 6); ell([-1.2, 0, -0.72], [0.72, 0.17, 0.2], 10, 6); ell([0, -0.32, -1.5], [0.17, 0.26, 0.82], 10, 6);
    return vao(gl, [[0, 3, new Float32Array(v)], [1, 3, new Float32Array(n)]], new Uint16Array(idx));
  }
  // where each vertebra sits for a given pose: a smooth curve through the back of the trunk with its natural bends
  function spineAt(sk) {
    const at = (o, F, v) => add(sk[o], mv(sk[F], v)), K = [at('SB', 'Fp', [0, -4, -3.4]), at('SB', 'Fl', [0, 6, 0.4]), at('L1', 'Ft', [0, 0, -1.4]), at('L1', 'Ft', [0, 13, -4.9]), at('C7', 'Ft', [0, -1, -3.0]), at('C7', 'Fn', [0, 5, -0.6]), at('HB', 'Fn', [0, 1, -0.8])];
    const Fz = ['Fp', 'Fl', 'Ft', 'Ft', 'Ft', 'Fn', 'Fh'].map(f => [sk[f][2], sk[f][5], sk[f][8]]);
    const cr = (A, i, f) => { const p = [Math.max(0, i - 1), i, i + 1, Math.min(A.length - 1, i + 2)].map(q => A[q]); return [0, 1, 2].map(k => 0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * f + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * f * f + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * f * f * f)); };
    const pts = [], N = 72; for (let i = 0; i <= N; i++) { const x = i / N * (K.length - 1), q = Math.min(K.length - 2, Math.floor(x)); pts.push([cr(K, q, x - q), cr(Fz, q, x - q)]); }
    const L = [0]; for (let i = 1; i <= N; i++) L.push(L[i - 1] + len(sub(pts[i][0], pts[i - 1][0])));
    const H = []; for (let i = 0; i < 24; i++) H.push(i < 5 ? 1.55 : i < 17 ? 1.15 : 0.78); const sum = H.reduce((a, b) => a + b, 0), out = []; let acc = 0, j = 0;
    H.forEach((h, i) => { const d = (acc + h / 2) / sum * L[N]; acc += h; while (j < N - 1 && L[j + 1] < d) j++; const f = (d - L[j]) / ((L[j + 1] - L[j]) || 1), a = pts[j], b = pts[j + 1], o = add(a[0], mul(sub(b[0], a[0]), f)), y = norm(sub(b[0], a[0])); let z = add(a[1], mul(sub(b[1], a[1]), f)); z = norm(sub(z, mul(y, dot(z, y)))); const x = cross(y, z), w = i < 5 ? 2.35 - i * 0.06 : i < 17 ? 1.95 - (i - 5) * 0.035 : 1.35; out.push({ o, F: [x[0], x[1], x[2], y[0], y[1], y[2], z[0], z[1], z[2]], s: [w, L[N] / sum * h * 0.98, w * 0.92] }); });
    return out;
  }
  // soft bloom
  const VS_Q = `#version 300 es
precision highp float; in vec2 aP; out vec2 vQ; void main() { vQ = aP * 0.5 + 0.5; gl_Position = vec4(aP, 0.0, 1.0); }`;
  const FS_Q = `#version 300 es
precision highp float; in vec2 vQ; uniform sampler2D uA; uniform sampler2D uB; uniform sampler2D uB2; uniform vec2 uD; uniform int uM; out vec4 frag;
void main() {
  if (uM == 0) { vec4 c = vec4(0.0); for (int i = 0; i < 4; i++) c += texture(uA, vQ + uD * (vec2(i & 1, i >> 1) - 0.5)); c *= 0.25; float l = max(c.r, max(c.g, c.b)); frag = vec4(c.rgb * smoothstep(0.38, 1.0, l), 1.0); return; }
  if (uM == 1) { vec3 c = texture(uA, vQ).rgb * 0.2270; c += (texture(uA, vQ + uD * 1.3846).rgb + texture(uA, vQ - uD * 1.3846).rgb) * 0.3162; c += (texture(uA, vQ + uD * 3.2308).rgb + texture(uA, vQ - uD * 3.2308).rgb) * 0.0703; frag = vec4(c, 1.0); return; }
  vec4 a = texture(uA, vQ); vec3 g = texture(uB, vQ).rgb * 0.30 + texture(uB2, vQ).rgb * 0.42; float e = smoothstep(0.0, 0.06, min(min(vQ.x, 1.0 - vQ.x), min(vQ.y, 1.0 - vQ.y)));
  frag = vec4(a.rgb + g * e * (1.0 - a.rgb * 0.5), a.a);
}`;
  const VS_FLOOR = `#version 300 es""")
rep("    const M = { cap: capMesh(gl), sph: sphMesh(gl), box: boxMesh(gl) };","""    const M = { cap: capMesh(gl), sph: sphMesh(gl), box: boxMesh(gl) };
    // the cinematic picture (live figures only): drawn into an antialiased buffer, bright parts bloom softly
    let CI = null;
    if (opts.cine) { try { CI = { sp: compile(gl, VS_SPINE, FS_SPINE), q: compile(gl, VS_Q, FS_Q), mesh: spineMesh(gl), W: 0, H: 0 }; } catch (e) { CI = null; } }
    function targets(W, H) {
      if (CI.W === W && CI.H === H) return true;
      const tex = (w, h) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(q => gl.texParameteri(gl.TEXTURE_2D, q[0], q[1])); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; };
      const drop = x => { if (x) { gl.deleteTexture(x.t); gl.deleteFramebuffer(x.f); } };
      if (CI.ms) { gl.deleteFramebuffer(CI.ms); CI.rb.forEach(r => gl.deleteRenderbuffer(r)); [CI.a, CI.b0, CI.b1, CI.c0, CI.c1].forEach(drop); }
      const smp = Math.min(4, gl.getParameter(gl.MAX_SAMPLES) || 0);
      CI.ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, CI.ms); CI.rb = [[gl.RGBA8, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]].map(([f, at]) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, smp, f, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); return r; });
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); CI = null; return false; }
      const d = (x, k) => Math.max(2, Math.round(x / k));
      CI.a = tex(W, H); CI.b0 = tex(d(W, 4), d(H, 4)); CI.b1 = tex(d(W, 4), d(H, 4)); CI.c0 = tex(d(W, 12), d(H, 12)); CI.c1 = tex(d(W, 12), d(H, 12)); CI.W = W; CI.H = H; return true;
    }
    function post(W, H) {
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, CI.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, CI.a.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST);
      gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); const q = CI.q; gl.useProgram(q.p); gl.uniform1i(q.u.uA, 0); gl.uniform1i(q.u.uB, 1); gl.uniform1i(q.u.uB2, 2); gl.bindVertexArray(fq.o);
      const go = (src, dst, m, dx, dy) => { gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.viewport(0, 0, dst ? dst.w : W, dst ? dst.h : H); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, src.t); gl.uniform1i(q.u.uM, m); gl.uniform2f(q.u.uD, dx, dy); gl.drawElements(gl.TRIANGLES, fq.n, gl.UNSIGNED_SHORT, 0); };
      go(CI.a, CI.b0, 0, 2 / W, 2 / H); go(CI.b0, CI.b1, 1, 1 / CI.b0.w, 0); go(CI.b1, CI.b0, 1, 0, 1 / CI.b0.h);
      go(CI.b0, CI.c0, 1, 0, 0); for (let i = 0; i < 2; i++) { go(CI.c0, CI.c1, 1, (1 + i * 0.6) / CI.c0.w, 0); go(CI.c1, CI.c0, 1, 0, (1 + i * 0.6) / CI.c0.h); }
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, CI.b0.t); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, CI.c0.t); go(CI.a, null, 2, 0, 0);
      gl.bindVertexArray(null); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0);
    }
    function drawSpine(sk, cam, X, mir) {
      const g = CI.sp; gl.useProgram(g.p); gl.uniformMatrix4fv(g.u.uVP, false, cam.VP); gl.uniform3fv(g.u.uEye, cam.eye);
      gl.disable(gl.DEPTH_TEST); gl.blendFunc(gl.ONE, gl.ONE); gl.bindVertexArray(CI.mesh.o);
      const D = dayNow(), T = performance.now() / 1000, all = D[0] * D[1] * D[2], lit = opts.lit ? opts.lit() : 0, base = opts.day ? 1 : 0.55;
      const one = (o, F, S, i) => { const on = i < lit, run = Math.exp(-Math.pow(i / 24 - ((T * 0.3) % 1.5 - 0.2), 2) / 0.008), k = base * (i > 21 ? 0.35 : 1) * (0.2 + (on ? 0.42 : 0) + 0.38 * all + run * (0.12 + 0.5 * all)), gold = Math.max(on ? 1 : 0, all), c = [0.45 + 0.55 * gold, 0.78 - 0.30 * gold, 1.0 - 0.92 * gold]; const q = X(o); gl.uniform3fv(g.u.uO, q); gl.uniformMatrix3fv(g.u.uF, false, mir ? F.map((v, j) => j % 3 === 0 ? -v : v) : F); gl.uniform3fv(g.u.uS, S); gl.uniform3fv(g.u.uC, c); gl.uniform1f(g.u.uK, k); gl.drawElements(gl.TRIANGLES, CI.mesh.n, gl.UNSIGNED_SHORT, 0); };
      const P0 = sk.Fp; one(add(sk.SB, mv(P0, [0, -8, -4.4])), [P0[0], P0[3], P0[6], P0[1], P0[4], P0[7], P0[2], P0[5], P0[8]], [2.7, 6.5, 1.7], 0);
      spineAt(sk).forEach((q, i) => one(q.o, q.F, q.s, i + 1));
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.DEPTH_TEST);
    }""")
rep("      gl.viewport(0, 0, W, H);\n      gl.clearColor(0, 0, 0, 0);","      const cine = !!CI && LOOK() === 3 && !st.anat && !opts.icon && targets(W, H) && !!CI;\n      gl.bindFramebuffer(gl.FRAMEBUFFER, cine ? CI.ms : null);\n      gl.viewport(0, 0, W, H);\n      gl.clearColor(0, 0, 0, 0);")
rep("        gl.uniform1i(g.u.uLook, look); gl.uniform3fv(g.u.uRim, Lr);","        gl.uniform1i(g.u.uCine, cine ? 1 : 0); gl.uniform1f(g.u.uT, performance.now() / 1000);\n        gl.uniform1i(g.u.uLook, look); gl.uniform3fv(g.u.uRim, Lr);")
rep("      if (holo && skin) {\n        // halo: the far side","      if (cine && skin) drawSpine(sk, cam, X, mir);\n      if (holo && skin && !cine) {\n        // halo: the far side")
rep("      gl.bindVertexArray(null);\n      return s;","      gl.bindVertexArray(null);\n      if (cine) post(W, H);\n      return s;")
# микродвижения живого человека поверх всех упражнений
rep("gl.uniform1f(g.u.uMbAmt, holo ? 2.3 : 0.7)","gl.uniform1f(g.u.uMbAmt, cine ? 0.7 : holo ? 2.3 : 0.7)")
rep("      const w1 = Math.sin(tt * 0.61)","""      const L = lifeAt(ms);
      if (L) {
        if (s.p.ch) s.p.ch = [s.p.ch[0] - br * 1.15 + L[0], s.p.ch[1] + L[1], s.p.ch[2] + L[2]];
        if (s.p.nk) s.p.nk = [s.p.nk[0] + br * 0.7 + L[3], s.p.nk[1] + L[4], s.p.nk[2] + L[5]];
        if (s.p.hd) s.p.hd = [s.p.hd[0] + L[6], s.p.hd[1] + L[7], s.p.hd[2] + L[8]];
        if (s.p.sL) s.p.sL = [s.p.sL[0] + br * 0.5, s.p.sL[1]]; if (s.p.sR) s.p.sR = [s.p.sR[0] + br * 0.5, s.p.sR[1]];
        return;
      }
      const w1 = Math.sin(tt * 0.61)""")
rep("  function softMod(pr) {","""  // the small, never repeating movements of a real person standing still (recorded): how the chest, the neck and the
  // head wander about their average. They are laid over every exercise, so no pose ever looks frozen.
  let LIFE;
  function lifeAt(ms) {
    if (LIFE === undefined) {
      LIFE = null; const c = OS3D.mcClip && OS3D.mcClip('idle');
      if (c) {
        const rel = (o, a, b) => { const q = [-o[a], -o[a + 1], -o[a + 2], o[a + 3]], p = [o[b], o[b + 1], o[b + 2], o[b + 3]]; const w = q[3] * p[3] - q[0] * p[0] - q[1] * p[1] - q[2] * p[2], x = q[3] * p[0] + q[0] * p[3] + q[1] * p[2] - q[2] * p[1], y = q[3] * p[1] - q[0] * p[2] + q[1] * p[3] + q[2] * p[0], z = q[3] * p[2] + q[0] * p[1] - q[1] * p[0] + q[2] * p[3], g = (w < 0 ? -1 : 1) * 114.6; return [x * g, z * g, y * g]; };
        const N = 64, A = []; for (let i = 0; i < N; i++) { const o = OS3D.mcAt(c, c.ms * i / N); A.push([].concat(rel(o, 0, 8), rel(o, 8, 12), rel(o, 12, 16))); }
        const m = A[0].map((_, k) => A.reduce((q, r) => q + r[k], 0) / N), lim = [2, 1.2, 2.5, 2, 1.5, 3, 2.5, 2, 4];
        LIFE = { ms: c.ms, A: A.map(r => r.map((v, k) => clamp(v - m[k], -lim[k], lim[k]) * 0.8)) };
      }
    }
    if (!LIFE) return null;
    const x = ((ms / LIFE.ms) % 1 + 1) % 1 * 64, i = Math.floor(x), f = x - i, g = f * f * (3 - 2 * f), a = LIFE.A[i % 64], b = LIFE.A[(i + 1) % 64];
    return a.map((v, k) => v + (b[k] - v) * g);
  }
  function softMod(pr) {""")
import re
i=s.index("setSurface, surfPts"); s=s[:i]+"mcClip, mcAt, "+s[i:]
rep("OS3G.mount(fresh, def, Object.assign({ anatomy: !!S.set.anat }, opts))","OS3G.mount(fresh, def, Object.assign({ anatomy: !!S.set.anat, cine: true, lit: () => stats().lvl }, opts))")
# живые движения в упражнениях
k=s.index("    live('me_stand', 'idle'"); 
s=s[:k]+s[k:]
i=s.index("<script>/* src/engine/body-builder.js") if "<script>/* src/engine/body-builder.js" in s else None
assert i
s=s[:i]+"""<script>/* упражнения с записью живого движения */
[['walking', 'walk', 1, 0.42], ['barefoot', 'walk', 0.86, 0.4], ['rucking', 'walk', 0.94, 0.55], ['japan_walk', 'brisk', 1, 0.62], ['sun_salutation', 'sun', 1, 0.1], ['squat', 'squat', 1], ['hinge', 'rdl', 1], ['deadlift', 'dead', 1], ['kb_swing', 'swing', 1], ['bss', 'bss', 1], ['lunge', 'lunge', 1], ['trunk_swings', 'twist', 1], ['zone2', 'run', 0.86, 0.6], ['intervals_4x4', 'run', 1.05, 0.65]].forEach(([id, mc, sp, grip]) => {
  const d = MOVES[id]; if (!d || !(window.OS3_CLIPS || {})[mc]) return;
  MOVES[id] = { cam: d.cam, side: d.side, focus: d.focus, m: d.m, props: id === 'bss' ? d.props.map(q => Object.assign({}, q, { z0: -104, z1: -64 })) : d.props, mat: d.mat, kf: [{ p: PZ.STAND, d: 1000, a: 0.75 }], floor: false, footlock: false, soles: d.soles, mc, mcs: sp, grip };
});
</script>
"""+s[i:]
open('/home/claude/app/index7.html','w',encoding='utf8').write(s); print('ok',len(s))
