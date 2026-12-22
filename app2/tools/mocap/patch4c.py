s=open('/home/claude/app/index7.html',encoding='utf8').read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a); assert n==cnt,(n,a[:120]); s=s.replace(a,b)
def rl(a,b):
    global s
    k=s.rindex(a); s=s[:k]+b+s[k+len(a):]
rep("<header class=\"axtop meh\">${spineSvg(st.lvl)}<div><h1>Твоя ось</h1><p>Собрана до позвонка <b>${esc(lvlTitle(st.lvl))}</b></p>","<header class=\"mih mey\"><div class=\"mes\" aria-hidden=\"true\"><canvas id=\"my-cv\"></canvas></div><div class=\"meb\"><small>${st.lvl} из 25</small><h2>Твоя ось</h2><p>Собрана до позвонка <b>${esc(lvlTitle(st.lvl))}</b>. Каждый шаг добавляет очки, и загорается следующий.</p>")
rep("  if (UI.tab === 'mind' && mindHub()) mountMind();","  if (UI.tab === 'mind' && mindHub()) mountMind();\n  if (UI.tab === 'progress') { const c = document.getElementById('my-cv'); if (c) live('main', cycler(c, ['me_back'], null, 2, { day: () => [0, 0, 0, 0], interactive: true, pad: 0.2 })); }")
rep("    live('me_walk',","    MOVES.me_back = Object.assign({}, MOVES.me_stand, { cam: { yaw: 158, pitch: 3 }, focus: 'spine' }); delete MOVES.me_back._pr;\n    live('me_walk',")
rep("let f = def.focus === 'upper' ?","let f = def.focus === 'spine' ? ['HC', 'P0', 'SL', 'SR'] : def.focus === 'upper' ?")
css='''.mey { height: 600px; --pc: #E2B65C; background: radial-gradient(75% 55% at 50% 36%, #10204A 0%, #0A1027 52%, #0B0D15 100%); } .mey .mes { inset: 0 0 178px; } .mey .mes canvas { touch-action: pan-y; } .mey .meb p { -webkit-line-clamp: 4; } .mey .meb p b { color: #E2B65C; font-weight: 600; } .mey .bar { width: 100%; background: rgba(255,255,255,.14); margin-top: 6px; } .mey .small { color: #A39D92 !important; font-weight: 400; } .mey .linkbtn { min-height: 32px; }
'''
k=s.index("@media (prefers-reduced-motion: reduce) { .axl::after"); s=s[:k]+css+s[k:]
import re
m=re.search(r"(function stillMs\(def\) \{|const stillMs = def => \{?)",s); print('still',m and m.group(0))
s=s[:m.end()]+(" if (def.mc) return OS3D.prep(def).total * ({ sun: 0.2, win: 0.4 }[def.mc] || 0.36);" if m.group(0).endswith('{') else " def.mc ? OS3D.prep(def).total * ({ sun: 0.2, win: 0.4 }[def.mc] || 0.36) :")+s[m.end():]
# слабый телефон: сначала меньше точек, затем простая картинка, но движение остаётся плавным
a="      const dpr = Math.min(2, window.devicePixelRatio || 1);\n      const w = Math.max(10, canvas.clientWidth)"; k=s.rindex(a); s=s[:k]+a.replace("|| 1);","|| 1) * (CI ? PERF.q : 1);")+s[k+len(a):]
rep("  function mount(canvas, def, opts) {\n    opts = opts || {};\n    if (!supported())","  const PERF = { q: 1, off: false };\n  function mount(canvas, def, opts) {\n    opts = opts || {};\n    if (!supported())")
rep("    if (opts.cine) { try { CI =","    if (opts.cine && !PERF.off) { try { CI =")
rl("        st.last = now;\n      }\n      draw();","        st.last = now;\n        if (CI && dt > 0 && dt < 100 && !window.OS3_KEEP) { st.fn = (st.fn || 0) + 1; if (st.fn > 20) st.ft = (st.ft || 0) + dt; if (st.fn >= 80) { const a = st.ft / 60; st.fn = 0; st.ft = 0; if (a > 38) { if (PERF.q > 0.6) PERF.q -= 0.25; else { PERF.off = true; CI = null; } } } }\n      }\n      draw();")
rep('<p class="small muted" id="syncline">${syncText()}</p>','<p class="small muted" id="syncline">${syncText()}</p>\n    <p class="small muted">Часть движений снята с живых людей: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu; учебные ролики корпуса морской пехоты США (DVIDS, общественное достояние; это не означает одобрения приложения). Модель тела: MakeHuman.</p>')
assert 'body.png' in s; s=s.replace("body.png'","body.png?v=2'").replace('body.png"','body.png?v=2"')
open('/home/claude/app/index8.html','w',encoding='utf8').write(s); print('ok8')
