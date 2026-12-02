# 春节设置滑轨与玉钮的实际参考

内置图像工具生成了透明三件套母图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/master-v1.png`。母图从上到下是音量轨道、葫芦玉钮、退出房间按钮，三件共用同一组实际附图。生成前分别打开下表的三张本项目参考，三张均随图像请求传入。 [实际请求与提示词](submission-v1.json) · [生成记录及哈希](master-v1.png.generation.json)

| 实际传入的参考图绝对路径 | 对母图的用途 | 对音量轨道 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/track.png` 的用途 | 对葫芦玉钮 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/thumb.png` 的用途 |
| --- | --- | --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` | 固定已有春节控件的玉色、金缘和柔和手绘光。 | 取深玉槽、金属唇边和云头的明暗关系。 | 取玉质色、金色外圈和圆边倒角。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/silk-secondary.png` | 约束部件的均衡端部与短云纹。 | 用于首尾镜像云纹的比例与线条。 | 用于小尺寸轮廓的边缘厚度和装饰密度。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v5/dialog/panel.png` | 统一设置和退出确认框旁的纸绢、金绿装饰与暖色光。 | 校准深玉绿轨道在浅纸绢旁的分离度。 | 校准金框和玉葫芦图形在浅纸绢上的辨识度。 |

滑轨和玉钮的直接处理输入都是 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/master-v1.png`，分别裁取上段和中段。透明边缘清理后按比例缩放。导出为 384×39 和 112×112 的 RGBA，均包含全透明边缘与不透明像素。 [裁切及缩放规格](manifest.json)

小图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/settings-proofs.png` 是确定性尺寸验证。实际输入为 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/track.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/slider/thumb.png` 和 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-settings-v1/danger/button.png`，用于核对轨宽变化、玉钮覆盖和按钮字区。当前仅有文件及尺寸核验，用户画面验收待回执。
