# 石闸破碎触发序列

`field15_8` 的地图层含 16 个 `17021` 石闸放置。固定登记的 `imageID` 为 `17021`，`LifeTime` 为 `3`，同编号触发槽为 `object/mapElem/common/elem21_trigger.img`。

四帧依次表现完整石闸、开裂板面、塌陷板面及飞散碎片。首帧与项目原创站姿逐像素一致，中间两帧沿用配套原创状态，末帧为同材质手绘碎片。四帧保持固定画布、逐帧画窗、挂点和全部非像素字节。 [对齐预览](native-contact.png) · [逐帧证据](art-evidence.json) · [四帧原生包](elem21_trigger.img)

固定源包的隔离副本已通过预检、应用、重复应用、解包和还原。原生对局中的触发条件与时序待实机确认。 [安装清单](manifest.json) · [源包约定](source-contract.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/maps/spring-native-placed-trigger-art-v1/prepare.py --check --fixture
```
