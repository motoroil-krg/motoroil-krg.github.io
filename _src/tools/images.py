# Готовит фото для сайта: поворот по EXIF, кадрирование, webp+jpg в 2 размерах
import sys, os
from PIL import Image, ImageOps
U=os.environ.get('PHOTOS_DIR','/mnt/project-files/uploads/hearth/')  # папка с исходными фото
def f(p):
    if p.startswith('/'): return p
    return U+[x for x in os.listdir(U) if x.startswith(p)][0]
OUT=sys.argv[1]
JOBS=[ # (src, name, crop box as fractions l,t,r,b or None)
 ('891e2fb8','boks-prigorodnaya-yama',None),
 ('2bd41dec','oborudovanie-zamena-atf',None),
 ('4a705e5c','instrument-maslosbornik',None),
 ('0b1fc567','yama-rabota-master',(0.2,0,1,0.62)),
 ('9c2dc880','fasad-prigorodnaya-1-2',(0,0.1,1,0.95)),
 ('347ebec0','fasad-dyusembekova-67-6',None),
 ('45944119','interer-dyusembekova-67-1v',None),
 ('45941d01','polki-filtry',None),
 ('901acff5','vyveska-dyusembekova-67-8',None),
]
for src,name,crop in JOBS:
    im=ImageOps.exif_transpose(Image.open(f(src))).convert('RGB')
    if crop:
        w,h=im.size; im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    for wdt,suf in ((1100,""),(640,"-640")):
        x=im.copy(); x.thumbnail((wdt,wdt*2))
        x.save(f'{OUT}/{name}{suf}.webp','WEBP',quality=74,method=6)
        if suf=='': x.save(f'{OUT}/{name}.jpg','JPEG',quality=78,optimize=True,progressive=True)
    print(name, im.size, x.size)
