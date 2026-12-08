# 包内 Model 100 奶玉小灵团

奶白主体、浅玉云卷和深色小眼为这条包内资源单独绘制。站姿在两段原生位置交替眨眼。移动在 13 × 15 停顿、15 × 13 下压、13 × 18 拉伸之间循环。保留源容器的偏移、RGB565/A32 和原生复帧关系，四方向共用的帧继续共用。两条原生资源共 48 个帧位、10 张独立画面。

| 项目参考 | 实际用途 |
| --- | --- |
| [绯云团灵伴卡](../../items/petcards/icons/28025-pink-cloud-swirl-pet-card.png) | 单个云卷、团状体和最小可见神态 |
| [云灯童原画预览](../../characters/motion-generated/transformations/avatar-45-cloud-lantern-spirit/qa/master-ivory.jpg) | 奶白、浅玉和深青的对比层级 |

[放大的站姿回读](stand/contact.png) · [放大的移动回读](walk/contact.png) · [双轨里的包内艺术契约](packed-lane-contract.json) · [隔离装配记录](fixture-receipt.json)

隔离套件读取固定 IDX/PKG 和冻结的松散白兔，向包尾追加两条小灵团图像。安装、重复执行及还原均通过。两条白兔文件、原包前缀和其余固定包目录项均按原字节核验。指定客户端的两条包内小灵团和两条散文件白兔也已分别读回。实际加载优先级和召唤触发待实机验证。 [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet100-cloud-seed-packed-v1/prepare.py --check
```
