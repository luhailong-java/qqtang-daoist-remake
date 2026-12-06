# 林冲四向推箱

四张接触关键帧用于推箱模式已有的 `box-pushed` 事件。林冲按东、北、西、南的既有辨识轮廓屈膝前倾，空手伸掌施力，另一手持原红缨枪。单帧只包含角色和手持枪。

256 × 256 RGBA，左上坐标地轴 `(128,224)`，左下归一化 `(0.5,0.125)`。512 × 512 图集按左上东、右上北、左下西、右下南排列。四条预览用同方向原站姿、推箱关键帧、回到站姿，依次 90、170、130 毫秒。

原朱砂礼匣在接触预览中独立叠放。中排用 64 像素礼匣示意掌面接触，下排以相邻的 40 像素地格检查比例。掌面、枪杆握点、鞋底和箱体采样点均按画中可见像素登记。物理接触、装备挂点、正式节拍和实机表现待验。 [接触预览](push-contact-preview.png)

[东](e-push-preview.apng) · [北](n-push-preview.apng) · [西](w-push-preview.apng) · [南](s-push-preview.apng) · [图集](push-atlas.png) · [逐图参考](REFERENCE_IMAGES.md) · [清单](manifest.json)

```sh
python -B assets/characters/classics-lin-chong-box-push-v1/prepare.py --check
```
