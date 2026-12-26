"""body.onnx (веса fp16) -> body_q8.onnx: большие умножения матриц в int8 (динамически), остальное без изменений"""
import onnx,numpy as np,time
from onnx import helper as H,numpy_helper as N
m=onnx.load('body.onnx'); g=m.graph; I={i.name:i for i in g.initializer}; cast={}
for n in g.node:
    if n.op_type=='Cast' and n.input[0] in I and I[n.input[0]].data_type==10: cast[n.output[0]]=n.input[0]
out=[]; drop=set(); k=0; use={}
for n in g.node:
    for x in n.input: use[x]=use.get(x,0)+1
Tr={n.output[0]:n for n in g.node if n.op_type=='Transpose'}
cnt={}
new=[]
for n in g.node:
    if n.op_type in('MatMul','Gemm'):
        w=cast.get(n.input[1],n.input[1] if n.input[1] in I else None)
        if w and len(I[w].dims)==2 and min(I[w].dims)>=512:
            W=N.to_array(I[w]).astype(np.float32); tB=[a.i for a in n.attribute if a.name=='transB']; 
            if tB and tB[0]: W=W.T
            s=np.maximum(np.abs(W).max(0),1e-8)/127; Q=np.clip(np.round(W/s),-127,127).astype(np.int8); b=f'q8_{k}'; k+=1
            new+= [N.from_array(Q,b+'_w'),N.from_array(s.astype(np.float32),b+'_s')]
            a=n.input[0]; out+=[H.make_node('DynamicQuantizeLinear',[a],[b+'a',b+'as',b+'az']),H.make_node('MatMulInteger',[b+'a',b+'_w',b+'az'],[b+'i']),H.make_node('Cast',[b+'i'],[b+'f'],to=1),H.make_node('Mul',[b+'as',b+'_s'],[b+'sc'])]
            last=n.op_type=='Gemm' and len(n.input)>2
            out.append(H.make_node('Mul',[b+'f',b+'sc'],[b+'m' if last else n.output[0]]))
            if last: out.append(H.make_node('Add',[b+'m',n.input[2]],[n.output[0]]))
            use[n.input[1]]-=1; continue
    out.append(n)
out=[n for n in out if not(n.op_type=='Cast' and n.output[0] in cast and use.get(n.output[0],0)==0)]
u=set(x for n in out for x in n.input); ini=[i for i in g.initializer if i.name in u]+new
del g.node[:]; g.node.extend(out); del g.initializer[:]; g.initializer.extend(ini); onnx.save(m,'body_q8.onnx'); print('заменено',k)
