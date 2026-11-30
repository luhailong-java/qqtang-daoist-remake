# 春节版原生通用关闭按钮

2026-11-30 已替换用户客户端下载目录中的通用关闭按钮。隔离副本通过安装、重复安装、两次回读和逐字节恢复。实际目录原生回读通过，Client.exe 保持原哈希。 [安装回执](native-client-installation-20261130-spring-dialog.json) · [隔离回执](native-ui-install-fixture-20261130-spring-dialog.json)

`object/ui/common/btn_close.img` 使用朱砂横牌、暖金窄边、小圆印和「关闭」文案。此次适配重新组合两张已经用真实参考图生成的本项目画稿。合成沿用旧自有版的四帧顺序与偏移。 [新版和旧版尺寸对照](../assets/native-client-ui/spring-festival-dialog-v1/contacts/phase-proof.png)

## 成图和实际参考

下列四张成图的直接画稿输入相同。每张均使用 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/scoreboard/team-red.png` 作为九切暖金边和朱砂底，以及 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/forms/close.png` 作为带米色交叉符号的圆印。中文标签使用 `C:/Windows/Fonts/msyhbd.ttc` 按 12 像素绘制。

| 成图绝对路径 | 编排 | 同相旧自有图的绝对路径，用以对照文案和占位 |
| --- | --- | --- |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-dialog-v1/decoded/btn_close-00.png` | 常态朱砂 | `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/object__ui__common__btn_close-00.png` |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-dialog-v1/decoded/btn_close-01.png` | 柔灰替代态 | `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/object__ui__common__btn_close-01.png` |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-dialog-v1/decoded/btn_close-02.png` | 悬停提亮 | `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/object__ui__common__btn_close-02.png` |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-dialog-v1/decoded/btn_close-03.png` | 按下压暗并下移一像素 | `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/object__ui__common__btn_close-03.png` |

原生资源成品 `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-dialog-v1/patch/object/ui/common/btn_close.img` 由表中四帧按索引写入。审阅拼图 `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-dialog-v1/contacts/phase-proof.png` 顶排为新四帧三倍像素采样，中排为旧自有四帧三倍采样，底排为新四帧原尺寸深底。上游生成所实际传递的图片绝对路径和用途已分别记录。 [比分牌参考](../assets/ui/spring-festival-v3/scoreboard/REFERENCE_IMAGES.md) · [圆印参考](../assets/ui/spring-festival-v3/forms/REFERENCE_IMAGES.md) · [逐帧输入与哈希](../assets/native-client-ui/spring-festival-dialog-v1/reference-inputs.json)

## 格式核验

原生绑定保留 44 × 30 声明画布、四个非空 BGRA 帧及各自偏移。四帧有 44 × 28、44 × 29、44 × 30、44 × 29 像素尺寸和 `[0,2]`、`[0,1]`、`[0,0]`、`[0,1]` 偏移。新旧的 152 字节非像素区域完全相同。独立 BGRA 读取、冻结解码器和绘制 RGBA 的四帧数据逐字节一致，透明范围均为 0–255。

运行 `python -B scripts/build-native-spring-festival-dialog-close.py --check` 可重放核查。候选静态回读通过，实际客户端控件状态仍待实机验收。 [候选清单](../assets/native-client-ui/spring-festival-dialog-v1/manifest.json) · [独立回读证据](../assets/native-client-ui/spring-festival-dialog-v1/readback.json) · [固定源格式合同](../assets/native-client-ui/spring-festival-dialog-v1/source-contract.json)
