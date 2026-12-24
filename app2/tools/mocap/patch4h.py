"""Настоящая анатомия: форма, границы мышц, сухожилия и волокна взяты с модели BodyParts3D (CC BY 4.0), материал — освещённая скульптура."""
import json,re
P='/home/claude/app/index8.html'; s=open(P,encoding='utf8').read(); M=json.load(open('/home/claude/anat/meta.json')); G=M['G']; EX=M['EX']; id=lambda n:G.index(n)+1 if n in G else EX[n]
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
V='4'
s=re.sub(r"body\.png\?v=\d+","body.png?v="+V,s); rep("const LEN = 759064","const LEN = %d"%M['len'])
# какие участки зажигает каждая группа приложения
AC={n:[[id(n),1]] for n in ('chest','delts','rearDelts','triceps','forearms','lats','rotator','erectors','abs','obliques','serratus','glutes','abductors','quads','hams','adductors','calves','tibialis','neckFlex','neckSide','feet')}
AC.update(biceps=[[id('biceps'),1],[id('brachialis'),.8]],traps=[[id('traps'),1],[id('trapMid'),1],[id('trapLow'),1]],rhomboids=[[id('trapMid'),1],[id('rhomboids'),1]],hipflex=[[id('hipflex'),1],[id('sartorius'),.75]],pelvicFloor=[[id('pelvic'),1]],neckExt=[[id('neckExt'),1],[id('traps'),.7]])
AC['neckSide'].append([id('neckFlex'),.85]); AC['neckFlex'].append([33,1]); 
rep("  function muscleMap(d, names, T, sink) {","""  // ---------- real anatomy ----------
  // Shape, muscle borders, tendons and fibres come from the open anatomical model BodyParts3D (CC BY 4.0), fitted to our
  // skeleton (tools/anatomy). body.png carries for every point of the dense mesh: the shift (3 x int8), the muscle number, the belly.
  const ACT = """+json.dumps(AC,separators=(',',':'))+""";
  function anatomize(d) {
    const B = bodyBin(), n = d.nv, o = 759064; if (!B || B.length < o + n * 5 || n !== """+str(M['n'])+""") return false;
    const D = new Int8Array(B.buffer, B.byteOffset + o, n * 3), q = 3.8 / 127, P = d.P, I = d.IDX;
    for (let i = 0; i < n * 3; i++) P[i] += D[i] * q;
    d.ID = B.subarray(o + n * 3, o + n * 4); d.BL = B.subarray(o + n * 4, o + n * 5);
    const id = new Int32Array(n), map = new Map(); let m = 0;
    for (let v = 0; v < n; v++) { const k = Math.round((P[v * 3] + 100) * 50) * 4e8 + Math.round((P[v * 3 + 1] + 20) * 50) * 2e4 + Math.round((P[v * 3 + 2] + 60) * 50); let i = map.get(k); if (i === undefined) { i = m++; map.set(k, i); } id[v] = i; }
    const A = new Float32Array(m * 3);
    for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], wx = P[c] - P[a], wy = P[c + 1] - P[a + 1], wz = P[c + 2] - P[a + 2], x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx; for (let k = 0; k < 3; k++) { const e = id[I[t + k]] * 3; A[e] += x; A[e + 1] += y; A[e + 2] += z; } }
    for (let v = 0; v < n; v++) { const e = id[v] * 3, l = Math.hypot(A[e], A[e + 1], A[e + 2]) || 1; for (let k = 0; k < 3; k++) d.N[v * 3 + k] = A[e + k] / l; }
    d.real = true; return true;
  }
  const actTable = names => { const T = new Float32Array(256); names.forEach(n => (ACT[n] || []).forEach(q => { T[q[0]] = Math.max(T[q[0]], q[1]); })); return T; };
  // the muscle numbers of the skin map, one byte for each point, shared by all figures on the page
  let IDS = null; const IDW = 1024, IDQ = [];
  function muscleIds(done) {
    if (IDS && IDS.length) return done(IDS); IDQ.push(done); if (IDS) return; IDS = [];
    const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = IDW; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = false; x.drawImage(im, 0, 0, IDW, IDW); const p = x.getImageData(0, 0, IDW, IDW).data, o = new Uint8Array(IDW * IDW); for (let i = 0; i < o.length; i++) o[i] = p[i * 4]; IDS = o; IDQ.splice(0).forEach(f => f(o)); }; im.src = 'am.png?v="""+V+"""';
  }
  function muscleMap(d, names, T, sink) {
    if (d.real && !sink) { const n = d.nv, o = new Float32Array(n * 3), A = actTable(names); for (let v = 0; v < n; v++) { let h = 0; for (let k = 0; k < 4; k++) { const b = d.BI[v * 4 + k]; if (b === 7 || b === 13) h += d.BW[v * 4 + k]; } o[v * 3] = A[d.ID[v]]; o[v * 3 + 1] = d.BL[v] / 255; o[v * 3 + 2] = 1 - h; } return o; }""")
