# 春节比赛比分板逐图参考

透明母图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/scoreboard/master-v1.png` 将三块同系列牌面画在一张分行图集中。生成前已逐张打开以下三幅项目画稿，实际提交顺序见 [内置工具请求](submission-v1.json)。 [提示词](prompt-v1.txt) · [母图生成记录](master-v1.png.generation.json)

## 朱砂红队底板

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/scoreboard/team-red.png`，使用母图上排裁切。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/hud/pause-mark.png` 提供春节朱砂漆、薄暖金和材质明暗关系。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` 提供圆肩牌形的细边尺度和横牌中央留白。
- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 提供玉、绢、金三种材质的层级。该快照来自 `F:/work/image/designs/team-ui-v2/team-ui-v2.png`。

## 墨玉计时底板

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/scoreboard/timer.png`，使用母图中排裁切。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/hud/pause-mark.png` 提供两端小朱砂扣的红漆暖金关系。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` 提供墨玉哑光、低对比细纹和金边处理。
- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 提供暖金浮雕与玉底的层级。该快照来自 `F:/work/image/designs/team-ui-v2/team-ui-v2.png`。

## 青靛蓝队底板

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/scoreboard/team-blue.png`，使用母图下排裁切。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/hud/pause-mark.png` 提供红队联套的边缘金线、光泽和对比参照。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` 提供宁静的中央材质和装饰靠边的处理，底色画为独立青靛色。
- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 提供暖金与深底之间的层次。该快照来自 `F:/work/image/designs/team-ui-v2/team-ui-v2.png`。

## 切图与可读性

三图均为 768 × 160 的 RGBA PNG。切片保留所分配母图行中所有 Alpha ≥4 的像素，去掉微弱的透明区杂点，再等比缩放置于共用透明画布。源九切上、右、下、左值为 `26 108 26 108`，保留中间填充。建议在 96 × 34 至 144 × 46 像素的牌面中央放实时比分和计时，常用前景色为 `#fff3d5`。三档工程示意居中绘制的示例数字只出现在审阅图里。

拼图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/scoreboard/scoreboard-scale-preview.png` 从上至下使用本页三张成图。每列分别示意 96 × 34、116 × 38、144 × 46 九切。测量区覆盖牌面中央约 56% 宽与 46% 高，三种背景上的最低对比分别为 8.57:1、8.41:1 和 10.63:1。交付 PNG、拼图和测量记录通过重复导出字节检查。 [九切预览](scoreboard-scale-preview.png) · [文件和核验](manifest.json) · [导出脚本](prepare.py)
