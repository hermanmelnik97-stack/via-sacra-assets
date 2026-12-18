import cv2,numpy as np
rng=np.random.default_rng(952)
for name in 'open roof fir-ornate house-simple window-double cap'.split():
 path=f'art/{name}.png'
 a=cv2.imread(path,-1);h,w=a.shape[:2]
 def field(r):return cv2.resize(rng.standard_normal((max(2,h//r),max(2,w//r))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
 y,x=np.mgrid[:h,:w].astype('f')
 def warp():return field(20)*1.34+field(6)*.69+field(2)*.34
 a=cv2.remap(a,x+warp(),y+warp(),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 v=a[:,:,:3].astype('f');v=v*.92+np.array([6,7,10])+(.7+v/320)*(field(14)*9+field(4)*8+field(1)*6)[:,:,None]
 a[:,:,:3]=v.clip(0,255);cv2.imwrite(path,a)
