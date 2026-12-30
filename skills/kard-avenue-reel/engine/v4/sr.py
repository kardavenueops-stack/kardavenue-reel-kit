"""Real-ESRGAN general x4v3 without torch: weights read with a restricted unpickler, run through onnxruntime"""
import zipfile,pickle,numpy as np,sys,collections,cv2,onnx,onnxruntime as ort
from onnx import helper as h,numpy_helper as nh,TensorProto as TP
# weights: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
import os; z=zipfile.ZipFile(os.environ.get('SR_W','/tmp/realesr-general-x4v3.pth')); root=z.namelist()[0].split('/')[0]
def reb(st,off,size,stride,*a): 
    n=int(np.prod(size)); return st[off:off+n].reshape(size).copy()
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n)==('collections','OrderedDict'): return collections.OrderedDict
        if (m,n)==('torch._utils','_rebuild_tensor_v2'): return reb
        if m=='torch' and n in('FloatStorage','HalfStorage'): return np.float32 if n[0]=='F' else np.float16
        raise pickle.UnpicklingError(m+'.'+n)
    def persistent_load(s,p): return np.frombuffer(z.read(f'{root}/data/{p[2]}'),p[1])
d=U(z.open(f'{root}/data.pkl')).load(); d=d.get('params',d.get('params_ema',d)); ks=list(d); print(len(ks),ks[:3],d[ks[0]].shape,d[ks[-2]].shape)
N=[];I=[];x='x'; idx=sorted({int(k.split('.')[1]) for k in ks})
for i in idx:
    w=d[f'body.{i}.weight'].astype(np.float32)
    if w.ndim==4:
        I+=[nh.from_array(w,f'w{i}'),nh.from_array(d[f'body.{i}.bias'].astype(np.float32),f'b{i}')]; N.append(h.make_node('Conv',[x,f'w{i}',f'b{i}'],[f'y{i}'],pads=[1]*4))
    else: I.append(nh.from_array(w.reshape(-1,1,1),f'w{i}')); N.append(h.make_node('PRelu',[x,f'w{i}'],[f'y{i}']))
    x=f'y{i}'
I.append(nh.from_array(np.array([1,1,4,4],np.float32),'sc'))
N+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['x','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),h.make_node('Add',['ps','up'],['o'])]
g=h.make_graph(N,'g',[h.make_tensor_value_info('x',TP.FLOAT,[1,3,None,None])],[h.make_tensor_value_info('o',TP.FLOAT,[1,3,None,None])],I)
m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]); m.ir_version=9; S=ort.InferenceSession(m.SerializeToString())
def up(im):
    x=im[...,2::-1].astype(np.float32).transpose(2,0,1)[None]/255; o=S.run(None,{'x':x})[0][0].transpose(1,2,0)[...,::-1]; return np.clip(o*255,0,255)
def kartu(src,dst,lebar=None):
    """sharpen a card scan: feed it at its true resolution, keep the scan's own colour, 1432 x 2000 out"""
    o=cv2.imread(src); w=lebar or min(o.shape[1],733); s=up(cv2.resize(o,(w,round(o.shape[0]*w/o.shape[1])),interpolation=cv2.INTER_AREA)); W,H=1432,2000
    s=cv2.resize(s,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); b=cv2.resize(o,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); s+=cv2.GaussianBlur(b,(0,0),12)-cv2.GaussianBlur(s,(0,0),12); cv2.imwrite(dst,np.clip(s*.8+b*.2,0,255).astype(np.uint8))
if __name__=='__main__': kartu(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None)
