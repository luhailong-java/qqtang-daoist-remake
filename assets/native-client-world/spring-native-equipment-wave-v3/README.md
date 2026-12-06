# 双筒镜、桃灵、疾行靴、探测镜的原生待机

| 对局 ID | 原创物品 | 帧位 | 独立画面 |
| --- | --- | ---: | ---: |
| 21 | 青玉双筒镜 | 7 | 6 |
| 25 | 桃灵 | 7 | 5 |
| 47 | 追风疾行靴 | 6 | 6 |
| 61 | 赤瞳探测镜 | 7 | 5 |

四套动画使用自有原画制作浮动、明暗变化、上方亮点及疾行靴的淡金光边。依据固定原生包保留每帧画幅、偏移、色相节奏顺序以及 RGBA 重复关系。双筒镜末帧用镜口亮点表现单独的回闪，疾行靴保留六个独立画面和源包中的 `Item47_stand.img` 大小写。

27 个非空位和 22 个独立画面均完成 DIMG 读回。A8 和 A32 轮廓边界偏差至多 1 像素，覆盖面积偏差至多 9.12%。在仓库根目录执行 `python -B assets/native-client-world/spring-native-equipment-wave-v3/prepare.py --check` 可比较重建结果。具有固定原始包时可加 `--verify-source` 重验。实速、实际道具光泽和战场读数由用户在客户端验收。

[原尺寸逐帧图](native-contact.png) · [轮廓核对](render-evidence.json) · [原画来源](../../items/battlefield/README.md)

四条道具待机资源已装入指定原生客户端，27 个帧位均通过读回。 [安装回执](installation-receipt.json)
