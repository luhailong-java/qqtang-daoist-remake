# 诸葛亮四向受击和回正

东、北、西、南各补一张屈膝受击和一张回正，共八张 256 × 256 RGBA。四向保持原黑冠、羽扇、米白云袍和朱腰带。图集 1024 × 512，第一行受击，第二行回正，两行均按东、北、西、南排列。

地面锚点为左上坐标系 `(128, 224)`，左下归一化为 `(0.5, 0.125)`。导出保留实际靴底采样点和裁切框。站姿、受击、回正、站姿的单次预览为 90／90／120／160 毫秒。画面和正式节拍待目验。 [64 像素对照](scale-preview.png) · [东](e-hurt-preview.apng) · [北](n-hurt-preview.apng) · [西](w-hurt-preview.apng) · [南](s-hurt-preview.apng) · [帧位和哈希](manifest.json)

两次作图均使用 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。两张母图都实际传入同一组诸葛亮四向站姿以固定造型和朝向，并各传入一张关羽的同阶段画稿作重心参考。每张母图左上、右上、左下、右下依次对应东、北、西、南。 [诸葛亮四向站姿](../classics-zhuge-liang-stand-directions-v1/README.md) · [受击回执](hurt-master-v1.png.generation.json) · [回正回执](recover-master-v1.png.generation.json)

```sh
python -B assets/characters/classics-zhuge-liang-hurt-motion-v1/prepare.py --check
```
