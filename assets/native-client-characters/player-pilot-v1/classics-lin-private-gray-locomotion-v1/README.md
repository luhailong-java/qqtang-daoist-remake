# 林冲四向站走灰阶层

原生灰阶发冠、衣装和靴缘沿用同位置的原创彩色图，以相同的亮度转换保持衣料、冠饰和靴缘的明暗层次。衣装的灰阶窗比彩色窗短，按原生演员坐标截取上身，领口和肩线保持注册。 [深浅底预览](gray-contact.png)

六份 DIMG 共有 84 个原生帧位。四向站立各保留四个不同图像。行走发冠和靴缘各保留 20 组不同图像，衣装保留 16 组。逐帧验证了 RGB565 灰阶读回、重复图像关系、尺寸、原生偏移、像素模式和容器字节。 [原始帧窗与别名](source-contract.json) · [候选资源及逐帧 PNG](manifest.json) · [像素读回](readback.json)

发冠、衣装和靴缘的类型派发共用原生 `_m.img` 路径格式。资源 ID 的 `0x80` 位决定是否选择该后缀，普通动作 ID 编码保留低七位。对局中实际触发灰阶的入口仍待实机确认。此批覆盖已登记的六个伴随路径。

在仓库根目录执行 `python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-gray-locomotion-v1/prepare.py --check --verify-source` 可重放全部候选帧并核对固定输入。加 `--verify-client` 和客户端路径可校验当前已安装的彩色供体及对应灰阶资源的读回。
