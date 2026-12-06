# 林冲推箱的实际参考

四向图以用户批准的道家 Q 版三人图中间人物为身份依据。下列六张都实际传入 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst` 和 `max` 画质。

| 输入 | 用途 |
| --- | --- |
| [获批三人立绘](../classics-preview-v1/preview-three-heroes-v1.png) | 林冲脸型、短须、蓝衣、朱带、靴和红缨枪，以及共同手绘画风 |
| [东向站姿](../classics-independent-battle-v1/lin-chong/e.png) | 右向侧脸、左后枪位、侧身衣纹 |
| [北向站姿](../classics-independent-battle-v1/lin-chong/n.png) | 背面发髻和衣纹面、右侧枪位 |
| [西向站姿](../classics-independent-battle-v1/lin-chong/w.png) | 左向侧脸、发带、持枪与前掌区分 |
| [南向站姿](../classics-independent-battle-v1/lin-chong/s.png) | 正面辨识、空手所在侧和枪保持在画面左侧 |
| [朱砂礼匣](../../ui/spring-festival-v4/court-props/gift-crate.png) | 低箱盖形态及推掌手势提示，也是场景分层预览的箱体 |

[原始母图](master-v1.png)左上、右上、左下、右下分别裁出 `push-e.png`、`push-n.png`、`push-w.png`、`push-s.png`。源格和观察点留在 [registration.json](registration.json)。每个回放的首尾直接读取相同方向的原站姿。 [完整提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)
