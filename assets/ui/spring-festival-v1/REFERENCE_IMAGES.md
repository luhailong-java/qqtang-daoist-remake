# 春节版逐图参考

两张母图分别生成。下列项目内参考图已打开并作为对应生成的图像输入。装饰切片沿用母图的参考链。参考均为单图。

## 云灯驿庭院母图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/courtyard/master-v1.png`。用于登录、页面背景和公告画面。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/references/spring-beast-ui-activity.png` 取春节的朱砂、暖金与装饰密度。原图 `F:/work/image/designs/spring-beast-ui-20261124/screens/01-activity-main.png`。
- `E:/work/qqtang-daoist-remake/assets/qqtang-world-v2.png` 取本项目前代画稿的云山层次和圆润笔触，另起庭院地形、视角和建筑摆位。

## 春节饰件母图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/master-v1.png`。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/references/spring-beast-ui-activity.png` 取朱砂、暖金和节庆饰件的手绘质感。原图 `F:/work/image/designs/spring-beast-ui-20261124/screens/01-activity-main.png`。
- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 取纸绢、玉绿和云纹的材质层级。原图 `F:/work/image/designs/team-ui-v2/team-ui-v2.png`。
- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/jade-title.png` 取同一套界面的暖金包边和玉石处理。

## 四件透明饰件

每件的直接像素输入为 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/master-v1.png`。四张图均继承上方母图逐条记录的实际参考。

| 成图绝对路径 | 导出位置与画面用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` | 母图左上，红灯笼用于登录门牌 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/paper-cut.png` | 母图右上，透空葫芦窗花用于桌面导航 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/knot.png` | 母图左下，朱砂如意结用于春节标识 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/plum-blossom.png` | 母图右下，梅花用于登录面板角饰 |

灯笼、窗花和如意结的母图单元留白小于原设的 12%，切片范围内保持原像素。裁切坐标、透明度和参考哈希见[图像清单](manifest.json)。原生 800×600 登录图有[单独的参考和回读记录](../../../docs/NATIVE_SPRING_FESTIVAL_ENTRY.md)。

## 春灯道场对局地面

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/arena/master-v1.png`，按 17×13 对局画布贴合。石坛和回廊均为地表画面，游戏另行绘制石障和箱子。 [生成输入与参考记录](arena/request-v1.json)

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/references/world-map-original.png` 取环境色和圆润手绘笔触。原图 `F:/work/image/designs/world-map-original-20260925/world-map-original.png`。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/courtyard/master-v1.png` 取自己设计的云灯驿石坛、暖灰石块、浅金云纹与朱砂节庆点缀，并改画为正俯视场地。
