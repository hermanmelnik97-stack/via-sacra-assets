import os,math,io,random
import cv2,numpy as np,cairosvg
from PIL import Image,ImageDraw
import sys
sys.path.insert(0,'src/film')
import tex
rng=random.Random(67)
def paint(n,w,h,s):
 raw=cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><g stroke="#3b241b" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{s}</g></svg>'.encode(),scale=1.6)
 a=np.array(Image.open(io.BytesIO(raw)).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS))
 y,x=np.indices((h,w),np.float32)
 def noise(i):return sum((tex.noise(h,w,t,i+t)-.5)*v for t,v in [(3,1.35),(10,2.4),(26,4.4)])
 a=cv2.remap(a,x+noise(17),y+noise(35),cv2.INTER_LINEAR)
 d=tex.noise(h,w,2,11)*.19+tex.noise(h,w,7,92)*.26+tex.noise(h,w,25,5)*.24+tex.noise(h,w,71,109)*.21
 b=a[:,:,:3].astype(float)
 b=b*(.53+d[:,:,None])+np.random.default_rng(16).normal(0,7,(h,w,1))
 a[:,:,:3]=np.clip(b,0,255)
 Image.fromarray(a).save('art/'+n+'.png')
def leaf(x,y,ang,z,c):
 return f'<g transform="translate({x} {y}) rotate({ang}) scale({z})"><path fill="{c}" d="M0 0 Q-58 -94 19 -153 Q78 -29 0 0Z"/><path stroke-width="4" fill="none" d="M0 0Q-2 -71 18 -137M0 -47L-19 -73M2 -71L27 -97M5 -93L-8 -110"/><path d="M-12 -43Q-28 -102 12 -134" fill="none" stroke="#dac978" stroke-width="3"/></g>'
apple='<path fill="#b83927" d="M247 157 C404 55 525 224 438 391 Q371 522 248 469 C99 538 9 316 52 208 Q109 87 247 157Z"/><path fill="#dc5733" stroke="none" d="M74 233Q110 121 248 177Q413 108 421 271Q383 422 214 435Q55 393 74 233Z"/><path fill="#ad7036" d="M235 177 Q238 120 200 59L227 51 Q261 114 254 178Z"/><path fill="none" d="M188 166Q241 202 301 161"/><path stroke="#ffcb82" stroke-width="12" d="M99 264Q104 208 159 190" fill="none"/>'+leaf(244,126,56,1.12,'#637537')
for j in range(13):apple+=f'<path stroke-width="3" stroke="#712f20" d="M{294+j*9} {445-j*5}q31 -21 44 -62" fill="none"/>'
paint('pome',500,508,apple)
fig='<path fill="#604160" d="M188 40Q228 140 134 214C-42 355 73 500 263 478C471 460 448 296 339 209Q244 149 219 32Z"/><path fill="#a46977" d="M215 121C244 244 60 290 150 421Q238 510 326 404C391 307 241 212 215 121Z"/><path fill="#b1a14a" d="M192 75L173 19L218 16L227 67Z"/>'
for x in range(-4,5):fig+=f'<path fill="none" stroke="#e9b988" stroke-width="3" d="M225 201Q{246+x*55} 338 {241+x*22} 436"/>'
paint('fig',487,510,fig)
gr=leaf(248,148,-66,1.3,'#628742')+'<path d="M218 188Q285 108 324 30" stroke-width="18" stroke="#764221"/>'
for j in reversed(range(5)):
 for k in range(5-j):
  x=94+77*k+j*39;y=176+j*69+rng.randint(-6,6)
  gr+=f'<circle cx="{x}" cy="{y}" r="49" fill="{rng.choice(["#75577d","#54497a","#71426a"])}"/><path fill="none" stroke="#dbc8b2" d="M{x-28} {y-5}q0 -20 20 -21"/>'
paint('bunch',500,530,gr)
s='<path fill="#517447" d="M244 412C97 477 14 375 105 350C-51 259 48 170 165 236C57 57 178 61 203 123Q250 -88 295 121C385 19 406 172 337 228C468 113 554 262 394 339C529 390 362 474 264 419L279 496H249Z"/><path d="M264 482L249 58M251 384L82 240M252 373L431 246M252 288L163 134M253 286L351 136M249 402L123 383M255 403L403 380" stroke="#d9c377" stroke-width="9"/>'
for j in range(6):s+=f'<path stroke-width="4" fill="none" d="M246 {146+34*j}l-27 -25M260 {146+34*j}l26 -27"/>'
paint('figleaf',500,510,s)
tree='<path fill="#a56435" d="M382 1173 Q512 1113 449 668 Q227 519 187 301 Q243 499 455 579 L425 207 Q519 377 516 634 Q751 495 752 287 Q780 547 548 712 Q493 1090 626 1177 Q558 1167 499 1149Q462 1179 382 1173Z"/>'
for j in range(7):tree+=f'<path stroke-width="4" d="M{438+j*17} 1144Q{506+j*6} 1059 {460+j*11} 697" fill="none" stroke="{["#5a331f","#e0a957"][j%2]}"/>'
for x,y,r in [(473,264,224),(241,370,210),(748,365,211),(500,497,174)]:
 tree+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="#284c3c"/>'
 for j in range(25):
  ang=j*137.5;u=math.radians(ang);rr=(j/25)**.5*r*.72
  tree+=leaf(x+rr*math.sin(u),y-rr*math.cos(u),ang+rng.randint(-41,41),rng.uniform(.53,.87),rng.choice(['#5f783a','#557041','#7d873e','#395c43']))
paint('eden',1000,1200,tree)
book='<path fill="#983128" stroke-width="12" d="M20 53H1059V750H20Z"/>'
for j in range(4):
 y=86-j*17
 book+=f'<path fill="#e9c88d" d="M39 {y}Q286 {y-40} 540 {y+45}Q767 {y-32} 1040 {y}V{718-j*13}Q744 {678-j*13} 540 {735-j*13}Q319 {680-j*13} 39 {720-j*13}Z"/>'
book+='<path d="M540 78V688" stroke-width="10" stroke="#98713e"/>'
for x in [82,595]:
 for j in range(10):book+=f'<path stroke="#ab7254" stroke-width="2" d="M{x} {135+51*j}h399"/>'
paint('codex',1080,780,book)
s='<circle cx="450" cy="450" r="436" fill="#ca913a"/><circle cx="450" cy="450" r="416" fill="#872d24"/><circle cx="450" cy="450" r="376" fill="#ebcb92"/>'
for j in range(76):
 u=j*math.pi/38;s+=f'<circle cx="{450+396*math.cos(u)}" cy="{450+396*math.sin(u)}" r="8" fill="#ffe5ab" stroke-width="2"/>'
paint('round',900,900,s)
paint('folio',360,610,'<rect x="10" y="10" width="340" height="590" fill="#dfb251"/><rect x="24" y="24" width="312" height="562" fill="#872d24"/><rect x="39" y="39" width="282" height="532" fill="#eed19c"/><path d="M66 86h228M66 102h228M66 510h228M66 526h228" stroke="#ad442d"/>')
