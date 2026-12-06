import sys, numpy as np
from PIL import Image
def curve(f, xr, yr, box=(71,1562,91,845)):
    a = np.array(Image.open(f).convert('RGB')).astype(int)
    x0,x1,y0,y1 = box
    r,g,b = a[...,0],a[...,1],a[...,2]
    col = (np.max(a,2)-np.min(a,2)) > 80        # saturated pixels = the curve
    xs, ys = [], []
    for x in range(x0+1, x1):
        yy = np.where(col[y0+1:y1, x])[0]
        if len(yy):
            xs.append(x); ys.append(y0+1+yy.mean())
    xs, ys = np.array(xs, float), np.array(ys)
    X = xr[0] + (xs-x0)/(x1-x0)*(xr[1]-xr[0])
    Y = yr[0] + (ys-y0)/(y1-y0)*(yr[1]-yr[0])
    return X, Y
if __name__ == "__main__":
    d = sys.argv[1]
    out = {}
    for n, yr in (("S11",(-4,-22)),("S22",(-4,-22)),("S12",(-5,-35)),("S21",(-5,-35))):
        X,Y = curve(f"{d}/{n}.png", (1.2,1.4), yr)
        out[n] = np.c_[X,Y]
        print(n, len(X), [f"{x:.3f}:{y:.1f}" for x,y in zip(X[::150],Y[::150])], "min", round(Y.min(),2), round(X[Y.argmin()],4))
    np.savez("bill_s.npz", **out)
