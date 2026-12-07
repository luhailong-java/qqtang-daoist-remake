# 铜轮小傀原生站立与行走

固定版探险 1612 关的 8 个普通实体 `NPCID=30037` 均使用 `ImageID=101`。只有 `player101.ini` 使用 `cloth18502`。本批替换确切存在的 `object/cloth/cloth18502_stand.img` 和 `object/cloth/cloth18502_walk.img`。固定版两个路径共用同一组图像，各声明 24 帧。 [原生放置、角色及逐帧偏移](art-evidence.json)

角色保留项目原设的铜齿轮头、青玉挂环、米白瓷面和左手小玉锤。东、北、南各有六张独立动作原画，西向沿用原资源的六对水平镜像。背面绘制玉绿机芯与铆钉，正面保留瓷面上的玉绿眼睛，脚步可见左右交替。侧向原生窗口为 82 × 66–68，正背向为 62–66 × 69–74。每帧保持原始脚底行和绘制偏移。

| 方位和原生帧位 | 六张透明图 |
| --- | --- |
| 东向 00–05 | [00](frames/00.png) · [01](frames/01.png) · [02](frames/02.png) · [03](frames/03.png) · [04](frames/04.png) · [05](frames/05.png) |
| 北向 06–11 | [06](frames/06.png) · [07](frames/07.png) · [08](frames/08.png) · [09](frames/09.png) · [10](frames/10.png) · [11](frames/11.png) |
| 西向 12–17 | [12](frames/12.png) · [13](frames/13.png) · [14](frames/14.png) · [15](frames/15.png) · [16](frames/16.png) · [17](frames/17.png) |
| 南向 18–23 | [18](frames/18.png) · [19](frames/19.png) · [20](frames/20.png) · [21](frames/21.png) · [22](frames/22.png) · [23](frames/23.png) |

- [东向母稿](e-master.png) · [背向母稿](n-master.png) · [正向母稿](s-master.png) 分别记录实际上传的 [原身份图](../../maps/exploration/creatures/30037-master-v1.png) 和同机械族脚步参考。[东向生成回执](e-master.png.generation.json) · [北向生成回执](n-master.png.generation.json) · [南向生成回执](s-master.png.generation.json)
- [原生尺寸总览](native-contact.png) 显示 24 张解码帧及原落脚位置。两档透明边界最大偏差 1 像素，覆盖面积偏差小于 12%。[裁切、帧窗及逐帧检测](art-evidence.json)
- [成品容器](copper-wheel-golem.img) 和 [隔离接入清单](copper-wheel-fixture-v1/manifest.json) 通过安装、重复安装、包内读回与还原。固定 DIMG 未声明帧毫秒，正式客户端内的播放和视觉验收待确认。 [夹具回执](copper-wheel-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-copper-wheel-golem-role101-v1/prepare.py --check --fixture
```
