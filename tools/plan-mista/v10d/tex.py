import numpy as np, cv2
def pnoise(n,scale,seed,oct=5):
    # periodic (seamless) fractal noise via FFT-filtered white noise
    rng=np.random.default_rng(seed); out=np.zeros((n,n),np.float32); amp=1; tot=0
    for o in range(oct):
        w=rng.standard_normal((n,n)).astype(np.float32)
        F=np.fft.fft2(w); fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.fftfreq(n)[None,:]
        f=np.sqrt(fx**2+fy**2); s=scale/(2**o)
        F*=np.exp(-(f*s)**2*8)
        out+=amp*np.real(np.fft.ifft2(F)); tot+=amp; amp*=0.55
    out=(out-out.min())/(out.max()-out.min()); return out
def watercolor_tile(col,n=512,seed=1,var=0.10,gran=0.06,base=(250,244,230)):
    a=pnoise(n,90,seed); b=pnoise(n,12,seed+7,3); g=pnoise(n,2.5,seed+13,2)
    col=np.array(col,np.float32); base=np.array(base,np.float32)
    k=(1-var)+var*2*a[...,None]
    t=col*k - gran*60*(g[...,None]-0.5) - 10*(b[...,None]-0.5)
    return np.clip(t,0,255).astype(np.uint8)
def paper_tile(n=1024,seed=3):
    a=pnoise(n,220,seed); b=pnoise(n,6,seed+1,3); fib=pnoise(n,1.5,seed+2,2)
    base=np.array([241,233,212],np.float32)
    t=base[None,None,:]+ (a[...,None]-0.5)*np.array([14,14,18]) - (b[...,None]-0.5)*6 - (fib[...,None]-0.5)*5
    return np.clip(t,0,255).astype(np.uint8)
