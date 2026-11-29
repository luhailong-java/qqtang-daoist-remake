# 桃玉小团灵原生表情候选

2026-11-16。normal024–047已完成24份原生资源、83个原位置、69种独立自有原生RGBA类。对应三张真实相位母图，所有原始图与完整69份RGBA分格保留。转换器没有调用图像模型、安装客户端或修改其他批次。

[机器记录](NATIVE_EMOTION_PINK_20261116.json) · [清单](../assets/native-client-ui/emotion-pink-v1/manifest.json) · [024–035全部原位](../assets/native-client-ui/emotion-pink-v1/contact-native-light-dark-1.png) · [036–047全部原位](../assets/native-client-ui/emotion-pink-v1/contact-native-light-dark-2.png)

每个原编号的相位共用一个缩放及位置，在原始raw-offset窗口中登记。83位的原尺寸、偏移、模式、顺序与14个重复位置保留；只因原RGBA完全相同才复用。原非像素字节逐段一致，不使用原RGB／Alpha蒙皮，不以静态脸填缺位。

实际母图尺寸及3像素透明沟槽逐项检查，Alpha≥8的所有组件均保留，未只取最大连通块。原生窗口裁切的可见Alpha≥8为0，Alpha1–7尾部裁切数在注册审计明列；低透明尾部也保留于原母图与完整分格。名义格线有侵入时的原值、阈值与显式归属切线分别记录，不把请求留白不足隐藏为通过。

[母图格边及原始警告](../assets/native-client-ui/emotion-pink-v1/master-grid-audit.json) · [注册与尾部裁切](../assets/native-client-ui/emotion-pink-v1/registration-audit.json)

请求24像素留白的不足项：

- `requested-24px-cell-margin-not-achieved`：P027／`assets/native-client-ui/emotion-pink-v1/painted-cells/P027.png`，实值23px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P032／`assets/native-client-ui/emotion-pink-v1/painted-cells/P032.png`，实值13px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P049／`assets/native-client-ui/emotion-pink-v1/painted-cells/P049.png`，实值13px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P050／`assets/native-client-ui/emotion-pink-v1/painted-cells/P050.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P051／`assets/native-client-ui/emotion-pink-v1/painted-cells/P051.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P052／`assets/native-client-ui/emotion-pink-v1/painted-cells/P052.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P053／`assets/native-client-ui/emotion-pink-v1/painted-cells/P053.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P054／`assets/native-client-ui/emotion-pink-v1/painted-cells/P054.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P055／`assets/native-client-ui/emotion-pink-v1/painted-cells/P055.png`，实值11px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P056／`assets/native-client-ui/emotion-pink-v1/painted-cells/P056.png`，实值10px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P057／`assets/native-client-ui/emotion-pink-v1/painted-cells/P057.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P058／`assets/native-client-ui/emotion-pink-v1/painted-cells/P058.png`，实值18px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P060／`assets/native-client-ui/emotion-pink-v1/painted-cells/P060.png`，实值19px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P061／`assets/native-client-ui/emotion-pink-v1/painted-cells/P061.png`，实值17px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P062／`assets/native-client-ui/emotion-pink-v1/painted-cells/P062.png`，实值12px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P063／`assets/native-client-ui/emotion-pink-v1/painted-cells/P063.png`，实值11px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P064／`assets/native-client-ui/emotion-pink-v1/painted-cells/P064.png`，实值15px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P065／`assets/native-client-ui/emotion-pink-v1/painted-cells/P065.png`，实值15px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P066／`assets/native-client-ui/emotion-pink-v1/painted-cells/P066.png`，实值15px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P067／`assets/native-client-ui/emotion-pink-v1/painted-cells/P067.png`，实值15px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P068／`assets/native-client-ui/emotion-pink-v1/painted-cells/P068.png`，实值15px，请求阈值24px，完整主体最低门槛4px。
- `requested-24px-cell-margin-not-achieved`：P069／`assets/native-client-ui/emotion-pink-v1/painted-cells/P069.png`，实值13px，请求阈值24px，完整主体最低门槛4px。

源046的旧“红帽／绿帽”标签按放大图更正为红绿变色火眼；032线形细臂及045具体手指名称没有运行语义证明。新画面含眼口、亲吻心、泪、叹息白气、细臂／手势等变化，仍待用户逐图确认；技术格边和注册不能替代人审。

静态可见的待确认项：027原位1／5的两种左视差距，以及037原位0／1的左右挤脸偏移，在新稿原生1倍下较弱；这些没有数值通过阈值，未因为69份RGBA哈希不同而记为语义验收通过。

原时序、FPS、循环、挂点和运行分支均未知，未新增帧率声明。member及其他表情族另做，全部UI、整款美术、手游与用户视觉验收继续保持false。

重放：使用带Pillow的Python运行 `python -B scripts/build-native-emotion-pink.py --check`，不写文件。
