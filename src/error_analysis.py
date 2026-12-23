import sys,json; pass
from gradcam import *; from data import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,glob
plt.rcParams.update({"font.family":["Liberation Serif","DejaVu Serif"],"font.size":12})
X,y,p=load_folder('../dataset'); V=["Bạc lá","Đốm nâu","Than lá"]
R=[np.load(f'../runs/ResNet-50_s0_f{k}.npz') for k in range(5)]
fold={int(i):k for k,r in enumerate(R) for i in r['test_idx']}; pr={int(i):q for r in R for i,q in zip(r['test_idx'],r['prob'])}
ok=[max((i for i in pr if y[i]==c and pr[i].argmax()==c),key=lambda i:pr[i][c]) for c in range(3)]
bad=sorted((i for i in pr if pr[i].argmax()!=y[i]),key=lambda i:-pr[i].max())
for i in bad: print(p[i],V[y[i]],'->',V[pr[i].argmax()],pr[i].round(2))
sel=ok+bad[:3]
fig,ax=plt.subplots(2,6,figsize=(13,5))
for k,i in enumerate(sel):
    m=load('ResNet-50',f'../runs/ResNet-50_s0_f{fold[i]}.pt'); cam,q,t=gradcam('ResNet-50',m,X[i])
    assert abs(q-pr[i]).max()<1e-2
    ax[0,k].imshow(X[i]); ax[1,k].imshow(overlay(X[i],cam))
    ax[0,k].set_title(f"{'Đúng' if t==y[i] else 'Sai'}: {V[y[i]]}\n→ {V[t]} ({q[t]*100:.0f}%)",color='#1b5e20' if t==y[i] else '#b00020',fontsize=12)
for a in ax.ravel(): a.set(xticks=[],yticks=[]); a.spines[:].set_visible(False)
ax[0,0].set_ylabel('Ảnh đầu vào'); ax[1,0].set_ylabel('Grad-CAM'); plt.tight_layout(); plt.savefig('../results/gradcam.png',dpi=170); plt.close()
# error grid, ViT
R=[np.load(f'../runs/ViT-S-16_s0_f{k}.npz') for k in range(5)]
pr={int(i):q for r in R for i,q in zip(r['test_idx'],r['prob'])}; bad=[i for i in sorted(pr) if pr[i].argmax()!=y[i]]
fig,ax=plt.subplots(1,max(2,len(bad)),figsize=(2.15*len(bad),2.9))
for a,i in zip(ax,bad): a.imshow(X[i]); t=pr[i].argmax(); a.set_title(f"{V[y[i]]}\n→ {V[t]} ({pr[i][t]*100:.0f}%)",fontsize=11); a.axis('off'); print('ViT',p[i],y[i],pr[i].round(2))
plt.tight_layout(); plt.savefig('../results/errors.png',dpi=170)
# acc theo nguồn ảnh
import cv2
src=np.array([cv2.imread('../dataset/'+q).shape[1]==3081 for q in p])
for n in ['CNN','EfficientNet-B0','ResNet-50','ViT-S-16']:
    P=np.zeros((120,3))
    for k in range(5): r=np.load(f'../runs/{n}_s0_f{k}.npz'); P[r['test_idx']]=r['prob']
    h=P.argmax(1)==y; print(n,'camera',h[src&(y>0)].mean().round(3),(src&(y>0)).sum(),'khác',h[~src].mean().round(3),(~src).sum())