rep("sculpt(m);\n    return Object.assign(m, { tex: src.tex","if (!anatomize(m)) sculpt(m); else parts.length = 0;\n    return Object.assign(m, { tex: src.tex")
# вершины: мышца набухает при работе, поворот кожи передаётся в пиксели
rep("out vec2 vUV; out vec3 vMu;`","out vec2 vUV; out vec3 vMu; out vec3 vRx; out vec3 vRy; out vec3 vRz;`")
rep("vMu = vec3(0.0, 0.0, -9.0);`","vMu = vec3(0.0, 0.0, -9.0); vRx = vRy = vRz = vec3(0.0);`")
rep("uniform vec2 uCurl; const float uShl","uniform vec2 uCurl; uniform float uBulge; const float uShl")
rep("  vec3 aP = aPos, aN = aNor;\n","  vec3 aP = aPos + aNor * (uBulge * aMu.x * aMu.y), aN = aNor;\n")
rep("vLm = aLm; vUV = aUV; vMu = aMu;\n  gl_Position","vLm = aLm; vUV = aUV; vMu = aMu;\n  { vec3 k = vec3(uMir, uRefY < 0.0 ? -1.0 : 1.0, 1.0); vRx = qrot(r, vec3(1.0, 0.0, 0.0)) * k; vRy = qrot(r, vec3(0.0, 1.0, 0.0)) * k; vRz = qrot(r, vec3(0.0, 0.0, 1.0)) * k; }\n  gl_Position")
rep("in vec2 vUV; in vec3 vMu; uniform int uMuOn;","in vec2 vUV; in vec3 vMu; in vec3 vRx; in vec3 vRy; in vec3 vRz; uniform int uMuOn; uniform int uMapOn; uniform sampler2D uNT; uniform sampler2D uDT; uniform sampler2D uAT; uniform float uDeep;")
rep("  // glow shell around the hologram: only its far side shows","""  if (uMapOn == 1 && uMode == 4 && uRefl != 2) {
    // a lit sculpture: carved muscles with fibres and tendons; the working ones turn to living red
    vec3 q = texture(uNT, vUV).rgb * 2.0 - 1.0, dt = texture(uDT, vUV).rgb;
    vec3 H = normalize(uL1 + V), n = normalize(mix(normalize(vN), normalize(vRx * q.x + vRy * q.y + vRz * q.z), clamp(vMu.z, 0.0, 1.0)));
    float te = smoothstep(0.08, 0.85, dt.r), cav = mix(1.0, dt.g, clamp(vMu.z, 0.0, 1.0)), fb = clamp((dt.b - 0.5) * 1.9 + 0.5, 0.0, 1.0);
    float ac = texture(uAT, vUV, 1.1).r, wk = smoothstep(0.22, 0.62, ac), pw = mix(0.34, 1.0, smoothstep(0.32, 0.95, uGlowAmt)) * mix(0.6, 1.0, ac);
    float bo = bodyAO(vW, n), oc = cav * bo, nv = clamp(dot(n, V), 0.0, 1.0), e1 = 1.0 - nv;
    float k1 = clamp((dot(n, uL1) + 0.12) / 1.12, 0.0, 1.0), k2 = clamp(dot(n, uRim), 0.0, 1.0), k3 = clamp(dot(n, normalize(uRim * vec3(1.0, 0.6, 1.0) - uL2 * 1.6)), 0.0, 1.0);
    vec3 mu0 = uAnat == 1 ? vec3(0.300, 0.050, 0.038) : vec3(0.030, 0.085, 0.270), te0 = uAnat == 1 ? vec3(0.620, 0.520, 0.420) : vec3(0.110, 0.200, 0.420);
    vec3 mu1 = uAnat == 1 ? vec3(0.980, 0.170, 0.030) : vec3(0.660, 0.045, 0.014), te1 = vec3(0.720, 0.330, 0.190);
    mu1 *= pw; te1 *= mix(0.45, 1.0, pw);
    vec3 al = mix(mix(mu0, te0, te), mix(mu1, te1, te * 0.8), wk) * mix(1.0, 0.62 + 0.76 * fb, 1.0 - te * 0.6);
    vec3 col = al * (k1 * k1 * 1.75 * mix(1.0, oc, 0.7) + (0.050 + 0.045 * n.y) * oc);
    col += al * vec3(0.55, 0.75, 1.0) * (k2 * 0.55 + k3 * 0.32) * oc;
    float s1 = pow(clamp(dot(n, H), 0.0, 1.0), 26.0), s2 = pow(clamp(dot(n, H), 0.0, 1.0), 90.0);
    col += mix(vec3(0.42, 0.62, 1.0), vec3(1.0, 0.62, 0.45), wk) * (s1 * 0.055 + s2 * 0.09) * mix(0.7, 1.3, fb) * oc;
    // light from behind draws the outline
    col += mix(vec3(0.16, 0.42, 1.0), vec3(1.0, 0.36, 0.14), wk * 0.7) * (uAnat == 1 ? 0.55 : 1.0) * pow(e1, 3.4) * (0.14 + 0.62 * k2 + 0.42 * k3) * mix(0.35, 1.0, oc);
    // a working muscle is warm from inside
    col += mu1 * wk * (0.05 + 0.13 * fb) * (0.35 + 0.65 * oc) * (1.0 - te * 0.6);
    // the pelvic floor lies deep inside: it shines through the lower pelvis
    if (uDeep > 0.0) { vec3 z = vU - vec3(0.0, 86.5, -1.0); float d = exp(-(z.x * z.x / 90.0 + z.y * z.y / 46.0 + z.z * z.z / 170.0)); col = col * (1.0 - 0.5 * d) + mu1 * d * uDeep * (0.30 + 0.7 * uGlowAmt) * (0.55 + 0.45 * nv); }
    if (uDayT >= 0.0) {
      vec3 z = vU; float wv = 0.5 + 0.5 * sin(uDayT * 1.6);
      vec3 w3 = vec3(exp(-(z.x * z.x / 190.0 + pow(z.y - 131.0, 2.0) / 95.0)), exp(-(z.x * z.x / 70.0 + pow(z.y - 107.0, 2.0) / 60.0)), exp(-(z.x * z.x / 120.0 + pow(z.y - 178.0, 2.0) / 90.0)));
      vec3 ds = vec3(uDay.w == 1.0, uDay.w == 2.0, uDay.w == 3.0) * (0.12 + 0.20 * wv), on = max(uDay.xyz, ds * (1.0 - uDay.xyz));
      float am = dot(w3, on); am = min(am, 1.0); col = col * (1.0 - 0.90 * am) + vec3(0.95, 0.27, 0.03) * am * (0.05 + 0.50 * k1 * k1 * cav * (0.7 + 0.6 * fb) + 0.22 * pow(e1, 3.0));
    }
    col *= mix(0.70, 1.0, smoothstep(0.0, 14.0, vW.y));
    col = pow(aces(col * 1.12), vec3(1.0 / 2.2)); float al2 = uAlpha;
    if (uRefl == 1) { al2 *= exp(min(vW.y + 0.25, 0.0) / 18.0) * 0.42; col *= vec3(0.55, 0.75, 1.0); }
    frag = vec4(col * al2, al2); return;
  }
  // glow shell around the hologram: only its far side shows""")
