# fpack-extra-v1 原生库存候选冻结回检（2026-11-27）

140 条源资源、140 非空单帧、140 独立完整 RGBA 类；实际磁盘原生候选同为 140 条、140 帧、140 独立类。原导出清单与资源均保持冻结。本次未生成图片，六张原母图与两件修稿仍使用 2026-11-16 的历史生成记录。

## 固定结果

| 对象 | SHA-256 |
|---|---|
| 原 manifest.json | `c87fdbe9dffa7af6026cd67d5a3b3101bb1bfb470abb7b9327fcc6e0b6db0224` |
| 独立回读报告 | `a1fd37c40fc5de79401e7de471e2c442a60fd1e611d5e8452662a56e18b476bd` |
| 实际参考图清单 | `cd283e5e8d08a1e3aa68aa1fa638f1fc23a74381a0d12a434a1263e3c3389525` |

报告：[NATIVE_FPACK_EXTRA_READBACK_20261127.json](E:/work/qqtang-daoist-remake/docs/NATIVE_FPACK_EXTRA_READBACK_20261127.json)；参考图逐成图清单：[NATIVE_FPACK_EXTRA_REFERENCES_20261127.json](E:/work/qqtang-daoist-remake/docs/NATIVE_FPACK_EXTRA_REFERENCES_20261127.json)。

只读 `scripts/build-native-fpack-extra.py --check` 通过。另由 `scripts/verify-native-fpack-extra-readback.py` 直接读取固定 ZIP 与磁盘原生文件，使用独立 struct/Pillow 解码，未导入项目转换器或 codec：

- 140 个原生文件的尺寸、mode、offset、DIMG 结构与所有非 pixel 字节均和各自原源一致；源 mode3=130、mode8=10。
- 140 个磁盘 DIMG 解码均逐 RGBA 等于各自 decoded PNG；源与新图各 140 个完整尺寸＋RGBA 类，无独立类合并。
- 138 格保留各自原 v1 母图完整矩形 RGBA，只有 fpack155 / fpack156 采用实际图像编辑产生的双件修稿。
- 每格只加 24px 真 Alpha0 padding，原区域 RGBA 逐字节相同。560 个选中格边界带均不含 Alpha≥8，内部走廊为 3px。
- 1,185 个证据链中的文件 SHA 引用通过。原 188 条 raw 留白／沟槽 WARN、未选原连接雾和 Alpha1..7 数据完整保留。
- Alpha≥8 裁切为 0；重采样后低 Alpha1..7 尾裁切 56,668 像素逐项有记录。未键色、蒙版、删组件、取最大连通域或抬阈值。

## 实际视觉回看

六张 `contact-native-light-dark-01..06.png` 均已于 2026-11-27 实际打开查看，逐表含浅底／深底、native1x／2x。155 云卷双翼和 156 粉凤双翼独立完整；在接触表尺度未见明显跨件或缺翼。部分长标签拥挤，作为原接触表展示限制保留。此回看不代替用户视觉验收。

## 参考图（按交付接触表）

每张接触表来自已冻结原生候选，没有新增模型调用。以下列出其成图所用真实母图调用的实际图像输入；参考拼图所含每张原图的绝对路径、SHA 和原生资源绑定逐项见“实际参考图清单”。

### contact-native-light-dark-01.png

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-01-v1.png`（真实调用 `fpack-01`）。

- `E:\work\qqtang-daoist-remake\references\image\01-mail-event.png` — 已用项目邮件界面的层级、颜色、温润手绘材质。
- `E:\work\qqtang-daoist-remake\references\image\team-ui-v2.png` — 已用项目组队界面的玉绿、暖金、象牙白配色与面板质感。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-01.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 24 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

### contact-native-light-dark-02.png

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-02-v1.png`（真实调用 `fpack-02`）。

- `E:\work\qqtang-daoist-remake\references\image\01-mail-event.png` — 已用项目邮件界面的层级、颜色、温润手绘材质。
- `E:\work\qqtang-daoist-remake\references\image\team-ui-v2.png` — 已用项目组队界面的玉绿、暖金、象牙白配色与面板质感。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-02.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 24 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

### contact-native-light-dark-03.png

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-03-v1.png`（真实调用 `fpack-03`）。

- `E:\work\qqtang-daoist-remake\references\image\01-mail-event.png` — 已用项目邮件界面的层级、颜色、温润手绘材质。
- `E:\work\qqtang-daoist-remake\references\image\team-ui-v2.png` — 已用项目组队界面的玉绿、暖金、象牙白配色与面板质感。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-03.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 24 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

### contact-native-light-dark-04.png

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-04-v1.png`（真实调用 `fpack-04`）。

- `E:\work\qqtang-daoist-remake\references\image\01-mail-event.png` — 已用项目邮件界面的层级、颜色、温润手绘材质。
- `E:\work\qqtang-daoist-remake\references\image\team-ui-v2.png` — 已用项目组队界面的玉绿、暖金、象牙白配色与面板质感。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-04.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 24 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

### contact-native-light-dark-05.png

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-05-v1.png`（真实调用 `fpack-05`）。

- `E:\work\qqtang-daoist-remake\references\image\01-mail-event.png` — 已用项目邮件界面的层级、颜色、温润手绘材质。
- `E:\work\qqtang-daoist-remake\references\image\team-ui-v2.png` — 已用项目组队界面的玉绿、暖金、象牙白配色与面板质感。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-05.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 24 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack155-156-v1.png`（真实调用 `fpack155-156-alpha-fix`）。

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\fpack155-156-original-linked-crop.png` — 已有原创155/156完整RGBA裁片，作为两件修稿目标和造型配色参考。
  原图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-05-v1.png`；完整矩形裁片 `[512, 512, 1021, 768]`；上游原05的输入为项目邮件图、组队图及 source-contact-05，均列于参考清单。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-fpack155-156.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 2 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

### contact-native-light-dark-06.png

母图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\mother-fpack-06-v1.png`（真实调用 `fpack-06`）。

- `E:\work\qqtang-daoist-remake\references\image\01-mail-event.png` — 已用项目邮件界面的层级、颜色、温润手绘材质。
- `E:\work\qqtang-daoist-remake\references\image\team-ui-v2.png` — 已用项目组队界面的玉绿、暖金、象牙白配色与面板质感。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\fpack-extra-v1\source-contact-06.png` — 原物功能、数量、方向及大轮廓；不复制原像素或Alpha。
  所含原图共 20 张，完整绝对路径与逐图 SHA 列在参考清单该拼图的 `compositeMembers`。

## 状态界限

本批仅库存背饰图；与旧六件合计 146 条库存路径，不能计为世界动作、世界挂点或整款游戏完成。用户视觉验收、原时序与实际客户端运行均未验证。未操作实际 client、bundle、GUI、原 EXE/DLL/PYC、Git 或其他冻结批。

## 继续复查

```powershell
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/build-native-fpack-extra.py --check
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/verify-native-fpack-extra-readback.py
```
