# 春节结算徽章逐图参考

## 三徽章母图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/master-v1.png` 为一次内置生成的横向透明图集。以下三张实际打开并附加为图像输入。

- `E:/work/qqtang-daoist-remake/assets/ui/results/result-crests-v1.png` 提供项目前版结算图的手绘工艺及小尺寸读感。该图集为单次成图，内部从左到右为金葫芦、双葫芦、青玉葫芦三枚，分别对应其切片 `E:/work/qqtang-daoist-remake/assets/ui/results/victory.png`、`E:/work/qqtang-daoist-remake/assets/ui/results/draw.png`、`E:/work/qqtang-daoist-remake/assets/ui/results/defeat.png`。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` 提供朱砂灯绢和暖金箔。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/silk-secondary.png` 提供米色纸绢和浅棕金边。

## 结算切片

三张切片均以 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/master-v1.png` 为直接像素输入，分别裁左、中、右，继承上述三张母图参考。切片尺寸均为 512×512，预乘透明度等比缩放。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/victory.png` 为三尖冠形金灯，实出朱砂底、暖金和玉扣。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/draw.png` 为圆形浅玉与米绢双云环。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/defeat.png` 为低宽朱砂暖炉、青芽和梅花，强调再试一次。

检验图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/preview.png` 直接使用上述三张切片展示在米色与深玉绿上，缩至 100 像素及 64 像素检查轮廓和主要图案。胜、平、负标签由页面实时排版。

[清单及校验值](manifest.json) · [生成提示词](prompt-v1.txt)

运行 `python assets/ui/spring-festival-v2/results/prepare-results.py --check` 复验切片。项目内实机结算画面和用户视觉验收待确认。
