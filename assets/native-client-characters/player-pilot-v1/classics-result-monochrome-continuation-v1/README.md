# 五位角色的原生灰阶胜负动作

关羽、貂蝉、孙悟空、赵云和小乔的灰阶胜利、退场及失败动画共覆盖 15 条 `cloth*_m.img` 路径和 58 个有效帧位。每条路径取自对应的实装原创彩色衣装，沿用同版灰阶素材的帧窗、偏移及动作复用关系。深浅底色的 100 × 100 原生坐标预览展示了各动作的姿势与地面基准。 [动作逐帧对照](native-contact.png) · [彩色素材、五位角色配置和灰阶路由](art-evidence.json)

原生衣装解析器的 `0x80` 分支选择灰阶文件。小乔灰阶胜利的第 4 帧重复第 2 帧，沿用同版灰阶动画的复用关系。灰阶重采样保留原生帧头、像素模式和文件长度。貂蝉、孙悟空与小乔的 A8 和 A32 覆盖面积损失均低于 1.5%。关羽与赵云采用等比配准保留武器杆与持握动作，在较窄的灰阶窗内将全身和武器一起缩放，原生位置可容纳时保持原尺寸。实际客户端触发与组合叠放待实机验收。

| 核验基底 | 结果 |
| --- | --- |
| 固定原始封包 | [原始包安装清单](stock-overlay-v1/manifest.json) · [隔离试装、重复安装与还原回执](stock-overlay-v1/fixture-receipt.json) |
| 经读回的实际客户端包副本 | [当前包安装清单](results-monochrome-overlay-v1/manifest.json) · [隔离试装、重复安装与还原回执](results-monochrome-overlay-v1/fixture-receipt.json) |
| 指定客户端 | [15 条原生路径与 58 帧读回](installation-receipt.json) |

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-result-monochrome-continuation-v1/prepare.py --check
```

便携检查仅需仓库中列明的原创彩色 DIMG、原清单及本目录。持有固定来源包时，可附加 `--verify-source` 重建逐帧结果。持有相同的实际客户端包隔离副本时，附加 `--base-data <副本目录> --fixture` 验证安装与回退。
