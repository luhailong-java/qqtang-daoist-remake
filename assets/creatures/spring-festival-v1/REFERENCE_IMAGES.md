# 春灯道场小怪与首领逐图参考

两张母图来自各自独立的内置图像工具调用，参考图在生成前实际打开并传入。恢复时按原始生成事件核对附件 SHA-256，磁盘母图和工具回传图逐字节一致。两个运行导出均为 384×384 透明 PNG，完整保留 Alpha≥4 的轮廓，等比缩小并统一放到脚底 y=361。32、48、64、96 像素在深浅两种底色上均已目视检查。 [大小预览](scale-preview.png) · [图片清单](manifest.json)

## 团子灯灵

原图 `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/normal/master-v1.png`。运行图 `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/normal.png` 由该母图切去外侧空白后等比转换。用于春灯道场冒险的普通怪站姿。 [实际提交](normal/submission-v1.json) · [实际返回](normal/result-v1.json)

- `E:/work/qqtang-daoist-remake/assets/maps/exploration/creatures/30000-master-v1.png` 用于自有小怪的亲和比例、表情与干净边缘。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` 用于自有春节朱砂灯芯、暖金云纹与玉珠材质。

## 盘龙铜灯兽

原图 `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/boss/master-v1.png`。运行图 `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/boss.png` 由该母图切去外侧空白后等比转换。用于春灯道场冒险的首领站姿。 [实际提交](boss/submission-v1.json) · [实际返回](boss/result-v1.json)

- `E:/work/qqtang-daoist-remake/assets/maps/exploration/creatures/boss-extension/30006-master-v1.png` 用于自有大型怪物的道家 Q 版比例、玉金与木铜材质分层。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` 用于节庆暖红色与灯腹丝绢折痕。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/court-props/ward-stone.png` 用于本项目道场障碍的深玉、金线及压纹。

## 尺寸预览

`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/scale-preview.png` 左边是团子灯灵，右边是盘龙铜灯兽，两边直接使用上面列出的运行 PNG 拼合。图像导出和预览可运行 `python assets/creatures/spring-festival-v1/prepare.py --check` 逐字节复验。新造型与动作全态仍待用户验收。
