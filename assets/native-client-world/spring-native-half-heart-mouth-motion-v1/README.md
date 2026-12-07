# 珍爱左右半心翼的原生佩戴动作

为珍爱左、右两件口饰补齐站立与行走。各沿用 100×100 角色画布中的 24 个帧位，分四向、每向六拍，合计四条原生路径、96 个非空帧位。米白螺翼、金线和朱红半心来自两件分别绘制的项目库存原画。侧身保留两件共用的轮廓，转到其余方向时半心方向随穿戴侧变化。 [回读帧图](native-contact.png) · [帧序动图](native-motion.png)

两份原生配置把物品 3907、3908 登记为 `mouth/211`、`mouth/212`。四条路径均为散文件。导出保存原生容器帧头、像素模式、偏移及相位复用关系，并在固定嘴饰层顺序下逐帧验收可见范围。帧序动图以 115 毫秒逐帧展示，实际播放节拍与角色组合待实机验收。 [源登记和窗口](source-geometry.json) · [逐帧读回](render-evidence.json)

在仓库根目录运行隔离复验。加入 `--verify-client $clientRoot` 可核对指定客户端的活动配置、嘴饰图层顺序和四条资源位置。

```powershell
python -B assets/native-client-world/spring-native-half-heart-mouth-motion-v1/prepare.py --check --verify-source --fixture
```

装配使用既有原生图像安装器和本批独立清单。隔离副本已验证预检、装配、哈希读回、重复装配以及四条源文件的逐字节回滚。指定客户端已解码核对全部帧位。 [安装清单](manifest.json) · [隔离回执](fixture-receipt.json) · [指定客户端读回](installation-receipt.json)
