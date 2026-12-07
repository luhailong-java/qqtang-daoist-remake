"""Build rose, lantern-red and peach hearts for the native airborne emote."""

from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-invincibility-flash-v1/prepare.py'))
FIT = SHARED['opacity_fit']
SAMPLE = Image.Resampling.LANCZOS
HEARTS = {
    'id':188, 'label':'floating-hearts', 'count':9, 'version':65537, 'mode':8,
    'period':120, 'duration':1080, 'origin':(-50,-90,0), 'control':0,
    'consumers':('love',), 'direct':('love',),
}
MASTER = SHARED['ROOT'] / 'assets/native-client-ui/emotion-props-motion-v1/mother-hearts-v1.png'
HUES = ((223,69,58), (228,101,115), (246,163,108))
VARIANTS = ((0,), (0,1), (0,1,0), (0,1,0), (0,1,0,2,1),
            (0,1,0,2,1), (0,1,0,2,1), (0,1,0,2,1), (1,0,2,1))


def heart_art():
    record = SHARED['IO']['record']
    parts, provenance = [], []
    grades = (((1.0,0.71,0.70),(9,1,1)), ((1.0,0.92,0.97),(9,5,4)), ((1.0,0.98,0.75),(11,13,7)))
    with Image.open(MASTER) as atlas:
        source = record(MASTER)
        historical = record(MASTER.with_suffix('.png.generation.json'))
        for i,(grade,lift) in enumerate(grades):
            box = (atlas.width*i//4,0,atlas.width*(i+1)//4,atlas.height//2)
            tile,crop = SHARED['art_crop'](atlas,box,80)
            parts.append(SHARED['color_grade'](tile,grade,lift))
            provenance.append({'asset':source, 'sourceReceipt':historical, 'sourceCell':i,
                               'crop':crop, 'threshold':80, 'rgbGain':grade, 'rgbLift':lift})
    return parts, {'type':'adaptation of existing original project art','paintedParts':provenance}


def bounds(points):
    if not points:
        return []
    x,y = zip(*points, strict=True)
    return [min(x),min(y),max(x)+1,max(y)+1]


def native_particle_windows(alpha):
    """Recover only component windows and per-component opacity budgets from the template."""
    ink = alpha.load()
    remaining = {(x,y) for y in range(alpha.height) for x in range(alpha.width) if ink[x,y] >= 8}
    windows = []
    while remaining:
        seed = remaining.pop()
        queue = [seed]
        cluster = [seed]
        while queue:
            x,y = queue.pop()
            for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if point in remaining:
                    remaining.remove(point)
                    queue.append(point)
                    cluster.append(point)
        x,y,r,b = box = bounds(cluster)
        core = [(u-x,v-y) for u,v in cluster if ink[u,v] >= 32]
        metrics = [{'box':[0,0,r-x,b-y], 'pixels':len(cluster)}, {'box':bounds(core), 'pixels':len(core)}]
        histogram = [0]*256
        for point in cluster:
            histogram[ink[point]] += 1
        windows.append((box,metrics,histogram))
    return sorted(windows, key=lambda entry:(entry[0][1],entry[0][0]))


def heart_sprite(parts, variant, size, angle=0):
    heart = parts[variant]
    if angle:
        rotated = heart.convert('RGBA').rotate(angle, Image.Resampling.BICUBIC, expand=True)
        heart = rotated.crop(rotated.getchannel('A').getbbox()).convert('RGBa')
    return heart.resize(size, SAMPLE).convert('RGBA')


def paint_hearts(frame, source, parts):
    windows = native_particle_windows(source.getchannel('A'))
    variants = VARIANTS[frame]
    if len(windows) != len(variants):
        raise ValueError(f'Original floating heart count changed at frame {frame}')
    paint = Image.new('RGBA', source.size)
    evidence = []
    for i, ((window, metrics, histogram), variant) in enumerate(zip(windows, variants, strict=True)):
        x,y,right,bottom = window
        width, height = right-x, bottom-y
        angle = (-6 if i%2 else 5) if width > 16 else (4 if (i+frame)%2 else -4)
        size = (width,height)
        if frame == 1 and i == 1:
            # The lower pair overlaps briefly as it emerges, then separates into individual particles.
            tile = Image.new('RGBA', size)
            half = width//2 + 1
            tile.alpha_composite(heart_sprite(parts,1,(half,height),7), (0,0))
            tile.alpha_composite(heart_sprite(parts,0,(half,height),-7), (width-half,0))
            used = [1,0]
        else:
            tile = heart_sprite(parts,variant,size,angle)
            used = [variant]
        layer = FIT(tile, (metrics,histogram), HUES[variant])
        paint.alpha_composite(layer,(x,y))
        evidence.append({'componentWindow':window, 'masterCells':used, 'sourceAlpha':metrics,
                         'maxAlpha':max(v for v in range(256) if histogram[v])})
    return paint, {'hearts':evidence}


if __name__ == '__main__':
    SHARED['command'](HERE, HEARTS, heart_art, paint_hearts, (91,108))
