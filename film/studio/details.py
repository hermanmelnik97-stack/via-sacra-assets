from design import *
import cairosvg,io
def svg(name,w,h,s):
 raw=cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g stroke="#321e19" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{s}</g></svg>'.encode(),scale=2)
 im=Image.open(io.BytesIO(raw)).resize((w,h),Image.Resampling.LANCZOS)
 ar=np.array(im); ar[:,:,:3]=tex.pigment(ar[:,:,:3],14,.25);png(name,Image.fromarray(ar))
def flower(x,y,r,fill='#bb382c'):
 s=f'<g transform="translate({x} {y}) scale({r/40})" stroke-width="2.8">'
 for j in range(6):s+=f'<path transform="rotate({60*j})" fill="{fill}" d="M0 0Q-26 -34 0 -39Q26 -34 0 0Z"/>'
 return s+'<circle r="12" fill="#ecc15b"/><circle r="4" fill="#603121"/></g>'
s=''
for a,c in [(0,'#dfa748'),(12,'#282d52'),(19,'#295087'),(85,'#f8cc6f'),(100,'#9b3429'),(110,'#f6dda0')]:
 s+=f'<path fill="{c}" d="M440 {6+a*1.35} Q{1300-a*2} 720 440 {1434-a*1.35} Q{-420+a*2} 720 440 {6+a*1.35}Z"/>'
for j in range(36):
 a=math.pi*j/18
 def point(theta,k):return f'{440+314*k*math.cos(theta)},{720+540*k*math.sin(theta)}'
 s+=f'<path d="M440 720 L{point(a,.87)} L{point(a+.089,.87)} Z" fill="#d99836" stroke="none"/>'
for j in range(17):
 u=j/16
 for k in ([1,-1] if 0<j<16 else [1]):
  s+=flower(440+k*380*4*u*(1-u),71+1298*u,25,'#eec572')
svg('mandorla',880,1440,s)
s='<path fill="#84512b" d="M336 193 L377 193 390 1110 412 1154 302 1154 325 1108Z"/>'
for j in range(5):
 y=9+161*j;w=146+50*j;h=318+j*21
 s+=f'<path fill="#34624b" stroke-width="7" d="M360 {y}Q{360-w*.47} {y+h*.69} {360-w} {y+h}Q360 {y+h-65} {360+w} {y+h}Q{360+w*.47} {y+h*.69} 360 {y}Z"/>'
 s+=f'<path stroke-width="7" d="M360 {y+19}v{h-53}"/>'
 for k in [-1,1]:
  for n in range(3):
   xx=k*w*(.26+.21*n);yy=y+h*(.38+.22*n)
   s+=f'<path d="M360 {yy+60} Q{360+xx*.78} {yy+19} {360+xx} {yy-28}" fill="none" stroke="#1c322a" stroke-width="6"/>'
   for m in range(1,5):
    x=360+xx*m/5;v=yy+60-82*m/5
    s+=f'<path d="M{x} {v}q{-13*k} -26 {6*k} -47q{14*k} 28 {-6*k} 47 M{x} {v}q{18*k} -10 {32*k} 6q{-12*k} 10 {-32*k} -6" fill="#92a157" stroke-width="2"/>'
   s+=flower(360+xx,yy-28,16+j*1.4,'#edbb49' if n!=1 else '#bc3828')
svg('fir-ornate',720,1170,s)
s='<path fill="#f3cf86" d="M8 1060 V471 A452 452 0 0 1 912 471V1060H789V471A329 329 0 0 0 131 471V1060Z"/>'
for r,col in [(430,'#a53927'),(410,'#274c77'),(350,'#a53927')]:
 s+=f'<path stroke="{col}" stroke-width="13" fill="none" d="M{460-r} 1060V471 A{r} {r} 0 0 1 {460+r} 471V1060"/>'
for j in range(19):s+=flower(460-380*math.cos(j*math.pi/18),471-380*math.sin(j*math.pi/18),25,'#db873e')
svg('arch-round-cream',920,1070,s)
# Architectural pieces for close views
s='<path fill="#dcae77" d="M66 159H529V604H66Z"/>'
for y in range(195,600,56):
 s+=f'<path stroke="#b48153" stroke-width="2" d="M70 {y}h454"/>'
 for x in range(112+(y//56%2)*52,514,104):s+=f'<path stroke="#b48153" stroke-width="2" d="M{x} {y}v54"/>'
s+='<path d="M12 169L112 10H481L587 169Z" fill="#ae402c" stroke-width="9"/>'
for j in range(16):s+=f'<path stroke="#e18c4f" d="M{121+23*j} 19L{36+35*j} 158"/>'
s+='<path d="M13 171H584" stroke-width="10"/>'
for x in [166,300,434]:s+=f'<path fill="#261d29" d="M{x-25} 331v-74a25 25 0 0 1 50 0v74Z"/>'
s+='<path fill="#382436" d="M240 605V465a60 60 0 0 1 120 0V605Z"/>'
svg('house-simple',600,610,s)
s='<path d="M5 750V226Q56 93 170 10Q287 93 335 226V750Z" fill="#e1ae65" stroke-width="9"/>'
for x in (94,246):
 s+=f'<path fill="#1d4066" d="M{x-63} 712V261Q{x-59} 172 {x} 131Q{x+59} 172 {x+63} 261V712Z"/>'
 for j in range(7):
  y=258+j*65
  s+=f'<path fill="#387194" d="M{x} {y-46}l46 46 -46 46 -46 -46Z"/>'
  s+=f'<circle cx="{x}" cy="{y}" r="6" fill="#d8ae5e"/>'
svg('window-double',340,760,s)
