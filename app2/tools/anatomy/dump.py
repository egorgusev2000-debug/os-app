from playwright.sync_api import sync_playwright
import base64,numpy as np,json
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); g=b.new_page(viewport={'width':390,'height':844}); g.goto('http://127.0.0.2:8797/dump.html'); g.wait_for_function('window.__D',timeout=60000)
    js="""(n)=>{const o={};for(const k in window[n]){const a=window[n][k];if(typeof a==='number'){o[k]=a;continue}const f=new Float32Array(a),u=new Uint8Array(f.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));o[k]=btoa(s)}return o}"""
    for n in('__B','__D'):
        d=g.evaluate(js,n); np.savez('/home/claude/anat/%s.npz'%n,**{k:(np.frombuffer(base64.b64decode(v),'<f4') if isinstance(v,str) else v) for k,v in d.items()}); print(n,{k:(len(v) if isinstance(v,str) else v) for k,v in d.items()})
    json.dump(g.evaluate('window.__sk'),open('/home/claude/anat/sk.json','w')); b.close()
