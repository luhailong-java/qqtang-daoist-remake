# 林冲行走面部动作

角色 15 的私有脸部与嘴部行走资源各有 24 帧，按右、后、左、前排列，每向六帧。像素全部取自项目已有的原创站立 DIMG。脸部与嘴部沿用私有头部的行走位移，使用身体摆动与起伏的 0.24 倍。由于站立嘴部的后向和前向共用同一画面，行走嘴部的六个后向像素面全部留空。 [原画站立验收记录](../classics-lin-private-face-matte-v1/README.md)

导出保留原生四向 24 帧的尺寸、偏移、像素模式和容器非像素字节。分方向帧位、透明度统计与两个文件的源和输出校验值见 [manifest.json](manifest.json)。角色组合和客户端运行验收另有记录。

从仓库根目录执行静态复验。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-face-motion-v1/prepare.py --check --verify-source
```
