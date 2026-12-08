# Rebuilds portrait.webp from the Commons original (big.png, 1280px). Run from a folder holding big.png.
import cv2,numpy as np
im=cv2.imread('big.png');h,w=im.shape[:2]
# 1) background = pure white connected to the border
bgc=(im.min(axis=2)>=250).astype(np.uint8);ff=bgc.copy();mk=np.zeros((h+2,w+2),np.uint8)
for s in [(0,0),(w-1,0),(0,h//2),(w-1,h//2),(w//2,0)]:
  if ff[s[1],s[0]]==1: cv2.floodFill(ff,mk,s,2)
fig=(ff!=2).astype(np.uint8)*255
closed=cv2.morphologyEx(fig,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(71,71)))
closed=cv2.morphologyEx(closed,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
# 2) left sleeve: hand-traced outer outline (blown out to pure white in the photo)
Y=int(h*.45);P=np.array([(232,118),(170,165),(118,235),(85,320),(62,420),(48,520),(40,620),(38,720),(42,832)],np.float64)
t=np.linspace(0,1,len(P));tt=np.linspace(0,1,400)
cs=np.stack([np.interp(tt,t,P[:,0]),np.interp(tt,t,P[:,1])],1)
for _ in range(6):cs[1:-1]=(cs[:-2]+cs[1:-1]*2+cs[2:])/4
poly=np.vstack([cs,[[int(w*.35),832],[int(w*.35),118]]]);poly[:,1]+=Y
sl=np.zeros((h,w),np.uint8);cv2.fillPoly(sl,[poly.astype(np.int32)],255)
mask=np.maximum(cv2.erode(closed,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))),sl)
# 3) fill any blown-out pixels inside the figure that were background-white
hole=((mask>0)&(ff==2)).astype(np.uint8)*255
hole[sl>0]=0                          # the sleeve keeps its real (very light) pixels
out=cv2.inpaint(im,hole,9,cv2.INPAINT_TELEA)
a=cv2.GaussianBlur(mask,(0,0),0.9).astype(np.float32)
a*=np.clip((h-np.arange(h))/(h*.16),0,1)[:,None]
cv2.imwrite('portrait.webp',np.dstack([out,a.astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,90])


