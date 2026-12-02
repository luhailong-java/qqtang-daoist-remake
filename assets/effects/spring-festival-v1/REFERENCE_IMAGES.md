# 春节对局特效逐图参考

本批使用内置图像工具分别生成两张透明母图。以下参考图已打开并传入对应生成。每张导出保留完整方画布，等比缩至 256×256，滤除低于 4 的 Alpha 噪点。实际输入、完整提示词、工具返回和母图哈希均保存在同目录。

## 朱砂云焰

成图 `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-v1/burst.png`，直接母图 `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-v1/burst-master-v1.png`。取朱砂外缘与杏金中心，用于对局中的危险格爆开。 [生成输入](burst-submission-v1.json) · [母图生成记录](burst-master-v1.png.generation.json)

- `E:/work/qqtang-daoist-remake/assets/effects/flames/flame10/00.png` 供参考项目现有云焰在小尺寸的轮廓、中心可读性和软云形。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` 供参考原创春节灯笼的朱砂、杏金与如意云线。

## 青玉护体环

成图 `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-v1/held-shield.png`，直接母图 `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-v1/held-shield-master-v1.png`。人物在透明孔内可见，四枚暖金云结贴在环壁。以输出中心为原点，半径 72 像素内的 Alpha 全为 0。 [生成输入](held-shield-submission-v1.json) · [母图生成记录](held-shield-master-v1.png.generation.json)

- `E:/work/qqtang-daoist-remake/assets/effects/states/protection-bubble/02.png` 供参考项目现有护体图的圆形构图、内孔留空与角色叠层关系。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/court-props/ward-stone.png` 供参考春节镇坛石的玉色材质和暖金如意云纹。

## 尺寸预览

拼图 `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-v1/scale-preview.png` 包含上面两张导出图，以 40、64、84 像素分别置于浅、深两种底色。浅底从 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/arena/master-v1.png` 的道场中央裁取，用于检查浅地面上的轮廓。深底使用固定深玉色。 [尺寸证据与 SHA](manifest.json)
