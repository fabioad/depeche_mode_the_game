import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def carrega(path, box=None):
    im = Image.open(path).convert('RGB')
    if box: im = im.crop(box)
    return im.resize((1024,224), Image.LANCZOS)

def paleta_global(im, n):
    q = im.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[:n*3], dtype=np.uint8).reshape(-1,3)
    return q.convert('RGB'), pal

def chao(a, y0, cor):
    a = a.copy(); a[y0:] = cor; return a

def blocos(a):
    return a.reshape(28,8,128,8,3).transpose(0,2,1,3,4).reshape(3584,64,3).astype(np.float32)

def monta(bl, a):
    out = bl.reshape(28,128,8,8,3).transpose(0,2,1,3,4).reshape(224,1024,3)
    a = a.copy(); a[:,:] = np.clip(out+0.5,0,255).astype(np.uint8); return a

def kmeans_tiles(T, K, seed=1, iters=15, pal=None):
    rng = np.random.default_rng(seed)
    # remove blocos ja iguais
    key = T.reshape(len(T),-1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    U = T[np.unique(key, axis=0, return_index=True)[1]]
    print('unicos reais', len(U), 'blocos', len(T))
    # init: kmeans++ simplificado
    C = [U[rng.integers(len(U))]]
    d2 = ((U-C[0])**2).sum((1,2))
    for _ in range(1,K):
        i = rng.choice(len(U), p=d2/d2.sum())
        C.append(U[i])
        d2 = np.minimum(d2, ((U-C[-1])**2).sum((1,2)))
    C = np.array(C)
    for it in range(iters):
        # dist
        D = ((U[:,None,:,:]-C[None,:,:,:])**2).sum((2,3))
        lab = D.argmin(1)
        novo = C.copy()
        for k in range(K):
            m = lab==k
            if m.any(): novo[k] = U[m].mean(0)
        if np.allclose(novo, C): break
        C = novo
        print('it', it, 'err', D.min(1).mean())
    # para cada bloco original, acha centroide mais perto
    D = ((T[:,None,:,:]-C[None,:,:,:])**2).sum((2,3))
    lab = D.argmin(1)
    R = C[lab]
    if pal is not None:
        # arredonda cada pixel para cor da paleta mais proxima
        d = ((R[:,:,:,None,:]-pal[None,None,None,:,:])**2).sum(-1)
        R = pal[d.argmin(-1)].astype(np.float32)
    return R

if __name__ == '__main__':
    import sys
    src = sys.argv[1]; K = int(sys.argv[2]); ncol = int(sys.argv[3]); out = sys.argv[4]
    im = carrega(src)
    imq, pal = paleta_global(im, ncol)
    a = np.array(imq); a = chao(a, 140, np.median(a[215:224].reshape(-1,3),axis=0).astype(np.uint8))
    T = blocos(a)
    R = kmeans_tiles(T, K, pal=pal)
    rec = monta(R, a)
    Image.fromarray(rec).save(out)
