# Цветокоррекция: баланс белого, экспозиция, мягкий контраст, приглушение «грязных» коричневых, чёткость, лёгкая виньетка
import sys, os, numpy as np
from PIL import Image, ImageOps, ImageFilter
def grade(im, expo=1.0, wb=0.6, sat=0.88, vign=0.18, warm=0.0):
    im = im.convert('RGB').filter(ImageFilter.MedianFilter(3))
    a = np.asarray(im).astype(np.float32) / 255.0
    # баланс белого (частичный gray-world по средним тонам)
    lum = a.mean(axis=2)
    m = (lum > .25) & (lum < .85)
    means = a[m].mean(axis=0) if m.any() else a.reshape(-1,3).mean(0)
    g = means.mean()
    a = a * (1 + wb * (g / np.maximum(means, 1e-3) - 1))
    a[..., 0] *= 1 + warm; a[..., 2] *= 1 - warm
    # экспозиция по 98-му перцентилю
    p2, p98 = np.percentile(a, 1.5), np.percentile(a, 99.2)
    a = (a - p2) / max(p98 - p2, 1e-3) * expo
    a = np.clip(a, 0, 1)
    # мягкая S-кривая
    a = a + 0.18 * (a - a**2) * (2*a - 1) * -1 * -1
    a = np.clip(0.5 + (a - 0.5) * 1.08, 0, 1)
    # насыщенность (особенно коричнево-оранжевые тона «грязи»)
    l = (0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2])[...,None]
    r,gch,b = a[...,0],a[...,1],a[...,2]
    brown = np.clip((r - b) * 2.2, 0, 1) * np.clip(1 - np.abs(gch - (r+b)/2) * 4, 0, 1) * (l[...,0] < .6)
    s = sat - 0.25 * brown[..., None]
    a = l + (a - l) * s
    # сохраняем фирменный жёлтый (желтые зоны насыщеннее)
    yel = np.clip((r + gch)/2 - b - 0.25, 0, 1)[..., None] * 2
    a = a + (a - l) * yel * 0.35
    # виньетка
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w/2)/(w/2))**2 + ((yy - h/2)/(h/2))**2) / 1.414
    a = a * (1 - vign * d[..., None]**2)
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