# текстуры
rep("      if (d.tex) loadTex(d.tex, t => { sk.tex = t; });","""      if (d.real) {
        let left = 3; const on = () => { if (--left === 0) { sk.tex = sk.nt; sk.map = true; sk.actKey = null; kick(); } };
        loadTex('an.jpg?v="""+V+"""', t => { sk.nt = t; on(); }); loadTex('ad.jpg?v="""+V+"""', t => { sk.dt = t; on(); });
        muscleIds(ids => { if (st.dead) return; sk.ids = ids; sk.at = gl.createTexture(); on(); if (SK && SK.ready && SK.tex && opts.onReady) opts.onReady(); });
      } else if (d.tex) loadTex(d.tex, t => { sk.tex = t; });""")
rep("          gl.uniform1i(gsk.u.uTexOn, skin.tex && !anat ? 1 : 0);","""          gl.uniform1i(gsk.u.uTexOn, skin.tex && !anat && !skin.data.real ? 1 : 0);
          gl.uniform1f(gsk.u.uBulge, skin.data && skin.data.real && !icon ? 0.75 * (s.a || 0) : 0);
          gl.uniform1i(gsk.u.uNT, 0); gl.uniform1i(gsk.u.uDT, 3); gl.uniform1i(gsk.u.uAT, 4); gl.uniform1i(gsk.u.uMapOn, skin.map && holo ? 1 : 0);
          gl.uniform1f(gsk.u.uDeep, skin.map && (st.glow || st.anat) && (def.m || []).indexOf('pelvicFloor') >= 0 ? 1 : 0);
          if (skin.map) {
            const nm = st.glow || st.anat ? (def.m || []) : [], k = nm.join('|');
            gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, skin.at);
            if (skin.actKey !== k) {
              const T = actTable(nm), o = new Uint8Array(skin.ids.length); for (let i = 0; i < o.length; i++) o[i] = T[skin.ids[i]] * 255;
              gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, IDW, IDW, 0, gl.RED, gl.UNSIGNED_BYTE, o); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.generateMipmap(gl.TEXTURE_2D);
              gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); skin.actKey = k;
            }
            gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, skin.dt); gl.activeTexture(gl.TEXTURE0);
          }""")
