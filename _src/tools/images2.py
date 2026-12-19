import sys, os, json
sys.path.insert(0, '/home/user/work')
from PIL import Image, ImageOps
from grade import grade
U='/mnt/project-files/uploads/hearth/'
def f(p): return p if p.startswith('/') else U+[x for x in os.listdir(U) if x.startswith(p)][0]
OUT=sys.argv[1]; only=sys.argv[2:] 
JOBS=[ # src, name, crop(l,t,r,b), grade kwargs
 ('891e2fb8','boks-prigorodnaya-yama',(0,0.02,1,0.74),dict(expo=1.02,sat=.85)),
 ('2bd41dec','oborudovanie-zamena-atf',(0,0.08,1,0.86),dict(expo=1.03,sat=.92)),
 ('4a705e5c','instrument-maslosbornik',(0.0,0,1,0.85),dict(expo=1.3,sat=.85,vign=.2)),
 ('9c2dc880','fasad-prigorodnaya-1-2',(0,0.05,1,0.8),dict(expo=1.0,sat=.95,wb=.4)),
 ('347ebec0','fasad-dyusembekova-67-6',(0,0.18,1,0.9),dict(expo=1.0,sat=1.0,wb=.3)),
 ('45944119','interer-dyusembekova-67-1v',(0.06,0.04,0.94,0.8),dict(expo=1.08,sat=.8,wb=.7,vign=.22)),
 ('45941d01','polki-filtry',(0,0.05,1,0.95),dict(expo=1.05,sat=.9)),
 ('901acff5','vyveska-dyusembekova-67-8',(0,0.05,1,0.85),dict(expo=1.0,sat=1.0,wb=.3)),
]
dims={}
for src,name,crop,kw in JOBS:
    if only and name not in only: continue
    im=ImageOps.exif_transpose(Image.open(f(src))).convert('RGB')
    w,h=im.size; im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    im.thumbnail((1400,1400)); im=grade(im,**kw)
    for wdt,suf in ((1100,''),(640,'-640')):
        x=im.copy(); x.thumbnail((wdt,wdt*2))
        x.save(f'{OUT}/{name}{suf}.webp','WEBP',quality=76,method=6)
        if suf=='': x.save(f'{OUT}/{name}.jpg','JPEG',quality=80,optimize=True,progressive=True); dims[name]=list(x.size)
print(json.dumps(dims))
