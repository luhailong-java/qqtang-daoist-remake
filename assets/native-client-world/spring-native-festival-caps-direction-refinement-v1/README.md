# 青云飞行帽与米雪绒鼠帽的原生视向

青云飞行帽重排后视的皮革帽冠、红缝线和短耳护，留出后颈。米雪绒鼠帽重建后视绒面，并抬高正面开口，让两枚小铃铛沿面颊外侧悬挂。两件使用各自同编号的项目原创库存图，独立制作对应视向的部件与裁片。

| 道具 | 原画 | 修订视向 | 原生站走 |
| --- | --- | --- | --- |
| 281 青云护目飞行帽 | [原创皮革帽](../../items/hats/cloud-masquerade-g/281-jade-goggle-aviator-cap.png) | [北向后片](281/view-n.png) | [三位角色的四向叠放](281/native-contact.png) |
| 3622 米雪灵鼠绒帽 | [原创绒鼠帽](../../native-client-ui/cap-extra-v1/painted-cells/class-264.png) | [北向绒面](3622/view-n.png) · [南向面口及铃铛](3622/view-s.png) | [三位角色的四向叠放](3622/native-contact.png) |

4 条原生站走路径、96 个非空帧。保持原有挂点、帧窗、颜色编码、复帧和镜像。用林冲、关羽、赵云完成帽发接触和 Alpha 32／128 面部覆盖对比。隔离试装、读回、重复应用及恢复通过。实装清单使用独立备份目录，实际客户端佩戴、切换和动画节拍待走查。 [原生安装清单](festival-caps-refined-loose-transaction-v1/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 校验导出。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-direction-refinement-v1/prepare.py --check --fixture
```
