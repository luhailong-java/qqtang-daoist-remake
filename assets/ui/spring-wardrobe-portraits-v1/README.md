# 衣坊全身试穿画稿

独立版衣坊和角色资料使用同一套角色与搭配对应关系。玉青原色沿用现有正面站姿，暖霞映衣采用朱绢、暖金与梅纹，月下清辉采用靛绢、银边与云纹。八张试穿画稿均为 512 × 512 RGBA，按各角色原本的画面比例配准至共同脚线。搭配沿用浏览器本地偏好。 [正面轮廓和深浅底预览](contact.png) · [逐图尺寸、来源与裁切](manifest.json)

| 角色 | 实际暖霞图与用途 | 实际月辉图与用途 |
| --- | --- | --- |
| 关羽 | [guan-yu/sunset.png](guan-yu/sunset.png)，朱金战袍和梅纹下摆，保留长须和青龙偃月刀 | [guan-yu/moon.png](guan-yu/moon.png)，银纹蓝袍和云纹腰扣 |
| 林冲 | [lin-chong/sunset.png](lin-chong/sunset.png)，朱色武袍和梅枝，保留乌冠与红缨枪 | [lin-chong/moon.png](lin-chong/moon.png)，靛青武袍与银纹护肩 |
| 孙悟空 | [sun-wukong/sunset.png](sun-wukong/sunset.png)，梅纹肩衣和虎纹裙，保留金箍与棒 | [sun-wukong/moon.png](sun-wukong/moon.png)，月纹短披与青玉系带 |
| 赵云 | [zhao-yun/sunset.png](zhao-yun/sunset.png)，朱色披风和暖金甲裙，保留银盔与白缨 | [zhao-yun/moon.png](zhao-yun/moon.png)，银甲、靛青披风和飞鹤纹 |

实际调用使用内置 ImageGen，宿主未披露型号和画质。第一张母图实传指定邮件图、组队图及关羽和林冲的现有站姿。第二张实传这两张界面、孙悟空和赵云的站姿以及同批第一张成图。每份回执均列出实际提交路径、用途和 SHA-256。 [关羽、林冲母图与参考](guardians-master.png.generation.json) · [孙悟空、赵云母图与参考](champions-master.png.generation.json)

选择和试穿卡片使用原创道袍及妆镜图标。入场和对局动作沿用角色已有对局画稿。 [试穿按钮图标与实参](../spring-wardrobe-tryon-states-v1/README.md)

`python -B assets/ui/spring-wardrobe-portraits-v1/prepare.py --check` 可重复验算八张导出和审图拼图。
