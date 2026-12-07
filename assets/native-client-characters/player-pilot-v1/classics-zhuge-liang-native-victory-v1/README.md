# 诸葛亮原生胜利衣层

原生选角中的诸葛亮使用 Role20 的水龙槽位。胜利槽开启值为 `12004`，普通衣层加载 `object/cloth/cloth12001_win.img`。固定包中的 109 份编号 INI 和 2 份编号 CFG 仅登记 Role20 为这条路径的默认使用者。 [衣层路由](routing-evidence.json) · [角色选取记录](../../../../docs/NATIVE_CLASSICS_PORTRAITS_20261129.md)

正面胜利用三张项目原创画稿，保留白羽扇、纶巾、玉绢和朱腰带。动作从收扇微笑开始，举扇见礼，两帧腾起后再次举扇，最后收势。12 个原生位置保留 11 种编码画面，第 1、2 帧保持原有复帧。第 5、6 帧相对普通脚底分别抬高 7 和 3 像素。 [原生尺寸两倍预览](preview.png)

| 帧号 | 原画与用途 |
| --- | --- |
| [0](frames/frame-00.png)、[1](frames/frame-01.png)、[2](frames/frame-02.png)、[4](frames/frame-04.png)、[7](frames/frame-07.png) | 以收扇画建立起始姿势、蓄力和落地姿势。 [原图](../../../characters/classics-zhuge-liang-result-motion-v1/victory-gather.png) |
| [3](frames/frame-03.png)、[5](frames/frame-05.png)、[6](frames/frame-06.png)、[8](frames/frame-08.png)、[9](frames/frame-09.png) | 以举扇画见礼，保留同一姿势在原生两帧起落和再次举扇的位置。 [原图](../../../characters/classics-zhuge-liang-result-motion-v1/victory-salute.png) |
| [10](frames/frame-10.png)、[11](frames/frame-11.png) | 以收势画恢复从容站立。 [原图](../../../characters/classics-zhuge-liang-result-motion-v1/victory-settle.png) |

逐帧重采样使用原画 256 像素方画布，以 86 或 87 像素缩放，依原生衣层窗口落位。DIMG 保留 100×100 声明画布、帧窗、偏移、像素模式与所有非像素字节。原图的实际生成参考、提示和回执可从各帧追溯。 [原画逐图参考](../../../characters/classics-zhuge-liang-result-motion-v1/REFERENCE_IMAGES.md) · [帧位清单](verified-overlay/manifest.json)

固定包与 12 月 7 日已验证原生装配基线的隔离复制件均通过试装、读回、重复安装及字节级恢复。灰阶伴随动作的选用条件、正式速度和实机目验待核。 [固定包试装](stock-overlay/fixture-receipt.json) · [已装配基线试装](verified-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-victory-v1/prepare.py --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-victory-v1/prepare.py --check --fixture --base-data .artifacts/online-art-20261206/native-result-post-sun-zhao-base
```
