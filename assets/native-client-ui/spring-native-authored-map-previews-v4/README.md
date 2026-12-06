# 原生房间选图缩略图第四批

20 张原创缩略图覆盖 21 个房间选图条目，包含田园 10 张、水域 7 张、城镇 2 张和推箱 1 张。构图使用 95 个已装入客户端并通过像素读回的原创站立图元。每张入选图与同一参考包和客户端中的原生地图、原卡及独立松散资源路径对应。 [全部预览](contact-1.png) · [安装清单](manifest.json) · [来源与客户端校验](source-geometry.json)

从仓库根目录运行以下命令可只读计算收据覆盖的选图范围。收据同时支持项目内相对路径和绝对路径。

```powershell
python -B assets/native-client-ui/spring-native-authored-map-previews-v4/prepare.py --survey --receipt <合并安装收据>
```

冻结画稿需要访问与收据中包、索引及主程序哈希一致的客户端。脚本从包或松散资源中读出实际图元，逐条核对安装字节和合成使用的帧像素，再核对原缩略图及地图。仓库外或 `.artifacts` 内的收据以原始字节保存到本目录，证据清单统一使用仓库相对路径。 [本批固定安装收据](../../maps/spring-native-town-pavilion-statue-v1/installation-receipt.json)

```powershell
python -B assets/native-client-ui/spring-native-authored-map-previews-v4/prepare.py --capture --receipt <合并安装收据> --verify-client <客户端目录>
python -B assets/native-client-ui/spring-native-authored-map-previews-v4/prepare.py --check --verify-source
```

房间选图的最终显示待安装后实机验收。

20 张缩略图均已装入指定客户端，并核对原生路径和逐帧像素。安装前已从当时的封包和散文件复验 95 个站立资源的选用帧。 [安装回执](installation-receipt.json)
