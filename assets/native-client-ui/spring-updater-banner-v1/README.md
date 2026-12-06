# 春节原生更新窗口底图

原创道家春节场景占据上方，独立项目字标置于中上部。下方浅纸留给宿主绘制进度条和按钮。底图交付为 `QQTLiveUpdate.exe` 的 RT_BITMAP `[2,130,2052]` 独立候选资源。 [原尺寸画面](background-486x305.png) · [控件位置对照](layout-preview.png) · [原生候选 DIB](updater-background.dib)

按固定源字节核对了 486 × 305、底朝上、32 位 BI_RGB BGRX、无调色板、40 字节头及 592,962 字节资源长度。候选保留源声明的两字节零尾填充，RGB 逐像素回解一致。构建只使用项目美术和静态合同。 [位图格式与固定源哈希](source-contract.json) · [输出与回放清单](manifest.json)

已读取 RT_DIALOG `[5,102,2052]` 的 320 × 201 对话框单位、两条进度条、两个进度标签和取消控件。预览按画布比例投影这些矩形，并增留 7 像素保护区。五处控件投影区全部落在浅纸背景。控件位置对照是静态审看图，实际位图绘制原点与宿主效果待验。窗口文字、进度数值和控件外观由宿主绘制。 [预留位置及锚定范围](manifest.json)

作图使用本机 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。实传春节启动底图参考瓦屋、石栏和云山，春灯道场参考浅玉、朱砂、暖金和象牙色。项目字标在生成后独立叠放。 [启动场景](../../ui/spring-festival-entry-controls-v1/startup/startup-4x3.png) · [道场配色](../../ui/spring-festival-v1/arena/master-v1.png) · [项目字标](../../branding/linghu-wordmark-v1.png) · [图像回执](master.png.generation.json)

在仓库根目录运行离线复验。 [DIB 结构](https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-bitmapinfoheader) · [对话框模板结构](https://learn.microsoft.com/en-us/windows/win32/dlgbox/dlgtemplateex)

```sh
python -B assets/native-client-ui/spring-updater-banner-v1/prepare.py --check
```
