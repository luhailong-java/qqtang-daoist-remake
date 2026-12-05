# 盘龙铜灯兽败退逐图参考

绘制前逐张打开以下三个同项目参考，按表中顺序直接作为 `image_gen.imagegen` 的参考输入。一张透明 2 × 2 母图同时绘制四相。本次直接用原 PNG，没有使用参考拼图。

| 编号 | 实际使用的参考图绝对路径 | 用途 |
| --- | --- | --- |
| S | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/boss.png` | 铜灯兽站姿，锁定视向、体量、云纹、朱砂绢腹、灯钮和地面线。 |
| H1 | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-hit-v1/hit-01.png` | 低伏受击，借鉴爪如何撑地、龙面如何压低以及绢腹前部如何遮挡。 |
| H2 | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-hit-v1/hit-02.png` | 后坐受击，借鉴末击抬近爪、瞬间睁眼与原铜尾位置。 |
| M | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-defeat-v1/master-v1.png` | 归档的原工具透明四格，离线切片的直接输入。 |
| F1 | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-defeat-v1/defeat-01.png` | 后坐帧，供图集与预览。 |
| F2 | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-defeat-v1/defeat-02.png` | 屈爪低伏帧，供图集与预览。 |
| F3 | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-defeat-v1/defeat-03.png` | 闭眼落定帧，供图集与预览。 |
| F4 | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-boss-defeat-v1/defeat-04.png` | 熄光伏地帧，供图集与预览。 |

| 产物 | 真正使用的输入及作用 |
| --- | --- |
| [master-v1.png](master-v1.png) | S、H1、H2 都直接传入生成。S 锁定外形，H1 和 H2 对照重心和四爪。 |
| [defeat-01.png](defeat-01.png) | S、H1、H2 随母图直接提交，主用 S 的站姿和 H2 的抬近爪，从 M 左上格切出。 |
| [defeat-02.png](defeat-02.png) | S、H1、H2 随母图直接提交，主用 H1 的低伏支撑和 H2 的接续，从 M 右上格切出。 |
| [defeat-03.png](defeat-03.png) | S、H1、H2 随母图直接提交，主用 S 的绢腹和 H1 的低伏遮挡，从 M 左下格切出。 |
| [defeat-04.png](defeat-04.png) | S、H1、H2 随母图直接提交，主用 S 的灯钮与材质和 H1 的落地关系，从 M 右下格切出。 |
| [defeat-atlas.png](defeat-atlas.png) | F1、F2、F3、F4 按时序原尺寸拼接。 |
| [defeat-contact.png](defeat-contact.png) | S、F1、F2、F3、F4 排列作站姿和地面线对照。 |
| [defeat-preview.apng](defeat-preview.apng) | F1、F2、F3、F4 按时序播放一次。 |

原图保留在 `C:/Users/luyua/.codex/generated_images/01a2436a-09f3-7290-8796-3f88c207b554/exec-10cf74b1-e155-4c96-bff4-f440aa97ff38.png`，与归档母图同字节，SHA-256 `942eff3d24b80ae594961fc87259482293ab5668aed2a539015b9cdc4c32e2c7`。工具佐证包括 [原始提示词](prompt-v1.txt)、[提交对象](submission-v1.json)、[回执](result-v1.json) 和 [生成记录](master-v1.png.generation.json)。
