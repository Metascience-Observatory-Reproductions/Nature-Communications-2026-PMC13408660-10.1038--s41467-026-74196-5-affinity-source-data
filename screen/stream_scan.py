"""Same-stream search over the unpacked Source Data zip.

Usage (from the repository root, with the zip unpacked under sources/moesm5/):
    python screen/stream_scan.py sources/moesm5 > screen/stream_scan_output.txt

Every numeric column of every CSV and XLSX sheet is cut into 20-value windows (every 5th start).
Each window is correlated with every 20-draw window of the first 4,000 draws of
np.random.default_rng(42).standard_normal and .random. A HIT line is printed when the best
|r| exceeds 0.9999: (file, sheet, column, distribution, window start index in the column,
stream offset, |r|). An affine map value = a + b * draw gives |r| = 1.
"""
import sys, glob, os, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
root=sys.argv[1]
L=20; NOFF=4000
streams={'normal':np.random.default_rng(42).standard_normal(NOFF+L),'uniform':np.random.default_rng(42).random(NOFF+L)}
SW={}
for k,s in streams.items():
    W=np.lib.stride_tricks.sliding_window_view(s,L)[:NOFF]
    W=W-W.mean(1,keepdims=True); W/=np.linalg.norm(W,axis=1,keepdims=True); SW[k]=W
hits=[]; ncols=0
for f in sorted(glob.glob(root+'/**/*',recursive=True)):
    if not os.path.isfile(f): continue
    try:
        if f.endswith('.csv'): sheets={'':pd.read_csv(f)}
        elif f.endswith('.xlsx'): sheets=pd.read_excel(f,sheet_name=None)
        else: continue
    except Exception as e: print('skip',f,e); continue
    for sn,df in sheets.items():
        for c in df.columns:
            x=pd.to_numeric(df[c],errors='coerce').values.astype(float)
            ok=~np.isnan(x)
            if ok.sum()<L: continue
            ncols+=1
            x=x[ok]
            V=np.lib.stride_tricks.sliding_window_view(x,L)[::5]
            V=V-V.mean(1,keepdims=True); n=np.linalg.norm(V,axis=1,keepdims=True); good=(n[:,0]>1e-9)
            V=V[good]/n[good]
            if len(V)==0: continue
            for k,W in SW.items():
                C=np.abs(V@W.T)
                i,j=np.unravel_index(C.argmax(),C.shape)
                if C.max()>0.9999: hits.append((os.path.relpath(f,root),sn,c,k,int(np.where(good)[0][i]*5),int(j),float(C.max())))
print('columns scanned',ncols)
for h in hits: print('HIT',h)
