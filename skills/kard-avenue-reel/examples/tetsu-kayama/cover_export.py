"""Final cover with the magnifier.  python3 cover_export.py [scale] -> cover.png + cover_3x4.png
Run cover_layers.py first. Scale 2 = native 2160x3840 text, logo and loupe (photo and scans are only resampled)."""
import base64,functools,http.server,sys,threading
import cv2,numpy as np
from kit import paint,HERE
F=6
def crop(name,cx,cy,w,D,rot):
    """w card-pixels around (cx,cy) of the flat-paint art, turned with the tilted card"""
    P=np.asarray(paint(name,F)); x,y=int((cx-w/2)*F),int((cy-w/2)*F); M=cv2.getRotationMatrix2D((cx*F,cy*F),rot,1); M[:,2]+=[-x,-y]
    a=cv2.warpAffine(P,M,(w*F,w*F)).astype(np.float32); h=cv2.GaussianBlur(a[...,3]/max(a[...,3].max(),1e-6),(0,0),1.2)
    lit=np.clip((np.roll(h,2,0)-np.roll(h,-2,0))*-.5+(np.roll(h,2,1)-np.roll(h,-2,1))*-.35,-.35,.35)[...,None]
    return cv2.resize((a[...,2::-1]*(1.06+.45*lit)).clip(0,255).astype(np.uint8),(D,D),interpolation=cv2.INTER_AREA)
def loupe(base,S,name='pika',c=(160,618),D=286,at=(386,284),w=168,rot=9):
    """c, D: centre and diameter on the 1080 cover; at, w: the card pixels it shows. Put it on the subject's face, never on card text."""
    H,W=base.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)/S; d=np.hypot(xx-c[0],yy-c[1]); R=D/2; m=lambda r:np.clip((r-d)*S+.5,0,1)[...,None]
    sh=np.clip(1-(np.hypot(xx-c[0]-6,yy-c[1]-16)-R-16)/46,0,1)[...,None]**2*.5; o=base*(1-sh)
    a=np.radians(128); u=(xx-c[0])*np.cos(a)+(yy-c[1])*np.sin(a); v=-(xx-c[0])*np.sin(a)+(yy-c[1])*np.cos(a); bar=lambda u0,u1,hw:np.clip(np.minimum(np.minimum(u-u0,u1-u),hw-np.abs(v))*S+.5,0,1)[...,None]
    sheen=(1-np.abs(v/24+.25))[...,None].clip(0,1); q=bar(R+8,R+150,23); o=o*(1-q)+(np.array([30,26,24])+90*sheen)*q; q=bar(R+6,R+34,27); o=o*(1-q)+(np.array([150,190,215])*(.55+.55*sheen)).clip(0,255)*q
    k=m(R+16); g=np.arctan2(yy-c[1],xx-c[0]); o=o*(1-k)+(190+55*np.cos(g*2+1.1))[...,None]*np.array([.86,.97,1.])*k; k=m(R+4); o=o*(1-k)+np.array([40,38,36])*k
    z=np.zeros_like(base); n=int(D*S); p=crop(name,*at,w,n,rot); x0,y0=int((c[0]-R)*S),int((c[1]-R)*S); X0=max(0,x0); z[y0:y0+n,X0:x0+n]=p[:,X0-x0:]; k=m(R); return (o*(1-k)+z*k).clip(0,255).astype(np.uint8)
def layout(S):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a): pass
    h=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=HERE+'/cover_editor')); threading.Thread(target=h.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(); g.goto(f'http://127.0.0.1:{h.server_port}/index.html?s={S}'); g.wait_for_timeout(2500); u=g.evaluate("document.getElementById('c').toDataURL('image/png')"); b.close()
    h.shutdown(); return cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),cv2.IMREAD_COLOR)
if __name__=='__main__':
    S=int(sys.argv[1]) if len(sys.argv)>1 else 1; o=loupe(layout(S),S); cv2.imwrite('cover.png',o); cv2.imwrite('cover_3x4.png',o[240*S:1680*S]); print(o.shape)
