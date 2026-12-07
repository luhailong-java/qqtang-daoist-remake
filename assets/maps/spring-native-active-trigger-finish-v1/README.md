# 水系机关和遮蔽物触发

四个原生触发槽共 21 帧，覆盖 31 张地图的 637 个放置点。

| 道具 | 原生读回帧 | 画面用途 |
| --- | --- | --- |
| 5020 水玉符 | [蓄力](5020/trigger-00.png) · [浪涌](5020/trigger-01.png) · [断裂](5020/trigger-02.png) · [消退](5020/trigger-03.png) | 青蓝玉符蓄起水眼，水浪冲高后裂开，最后化作暗青水汽。 |
| 16112 叠叶遮蔽物 | [耳尖](16112/trigger-00.png) · [叶身偏移](16112/trigger-01.png) · [回位](16112/trigger-02.png) · [再次偏移](16112/trigger-03.png) · [探出](16112/trigger-04.png) · [探头停留](16112/trigger-05.png) · [停留延续](16112/trigger-06.png) | 叶簇短摇，小兔灵从主叶后探出，叶簇继续遮住身体。 |
| 5010 水系石龛 | [常态](5010/trigger-00.png) · [铜缝亮起](5010/trigger-01.png) · [收暗](5010/trigger-02.png) · [第二次亮起](5010/trigger-03.png) · [余亮](5010/trigger-04.png) | 光从圆顶与龛身之间透出，保留深门洞、铜纹和底部水花。 |
| 15010 练习石龛 | [常态](15010/trigger-00.png) · [铜缝亮起](15010/trigger-01.png) · [收暗](15010/trigger-02.png) · [第二次亮起](15010/trigger-03.png) · [余亮](15010/trigger-04.png) | 经固定源站姿、固定源触发容器、已接入原创站姿逐字节比较后，复用 5010 的完整帧序列。 |

| 透明母稿 | 实际传入的项目原图 | 生成记录 |
| --- | --- | --- |
| [水玉符](water-burst-master.png) | [水玉符站姿](../water/pieces/5020-water-v1.png) | [水玉符记录](water-burst-master.png.generation.json) |
| [叠叶与兔灵](leaf-hide-master.png) | [叠叶站姿](../exploration/pieces/16112-exploration-v1.png) | [叠叶记录](leaf-hide-master.png.generation.json) |
| [石龛脉冲](water-hide-master.png) | [水系石龛站姿](../water/pieces/5010-water-v1.png) | [石龛记录](water-hide-master.png.generation.json) |

生成记录包含实际提示词、参考用途、源图与结果哈希、宿主目标配置。宿主管理实际模型及画质，工具未披露这两项。相同的重复帧沿用原生顺序。

[原生读回拼图](native-contact.png) · [逐帧与注册证据](art-evidence.json) · [安装夹具回执](active-trigger-fixture-v1/fixture-receipt.json)

固定客户端归档中，水玉符注册含 `canDoSpecial=8`，叠叶和两件石龛含 `canHide=1`。四件均校验相同注册图号、地图放置和同编号触发资源。安装夹具通过预检、读回、重复安装和按哈希还原。帧窗边界最大差 1 像素，覆盖像素量最大差 10.323%。触发时机由实机验证确认。
