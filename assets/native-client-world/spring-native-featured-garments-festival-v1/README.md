# 商城精选三件服饰的四向衣层

| 商城物品 | 衣层 | 站立 / 行走帧位 | 原生读回 |
| --- | --- | ---: | --- |
| 4696 蓝色忍者衫 | `cladorn551` | 24 / 24 | [站立](blue-ninja/stand/preview.png) · [行走](blue-ninja/walk/preview.png) |
| 4695 男式泳裤 | `cladorn550` | 24 / 24 | [站立](swim-shorts/stand/preview.png) · [行走](swim-shorts/walk/preview.png) |
| 4667 绿霸娘衣服 | `cladorn545` | 4 / 24 | [站立](green-blossom/stand/preview.png) · [行走](green-blossom/walk/preview.png) |

蓝衣保留靛青云纹、斜领与圆玉坠。泳裤绘制朱红裤身、金绳腰沿与奶白卷边，按原生裤布位置挂接。绿衣保留绢袖、胭脂红花与浅金花形腰扣。每张原画含朝右、背向和正面的站姿与两处迈步，左向沿用原生精确镜像，站立与行走间保留原生的共用帧。 [逐图原画与实际参考](REFERENCE_IMAGES.md)

六条松散 DIMG 路径由固定商城配置登记。保留四向顺序、100×100 声明画布、124 个窗口的位置和尺寸、模式 8 的 BGRA8 像素编码、帧头及其他非像素数据。以双哈希核对的 6184 装配底座隔离试装，包内资源零改动，测试覆盖预检、安装、重复安装和还原。实时节拍和实机叠戴待验。 [路由](routing-evidence.json) · [安装清单](overlay/manifest.json) · [源帧注册](overlay/source-contract.json) · [隔离试装回执](overlay/fixture-receipt.json)

```powershell
$script = 'assets/native-client-world/spring-native-featured-garments-festival-v1/prepare.py'
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-0542a432'
python -B $script --check --base-client "$snapshot/client" --base-receipt "$snapshot/combined.json"
```
