# 赵云四向铜针自救

赵云在困泡里取出铜针，向泡壁伸手。东、北、西、南各有备针和伸针两相，共八张 256 × 256 RGBA。现有 `useItem` 在困泡且持针时扣除一枚铜针，并发出 `rescued`；自救满足 `playerId === by`。角色与泡壳可分层叠放。

图集 1024 × 512，第一行备针，第二行伸针，每行按东、北、西、南。保留现有角色地轴 `(128,224)`，悬空画面对位中心为 `(128,119)`。画稿检查了正背侧朝向、铜针尖端朝外、悬空足底、真实透明和 64 像素辨识，正式节拍与运行叠层待验。 [画面对照](scale-preview.png) · [东向回放](e-needle-preview.apng) · [北向回放](n-needle-preview.apng) · [西向回放](w-needle-preview.apng) · [南向回放](s-needle-preview.apng) · [裁切与哈希](manifest.json)

三次作图都使用 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。两张初稿都传入现用赵云四向站姿、赵云困泡画稿和原铜针道具。伸针初稿的针尖方向有误，修订时实际传入该初稿和原铜针，保留其构图并校正四向针尖。初稿作为生成参考保存。 [四向站姿索引](../classics-independent-battle-v1/manifest.json) · [赵云困泡画稿](../classics-independent-trapped-v1/zhao-yun.png) · [原铜针](../../runtime/battle-props-20261112/needle.png) · [备针回执](ready-master-v1.png.generation.json) · [伸针初稿回执](pin-blocking-v1.png.generation.json) · [修订回执](pin-master-v1.png.generation.json)

```sh
python -B assets/characters/classics-zhao-yun-needle-escape-v1/prepare.py --check
```
