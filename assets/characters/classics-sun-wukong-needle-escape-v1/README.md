# 孙悟空四向铜针自救

自救用既有 `rescued` 事件判定，同一个角色触发时先备针 110 毫秒，再伸针 120 毫秒。每帧是 256 × 256 RGBA，保留 `(128,224)` 地轴与 `(128,119)` 悬空合成中心。鞋底停在地轴上方，伸针后回到已有脱困流程。

| 朝向 | 备针 | 伸针 |
| --- | --- | --- |
| 东，朝右 | [ready-e.png](ready-e.png) | [pin-e.png](pin-e.png) |
| 北，背向 | [ready-n.png](ready-n.png) | [pin-n.png](pin-n.png) |
| 西，朝左 | [ready-w.png](ready-w.png) | [pin-w.png](pin-w.png) |
| 南，面向玩家 | [ready-s.png](ready-s.png) | [pin-s.png](pin-s.png) |

母稿一次出八格。实际传入角色站姿拼图、同角色困泡画稿、已接入的赵云两相针姿和铜针道具。生成器由宿主管理，实际型号与画质未披露。

[透明母稿](needle-master.png) · [实传站姿](style-reference.png) · [同角色困泡](../classics-independent-trapped-v1/sun-wukong.png) · [赵云动作参考](../classics-zhao-yun-needle-escape-v1/scale-preview.png) · [铜针](../../runtime/battle-props-20261112/needle.png) · [实际提示词](needle-prompt.txt) · [生成回执](needle-master.png.generation.json)

[64 像素预览](scale-preview.png) · [每张裁切、合成位置与 SHA-256](manifest.json)

`python -B scripts/prepare-expanded-needle-poses.py sun-wukong --check` 可复验八张导出和源输入。
