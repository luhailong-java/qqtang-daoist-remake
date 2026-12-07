# 孙悟空和赵云原生胜利动作

Role3 的 `object/cloth/cloth10301_win.img` 和 Role4 的 `object/cloth/cloth10401_win.img` 各使用同角色的三张原有原创结算画稿。孙悟空扬拳、收拳、叉腰，沿用原生 `0,1,2,1,2` 复帧顺序。赵云扬拳后收势，第三帧沿用原生 4 像素腾起高度。 [原生像素两倍预览](preview.png) · [角色和衣层路由](routing-evidence.json)

| 导出帧位 | 实际项目原画与用途 |
| --- | --- |
| 孙悟空 [0](sun-wukong/frame-00.png) | [胜利第 1 张](../../../characters/classics-result-poses-v1/sun-wukong/victory-01.png) 用于扬拳起势。 |
| 孙悟空 [1](sun-wukong/frame-01.png)、[3](sun-wukong/frame-03.png) | [胜利过渡张](../../../characters/classics-sun-wukong-result-transitions-v1/victory-mid.png) 用于收拳。 |
| 孙悟空 [2](sun-wukong/frame-02.png)、[4](sun-wukong/frame-04.png) | [胜利第 2 张](../../../characters/classics-result-poses-v1/sun-wukong/victory-02.png) 用于叉腰与回落。 |
| 赵云 [0](zhao-yun/frame-00.png) | [胜利第 1 张](../../../characters/classics-result-poses-v1/zhao-yun/victory-01.png) 用于扬拳起势。 |
| 赵云 [1](zhao-yun/frame-01.png) | [胜利过渡张](../../../characters/classics-zhao-yun-result-transitions-v1/victory-mid.png) 用于收拳过渡。 |
| 赵云 [2](zhao-yun/frame-02.png) | [胜利第 2 张](../../../characters/classics-result-poses-v1/zhao-yun/victory-02.png) 用于原生腾起帧。 |

六张原画统一用保留透明的等比采样从 256 缩至 76 像素，脚底按各原生窗口定位。导出的八个帧位使用原生长宽、带符号偏移和容器格式，窗口外无 Alpha ≥ 8 像素。适配使用已有画稿。 [孙悟空原始参考](../../../characters/classics-result-poses-v1/sun-wukong/REFERENCE_IMAGES.md) · [孙悟空过渡原始参考](../../../characters/classics-sun-wukong-result-transitions-v1/REFERENCE_IMAGES.md) · [赵云原始参考](../../../characters/classics-result-poses-v1/zhao-yun/REFERENCE_IMAGES.md) · [赵云过渡原始参考](../../../characters/classics-zhao-yun-result-transitions-v1/REFERENCE_IMAGES.md)

固定源包和已装配包的隔离副本均完成安装、读回、重装和字节级恢复。灰阶伴随版本的触发、客户端实速与用户目验待核。 [原包试装](stock-overlay/fixture-receipt.json) · [已装配包试装](patched-overlay/fixture-receipt.json) · [已装配包覆盖清单](patched-overlay/manifest.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-native-victories-v1/prepare.py --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-native-victories-v1/prepare.py --check --fixture --overlay patched-overlay --base-data $verifiedSnapshotData
```
