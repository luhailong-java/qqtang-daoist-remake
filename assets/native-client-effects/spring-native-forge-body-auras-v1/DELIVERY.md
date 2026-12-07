# 衣饰工坊躯干特效

固定客户端的 `config/avatarforge.ini` 为躯干类别登记 401 个装备 ID，五种效果 `body1` 至 `body5` 各支持白、黑、蓝、红、绿、紫。`QQTSection.dll` 使用 `object/avatareffect/effect/%s_%s.eff` 选择这 30 份配方。每条轨道以 100 ms 帧间隔播放到 1200 ms，保留原配方的图层顺序、染色、透明度和控制参数。 [登记、路由与全部轨道](art-evidence.json)

| 原生资源 | 画面用途 | 实际使用项目原画 |
| --- | --- | --- |
| [145](magic0145.img) | 贴近腰侧的单弧扫光 | [糖泡落位展开帧](../../effects/spring-bubble-placement-pulse-v1/02-pulse.png) 的前后细风弧分别参与绕身的两段行程。 |
| [146](magic0146.img) | 前后两道独立风弧起伏 | [糖泡落位展开帧](../../effects/spring-bubble-placement-pulse-v1/02-pulse.png) 的两道画面裁开后错相升降。 |
| [147](magic0147.img) | 交叉扫过躯干的两道斜弧 | [糖泡落位展开帧](../../effects/spring-bubble-placement-pulse-v1/02-pulse.png) 的原有薄弧分别倾斜并错峰。 |
| [148](magic0148.img) | 两道斜弧外侧再加一圈横向卷光 | [糖泡落位展开帧](../../effects/spring-bubble-placement-pulse-v1/02-pulse.png) 的两道弧配合[双弧分离帧](../../effects/spring-bubble-placement-pulse-v1/03-release.png) 的两个尖端。 |
| [149](magic0149.img) | 三道弧线加随动光米，可受六色配方调制 | [糖泡落位展开帧](../../effects/spring-bubble-placement-pulse-v1/02-pulse.png)、[双弧分离帧](../../effects/spring-bubble-placement-pulse-v1/03-release.png) 和[天降泡接地提示](../../effects/spring-sky-bubble-landing-v1/01-cue.png) 中的两种独立光点。 |
| [150](magic0150.img) | `body5` 蓝、红、绿、紫使用的同位暗层 | 沿用 149 的原创绘制和逐像素透明层，以固定源每个透明档位的平均色校准暗度，保留配方原生 `-2` 参数。 |

保留原有黑色配方的调色和轨道标志。`body2`、`body3`、`body4` 的蓝色轮廓双层播放。紫色也使用双层，其中 `body2` 和 `body4` 的第二层为 50% 透明度。`body5` 的暗层与亮层在 12 帧均逐像素同位。 [六色深浅底预览](native-review.png) · [分层时间轴](timeline-preview.png)

隔离验证读回六条资源和 72 个原生非空帧位。帧头、带符号挂点、A5 分布以及 A8、A32 边界与可见面积逐帧一致。150 层还核对三个透明阈值下的平均色。预览按配方静态叠色，实际客户端混合与装备人物叠层待实机确认。 [逐图实际裁窗与帧路径](art-evidence.json) · [隔离安装回执](forge-body-fixture-v1/fixture-receipt.json)

执行 `python -B assets/native-client-effects/spring-native-forge-body-auras-v1/prepare.py --fixture --check` 可复验。
