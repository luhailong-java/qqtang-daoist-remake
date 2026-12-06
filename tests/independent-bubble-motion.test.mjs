import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {createIndependentBubbleMotion,INDEPENDENT_BUBBLE_MOTION,independentBubbleMotionClip} from '../src/trapped-art.js';

const local = path=>readFile(new URL('../'+path,import.meta.url));
const manifests=new Map(await Promise.all(Object.values(INDEPENDENT_BUBBLE_MOTION)
  .flatMap(value=>Object.values(value)).map(async file=>[file,JSON.parse(await local(file))])));
const release=new Set(JSON.parse(await local('release-file-list.json')).files);

test('published bubble animation descriptors retain the original frame and anchor contracts',()=>{
  assert.equal(manifests.size,8);
  for(const [path,source] of manifests){
    const published=independentBubbleMotionClip(source,path);
    assert.deepEqual(independentBubbleMotionClip(published,path),published);
    assert.ok(release.has(path));
    assert.ok(published.frames.every(frame=>release.has(frame.file)));
    assert.throws(()=>independentBubbleMotionClip({...published,groundTopLeftPx:[120,220]},path),/contract/);
  }
});

test('the capture loop, escape and reduced motion keep the same pixel pivot',async()=>{
  const runtime=createIndependentBubbleMotion({
    fetchImpl: async path=>({ok:true,json:async()=>manifests.get(path.slice(2))}),
    createImage:()=>({async decode(){
      const png=await local(this.src.slice(2));
      this.naturalWidth=png.readUInt32BE(16);
      this.naturalHeight=png.readUInt32BE(20);
    }}),
  });
  const results=await runtime.load();
  assert.ok(results.every(result=>result.status==='fulfilled'));
  const draws=[];
  const ctx={drawImage(image,...bounds){draws.push([image.src.split('/').at(-1),...bounds]);}};
  for(const [action,age,reducedMotion] of [
    ['capture',0,false],['capture',110,false],['capture',440,false],
    ['capture',880,false],['capture',880,true],['escape',209,false],
    ['escape',210,false],['escape',489,false],
  ]) assert.ok(runtime.draw(ctx,'maomao',action,age,100,150,128,reducedMotion));
  assert.ok(!runtime.draw(ctx,'maomao','escape',490,100,150,128));
  assert.ok(!runtime.draw(ctx,'maomao','escape',100,100,150,128,true));
  assert.deepEqual(draws.map(draw=>draw[0]),[
    '01-enclose.png','02-sealed.png','03-lean-left.png','02-sealed.png','02-sealed.png',
    '02-open.png','03-land.png','04-ready.png',
  ]);
  assert.ok(draws.every(draw=>JSON.stringify(draw.slice(1))==='[36,38,128,128]'));
});
