# 孙悟空四向踢泡

东、北、西、南四张低踢接触帧用于足球模式的 `bubble-kicked` 事件。方向按事件里的 `dx/dy` 选择。北向画面保留背部和收短的抬脚透视，南向保留向镜头抬起的鞋底。四帧均包含角色及原手持金箍棒。

四张 256 × 256 RGBA 共用地轴 `(128,224)`，图集 512 × 512，依次为左上东、右上北、左下西、右下南。四段动图使用原站姿、踢泡帧、回到站姿的 90／130／160 毫秒审看节拍。正式节拍待实机验收。

对照图里糖泡单独叠放，分别检查 64 像素格的图面接触和 40 像素格的原相邻格位置。清单标记的是画中可见的支撑鞋、踢鞋和握棒点。正式挂点、碰撞和宿主合成待验。 [踢泡对照](kick-contact-preview.png) · [图集](kick-poses-atlas.png) · [清单](manifest.json)

[东向](e-kick-preview.apng) · [北向](n-kick-preview.apng) · [西向](w-kick-preview.apng) · [南向](s-kick-preview.apng) · [逐图参考与生成回执](REFERENCE_IMAGES.md)

```sh
python -B assets/characters/classics-sun-wukong-soccer-kick-v1/prepare.py --check
```
