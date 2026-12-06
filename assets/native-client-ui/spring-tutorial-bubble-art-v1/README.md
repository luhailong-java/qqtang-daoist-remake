# 春节糖泡与营救教程图

适用于《灵葫大作战》独立版普通竞技的游戏指南。三张均为 640 × 480 RGB，画中用路线、格位和项目角色说明动作，中文标题及说明保存在 [清单](manifest.json)，可由界面绘制。 [320 × 240 对照](contact.png) · [三张图集](guide-atlas.png)

| 画面 | 规则 |
| --- | --- |
| [放泡与走位](01-bubble-and-escape.png) | 空格放泡，沿拐弯路线离开横、竖爆炸带 |
| [队友营救](02-team-rescue.png) | 同队标记一致。队友走到困泡者正相邻的一格，图中示例从安全方向接近 |
| [持针自救](03-needle-escape.png) | 持有针并被困时按 1。前后两个画框对应同一个角色，解除困泡后消耗一枚针 |

原创新春纸绢底图由 OpenAI 图像 API 生成，槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。实传春灯道场铺装和春节启动插画，分别参考青玉、浅石、哑金与灯笼梅纹。泡、角色、针和营救光弧直接使用本项目已有原创图，逐项来源与哈希见清单。 [春灯道场参考](../../ui/spring-festival-v1/arena/master-v1.png) · [春节启动参考](../../ui/spring-festival-entry-controls-v1/startup/startup-4x3.png) · [原画](backdrop-master.png) · [生成回执](backdrop-master.png.generation.json)

原尺寸导出、320 像素对照和图集回切通过离线复验。另用实际独立版对局逻辑复测放泡后的正交波及、拐弯避开、斜邻不触发营救、正邻队友解围和针消耗。规则图中的五列三行是示意。独立版「游戏指南」的「普通竞技图解」已经使用三张原画，包内路径为 `assets/ui/spring-tutorial/` 下相同文件名。实际设备目验和原生 QBV 教程播放仍待核对。 [对局规则复验](behavior-proof.json) · [运行文件逐项清单](../../../release-file-list.json)

```sh
python -B assets/native-client-ui/spring-tutorial-bubble-art-v1/prepare.py --check
node assets/native-client-ui/spring-tutorial-bubble-art-v1/check-behavior.mjs
```
