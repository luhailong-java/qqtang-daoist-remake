"""Prepare transparent generated sprite cells and apply registered joint motion."""

from math import exp
from pathlib import Path

from PIL import Image, ImageOps


def atlas(path, boxes):
    with Image.open(path) as opened:
        source=opened.convert('RGBA')
    if source.size!=(1536,1024):
        raise ValueError('Selected growth art has a different verified layout')
    records={}
    for state,region in boxes.items():
        pose=source.crop(region)
        alpha=pose.getchannel('A')
        peak=alpha.getextrema()[1]
        if peak<225:
            raise ValueError(f'{state}: the selected painting has no opaque subject')
        normalization=min(242,peak)-60
        alpha=alpha.point(lambda a:max(0,min(255,(a-60)*255//normalization)))
        if alpha.getextrema()!=(0,255):
            raise ValueError(f'{state}: missing usable independent transparent pose')
        pose.putalpha(alpha)
        bounds=alpha.getbbox()
        if bounds is None:
            raise ValueError(f'{state}: the selected art cell is blank')
        pose=pose.crop(bounds)
        if state[1]=='east':
            pose=ImageOps.mirror(pose)
        pose.thumbnail((212,221),Image.Resampling.LANCZOS)
        records[state]=pose
    return records


def ratio(value):
    v=max(0.0,min(1.0,value))
    return v*v*(3.0-2.0*v)


def foot_field(x,centers,width):
    weight=[exp(-((x-p)/width)**2) for p in centers]
    total=max(.76,sum(weight))
    stride=sum(a*((-1)**index) for index,a in enumerate(weight))/total
    return stride


def apply(pose,crown,toes,vertical,centers,kind):
    # Continuous mesh coordinates keep the original painted chest and knee
    # attached while the lower articulation takes an independent stride.
    width,height=pose.size
    margin=27
    expanded=Image.new('RGBA',(width+2*margin,height+2*margin))
    expanded.alpha_composite(pose,(margin,margin))
    w,h=expanded.size
    xs=sorted({0,w,*[round(w*j/13) for j in range(1,13)]})
    ys=sorted({0,h,*[round(h*j/15) for j in range(1,15)]})
    mesh=[]
    start=.73 if kind=='pine' else .62

    def sample(x,y):
        nx=(x-margin)/width
        ny=(y-margin)/height
        upper=ratio((.62-ny)/.60)
        lower=ratio((ny-start)/(1-start))
        dex=foot_field(nx,centers,.078 if kind=='horse' else .115)
        lateral=dex*toes*lower
        lift=max(0,dex*vertical)*lower
        return x-upper*crown-lateral,y+lift

    for x1,x2 in zip(xs,xs[1:]):
        for y1,y2 in zip(ys,ys[1:]):
            quad=[sample(x,y) for x,y in ((x1,y1),(x1,y2),(x2,y2),(x2,y1))]
            mesh.append(((x1,y1,x2,y2),tuple(n for point in quad for n in point)))
    return expanded.convert('RGBa').transform(expanded.size,Image.Transform.MESH,mesh,
        resample=Image.Resampling.BICUBIC).convert('RGBA')
