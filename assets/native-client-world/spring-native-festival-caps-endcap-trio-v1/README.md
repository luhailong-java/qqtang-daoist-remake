# 寒铁机巧盔、玄甲救援盔和夜绅头套

[透明母图](master.png)分别绘制东向、北向、南向。西向沿用原生镜像。实际上传的风格参考和提示词在 [生成回执](generation.json) 中逐件登记。

| 商品 | 实际上传参考 | 三张原画用途 | 原生帧与叠放 |
| --- | --- | --- | --- |
| 2479 寒铁机巧骷髅盔 | [商城原画](../../native-client-ui/cap-extra-v1/painted-cells/class-201.png) | [侧向颚片](views/2479/east.png) · [后向蓝玉盔脊](views/2479/north.png) · [正向朱目锻甲](views/2479/south.png) | [三名角色的站走](iron/2479/native-contact.png) |
| 4490 玄甲救援防护盔 | [商城原画](../../native-client-ui/cap-extra-v1/painted-cells/class-368.png) | [侧向护耳](views/4490/east.png) · [后向扣带](views/4490/north.png) · [正向护镜和呼吸器](views/4490/south.png) | [站立](split/4490/stand/contact.png) · [行走](split/4490/walk/contact.png) |
| 4632 夜绅头像 | [商城原画](../../native-client-ui/cap-extra-v1/painted-cells/class-388.png) | [侧向短尖耳](views/4632/east.png) · [后向墨发](views/4632/north.png) · [正向金扣与眉眼](views/4632/south.png) | [站立](split/4632/stand/contact.png) · [行走](split/4632/walk/contact.png) |

六条动作路径共 104 个非空帧位。救援盔与夜绅逐个使用各自的 4 帧站立窗和 24 帧行走窗。两类封装均在固定源包副本通过原生偏移、镜像、脸发叠放和安装恢复校验。[寒铁盔回执](iron/overlay/fixture-receipt.json) · [救援盔和夜绅回执](split/overlay/fixture-receipt.json)
