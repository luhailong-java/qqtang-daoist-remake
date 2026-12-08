"""Apply small joined-limb deformations to separate original sprite angles."""

from PIL import Image, ImageOps


def ease(value):
    p=max(0.0,min(1.0,value))
    return p*p*(3.0-2.0*p)


def remap(sprite,field):
    pose=sprite
    w,h=pose.size
    pad=34
    art=Image.new('RGBA',(w+2*pad,h+2*pad))
    art.alpha_composite(pose,(pad,pad))
    sx,sy=art.size
    xs=[round(x*sx/18) for x in range(19)]
    ys=[round(y*sy/19) for y in range(20)]
    grid=[]

    def at(x,y):
        dx,dy=field((x-pad)/w,(y-pad)/h)
        return x-dx,y-dy

    for left,right in zip(xs,xs[1:]):
        for top,bottom in zip(ys,ys[1:]):
            vertices=(at(left,top),at(left,bottom),at(right,bottom),at(right,top))
            grid.append(((left,top,right,bottom),tuple(n for vertex in vertices for n in vertex)))
    return art.convert('RGBa').transform(art.size,Image.Transform.MESH,grid,
        resample=Image.Resampling.BICUBIC).convert('RGBA')


def painted_cells(source,crops,right_facing):
    # Reuse the reviewed alpha extraction and neutral cell normalization.
    images=source(crops)
    if right_facing:
        images={k:ImageOps.mirror(v) if k[1]=='east' else v for k,v in images.items()}
    return images
