# 春节房间邀约双态

两枚道家 Q 版春节小徽章用于现有房间邀约卡。翡翠底上的暖白门洞表示可加入，蓝墨底上的暖白飘旗表示对局刚结束。沿用本项目的小型描金八角牌。

| 素材 | 邀约状态 | 标签 |
| --- | --- | --- |
| [joinable.png](joinable.png) | `waiting` 且有可加入席位 | 可加入 |
| [finished.png](finished.png) | `finished` | 刚结束 |

两张图均为 128 × 128 RGBA，中心锚点 `(64,64)`，归一化为 `(0.5,0.5)`。状态文字继续由界面显示。建议显示范围为 16 至 32 像素。预览保留深玉、浅绢、灰度三种对照底色。

两个透明母图为内置生成，源文件和实际提交参数均随组保存。使用已安装 Pillow 的 Python 在项目根目录执行 `python -B assets/ui/spring-room-invitation-flags-v1/prepare.py --check`，可复验真实 alpha、像素尺寸、来源和导出字节。画面待用户目验。

[小尺寸预览](scale-preview.png) · [锚点和文件哈希](manifest.json) · [逐图参考](REFERENCE_IMAGES.md) · [可加入提示词](joinable-prompt-v1.txt) · [刚结束提示词](finished-prompt-v1.txt)
