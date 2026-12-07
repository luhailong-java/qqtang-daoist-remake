# 云绢羽护的原生四向头饰

云绢羽护（道具 3035）沿用项目原创白绢翼片、暖金爪扣和青玉坠。侧向显露靠近镜头的一翼，正背面合成两翼，六拍分别调整羽片的展开和回收。 [原创库存画稿](../../items/head-adornments/icons/3035-ivory-jade-angel-wings.png) · [画稿出处](../../items/head-adornments/icons/3035-ivory-jade-angel-wings.png.provenance.json)

登记的 `object/thadorn/thadorn78_stand.img` 与 `object/thadorn/thadorn78_walk.img` 各有 24 个非空位置，沿用原生同序列关系、帧窗、偏移、非像素字节、镜像和复用。关羽及赵云的原生图层合成中，48 组样本的面部交叠均未增加。两人的 Alpha 32 最大交叠从 113 像素降至 23 像素。实机遮挡和动画节拍待验收。 [四向合成预览](native-contact.png) · [逐帧交叠记录](render-evidence.json)

指定客户端的两条散装路径已装入原创羽片并通过逐帧读回。隔离客户端已通过预检、安装、字节读回、重复安装和原位恢复。 [可安装清单](cloud-silk-wings-loose-overlay-v1/manifest.json) · [隔离安装回执](cloud-silk-wings-loose-overlay-v1/fixture-receipt.json) · [指定客户端装配](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-cloud-silk-wings-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可以从固定归档重跑隔离安装。附加 `--verify-client <目录>` 可以只读核对原生头饰路径和角色层顺序。
