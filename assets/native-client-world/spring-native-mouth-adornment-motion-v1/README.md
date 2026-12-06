# 云游假面的原生佩戴动作

紫羽云纹假面、素瓷斗阵面、朱羽戏面、云纹金礼面、月兔灯会面和青玉仙子面均使用项目已有的同编号原创画稿。侧向使用原画一侧配准，另一侧按原帧关系镜像。双向面图保留自己原有的眼孔。云纹金礼面的发光帧以自绘小金星合成，原面饰本体仍在各帧独立的窗口内。 [六件面饰预览](native-contact.png) · [库存原画](../../items/mouth-adornments/cloud-masquerade-a/README.md)

| 物品 ID | 原生编号 | 每条路径的独立画面 |
| --- | --- | ---: |
| 1230 | mouth74 | 20 |
| 1232 | mouth76 | 20 |
| 1233 | mouth77 | 20 |
| 1234 | mouth79 | 24 |
| 1306 | mouth82 | 23 |
| 1307 | mouth83 | 15 |

固定档案和物品登记核对了十二条明确的装备路径、四个方向、288 个帧位及角色面饰层顺序。编码读回保留原帧头、偏移、重复帧和 32 对侧向镜像。A8/A32 可见边界最大偏差 1 像素，面积最大偏差 11.83%。实际客户端已只读核对资源与层顺序，佩戴组合和播放仍待实机验收。 [原生登记及帧窗口](source-geometry.json) · [逐帧核对](render-evidence.json) · [安装清单](manifest.json)

执行 `python -B assets/native-client-world/spring-native-mouth-adornment-motion-v1/prepare.py --check` 可逐字节复验。加 `--verify-source` 可核对固定源包，再加 `--verify-client <目录>` 可复验实际客户端。
