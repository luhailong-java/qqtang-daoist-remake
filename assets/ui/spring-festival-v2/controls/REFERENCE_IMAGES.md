# 春节共享按钮的逐图参考和接入

## 玉绿主按钮母图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary/master-v1.png`。以下两张图均已打开并作为内置生图工具的图像输入。

- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/jade-primary.png` 提供深青玉、暖金和柔和手绘高光。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/master-v1.png` 提供春节朱砂、暖金和简化祥云。

## 米绢次按钮母图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/silk-secondary/master-v1.png`。以下两张图均已打开并作为内置生图工具的图像输入。

- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/parchment-secondary.png` 提供暖米绢纸、纤维和柔和高光。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/master-v1.png` 提供梅花朱砂、棕金和春节装饰比例。

春节饰件参考是一张一次成图的 2×2 图集，包含左上朱砂灯笼、右上葫芦剪纸、左下中国结、右下梅花。对应的独立切片依次为 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/paper-cut.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/knot.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/plum-blossom.png`。本批实际附加的是完整图集。

## 透明切片及九切检验图

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` 直接使用同目录 `jade-primary/master-v1.png` 裁切，沿用玉绿母图的两条参考。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/silk-secondary.png` 直接使用同目录 `silk-secondary/master-v1.png` 裁切，沿用米绢母图的两条参考。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/nine-slice-proof.png` 使用前两项绝对路径对应的透明纹理制作两档尺寸，附示例标签供检验留白。

切片保留透明边缘，清理裁切框内 Alpha 值为 1 的近透明杂点，然后按预乘透明度等比缩至 112 像素高。源坐标、生成记录、颜色、哈希和九切对比值见 [交付清单](manifest.json)。

## 控件用法

| 纹理 | 用途 | 标签色 | 源尺寸 | 两个检验尺寸的最低标签对比 |
| --- | --- | --- | --- | --- |
| 玉绿 | 确认、进入、开始对局 | `#fff2cf` | 542×112 | 7.05:1 |
| 米绢 | 取消、返回、关闭对话框 | `#253c30` | 556×112 | 8.37:1 |

两张图的九切源边距按上右下左均为 `16 78 16 78`，中央填充拉伸。44 像素高按上下 6、左右 31 像素渲染，56 像素高按上下 8、左右 39 像素渲染。验证档为 150×44 和 280×56。按钮文案由界面实时排版，端盖之外的中央区域留给文字。

状态可共用此纹理。悬停提高底图亮度，按下减淡高光并下移一像素，键盘焦点用轮廓标记，禁用保留可辨的标签。对比检验基于正常状态，应用内动效和视觉仍待验收。

用 `python assets/ui/spring-festival-v2/controls/prepare-controls.py --check` 复验导出与检验图。
