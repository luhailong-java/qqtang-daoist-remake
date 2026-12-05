# 赵云结算过渡姿态

沿用本项目原创道家 Q 版赵云。角色正面站立，右手持枪，枪显示在画面左侧。胜利过渡帧把空手一侧的拳头从脸侧往胸前收，落败过渡帧补下垂至闭合之间的眼睑。两个动作都与各自已有的起、收帧衔接。

| 文件 | 内容 |
| --- | --- |
| [victory-mid.png](victory-mid.png) | 256 × 256 RGBA，插在原胜利第 01 与 02 张之间 |
| [defeat-mid.png](defeat-mid.png) | 256 × 256 RGBA，插在原落败第 01 与 02 张之间 |
| [result-transitions-atlas.png](result-transitions-atlas.png) | 512 × 256 RGBA，左胜右败，各 256 × 256 |
| [胜利三相](victory-preview.apng) · [落败三相](defeat-preview.apng) | 沿用两张旧端帧，插入对应新帧并循环播放 |
| [三相对照](result-transition-contact.png) | 两行动作从旧起势经新中相到旧收势，共用靴底标线 |
| [master-v1.png](master-v1.png) · [逐图参考](REFERENCE_IMAGES.md) · [清单](manifest.json) | 原始透明母图、工具证据和导出配准 |

双靴沿用旧帧的脚底锚点，左上原点像素坐标为 `(128, 224)`，左下原点归一化锚点为 `(0.5, 0.125)`。导出器核对两只靴子的接地位置与旧帧的偏差均不超过 2 像素。两段预览的三帧分别停留 190、130、320 毫秒，供离线目验。

在项目根目录使用含 Pillow 的 Python 运行 `python -B assets/characters/classics-zhao-yun-result-transitions-v1/prepare.py --check`。该命令核对 AI 工具提交对象及参考哈希、透明通道、靴底、图集复拼，以及两段 APNG 的逐帧像素和时长。该批已做离线目查，待用户目验。
