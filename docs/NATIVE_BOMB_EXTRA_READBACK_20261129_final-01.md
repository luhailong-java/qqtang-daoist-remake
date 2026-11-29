# 271件泡泡库存静帧独立回读（最终01）

冻结manifest SHA：`2d6da74903a9f8a9963b77a0b2137a0eeef674ea02e5abb1c52479555a2f3e88`。
固定QQTang-Local样本bomb295路径，旧24件不改，本批271路径/271非空单帧/271独立完整RGBA；233 mode3与38 mode8，全部loose。源完整不透明5件按实际内容处理，不强行认定透明。
直接struct/Pillow独立解码、编码、完整格仿射重放、原非pixel字节/原尺寸/mode/raw offset核验通过；所有本批native SHA均不同于来源。没有执行原程序、源PYC或GUI。
Alpha≥8重采样裁切0；Alpha1–7尾部裁切32083。原始母图、271完整RGBA矩形、24px实际Alpha0 padding与全母图重拼都保留；raw余量/走廊WARN 638未重标为通过。
本批12张真实返回母图/12次成功返回；已记录失败工具提交2次，已知工具提交共14次。失败模型端计数未知，总模型生成数为null。全上游132份生成记录(含旧24排除证据)中108份未披露调用数，全上游调用总数也是null，不能计作本批新调用。
12张原生明暗接触表(各含1x/2x)已逐页实际打开；81–87的1至7星精确，中空235/236/246/261/302保持开孔。独立证据图核验5511文件。
下列仅为静态可集成候选；用户视觉认可、客户端运行、世界动作/时序/挂点、整款美术完成仍全部false。

- 独立JSON：`E:\work\qqtang-daoist-remake\docs\NATIVE_BOMB_EXTRA_READBACK_20261129_final-01.json`
- 原生接触表查看绑定：`E:\work\qqtang-daoist-remake\assets\native-client-ui\bomb-extra-v1\native-contact-review-20261129-final-01.json`
- 逐图参考清单：`E:\work\qqtang-daoist-remake\assets\native-client-ui\bomb-extra-v1\REFERENCE_IMAGES.md`
- 逐图参考JSON：`E:\work\qqtang-daoist-remake\assets\native-client-ui\bomb-extra-v1\reference-inputs.json`
- 参考交付绑定：`E:\work\qqtang-daoist-remake\assets\native-client-ui\bomb-extra-v1\delivery-reference-list.json`

## 已披露的轻微提示偏差

- bomb23：三枚主雪花，提示写四枚；decorative-count-only; nonblocking。
- bomb121：三枚金星而非提示的两点金光；decorative-count-only; nonblocking。
- bomb144：下半星砂采用白金花形/星点组合；decorative-shape-only; nonblocking。
- bomb209：四颗金白小星，提示三颗；decorative-count-only; nonblocking。
- bomb247：鞋头右向且略朝下，提示为右上；完整鞋与右向语义保留；inventory-pose-tilt-only; nonblocking。
- bomb259：主深绿星三枚与主绿叶两片，提示五星三叶；另有白色星芒高光；decorative-count-only; nonblocking。
- bomb339：主花瓣五片，提示六片；decorative-count-only; nonblocking。
- bomb349：主白玉星光三枚，提示四点；decorative-count-only; nonblocking。

这些偏差没有被写为“完全匹配提示词”，也没有获得用户视觉通过。01初版技术冻结及其manifest/转换脚本/README快照保留在audit-history，最终01增加成功/失败工具提交区分，图片像素未变化。