rep("muscleMap(d, []), gl.DYNAMIC_DRAW)","muscleMap(d, []), gl.DYNAMIC_DRAW)")
rep("LOOK() === 3 && !st.anat && !opts.icon && targets","LOOK() === 3 && !opts.icon && targets")
rep("look = icon ? 4 : st.anat && LOOK() === 3 ? 1 : LOOK()","look = icon ? 4 : LOOK()")
rep("(cine && !st.anat)) return; gl.uniform1i","cine) return; gl.uniform1i")
rep("const MB = muscleLobes('m'), MBN = OS3D.BODY.sex !== 'f'","const MB = muscleLobes('m'), MBN = !(SK && SK.map) && OS3D.BODY.sex !== 'f'")
rep("if (cine && skin && !opts.still) drawSpine(","if (cine && skin && !opts.still && (opts.day || !skin.map)) drawSpine(")
rep("if (holo && skin && !cine) {","if (holo && skin && !cine && !skin.map) {")
rep("uCine == 1 && uMuOn == 1 && uAnat == 0","uCine == 1 && uMuOn == 1")
rep("smoothstep(0.20, 0.85, l)","smoothstep(0.70, 1.10, l)")
rep("if (skin.parts.some(q => q.n === 'brows' && q.tex)) return;","if (skin.data && skin.data.real || skin.parts.some(q => q.n === 'brows' && q.tex)) return;")
rep("            capDraw(c, c, ey.r * 0.97, ey.r * 0.97, EYE_W, null, 0, 0.45);","            const real = skin.data && skin.data.real;\n            capDraw(c, c, ey.r * 0.97, ey.r * 0.97, real ? [0.10, 0.17, 0.36] : EYE_W, null, 0, 0.45);")
rep("ey.r * 0.42, ey.r * 0.42, EYE_I,","ey.r * 0.42, ey.r * 0.42, real ? [0.015, 0.035, 0.10] : EYE_I,")
# снаряды и глаза — тем же светом, что и тело
rep("  if (uMapOn == 1 && uMode == 4 && uRefl != 2) {","""  if (uMapOn == 2) {
    vec3 n = N, H = normalize(uL1 + V); float e1 = 1.0 - clamp(dot(n, V), 0.0, 1.0), k1 = clamp((dot(n, uL1) + 0.12) / 1.12, 0.0, 1.0), k2 = clamp(dot(n, uRim), 0.0, 1.0);
    vec3 al = mix(uCol, vec3(0.05, 0.10, 0.22), 0.35);
    vec3 col = al * (k1 * k1 * 1.6 + 0.07 + 0.04 * n.y + k2 * 0.4) + vec3(0.42, 0.62, 1.0) * pow(clamp(dot(n, H), 0.0, 1.0), 60.0) * 0.22 + vec3(0.16, 0.42, 1.0) * pow(e1, 3.4) * (0.12 + 0.5 * k2);
    col = pow(aces(col * 1.12), vec3(1.0 / 2.2)); frag = vec4(col * uAlpha, uAlpha); return;
  }
  if (uMapOn == 1 && uMode == 4 && uRefl != 2) {""")
rep("        gl.uniform1i(g.u.uAnat, anat ? 1 : 0); gl.uniform3fv(g.u.uHot","        gl.uniform1i(g.u.uMapOn, SK && SK.map && holo && g !== pg.skin ? 2 : 0); gl.uniform1i(g.u.uAnat, anat ? 1 : 0); gl.uniform3fv(g.u.uHot")
rep("Модель тела: MakeHuman.","Модель тела: MakeHuman. Анатомия мышц: BodyParts3D, © The Database Center for Life Science, лицензия CC BY 4.0, с изменениями.")
rep('<link rel="manifest" href="manifest.webmanifest">','<link rel="manifest" href="manifest.webmanifest">\n<link rel="preload" as="image" href="an.jpg?v='+V+'">\n<link rel="preload" as="image" href="ad.jpg?v='+V+'">')
rep("m: ['pelvicFloor'], kf: rep(P(HK, BACK_ARMS)","m: ['pelvicFloor'], kf: rep(P(HK, BACK_ARMS)")
rep("pelvic_floor: lie({ cam: { yaw: 70, pitch: 26 }","pelvic_floor: lie({ cam: { yaw: 24, pitch: 24 }")
# пока карты анатомии грузятся, фигуру не показываем, чтобы не мелькал старый вид
rep("        const sk0 = model0.sk;\n        capsOf(sk0);","        const sk0 = model0.sk;\n        if (skin && skin.data && skin.data.real && !skin.map) return;\n        capsOf(sk0);")
open(P,'w',encoding='utf8').write(s); print('ok8h',len(s))
