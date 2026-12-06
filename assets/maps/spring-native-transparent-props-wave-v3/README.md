# 45 件透明地图图元的原生站立资源

城镇方台、田野花木、夺宝与推箱摆件、探险石像和格栅等 45 件已有原创画稿按原生窗口导出，涉及 120 张本机地图。入选画稿保留地图层、图元偏移、有符号格位与逐帧原生尺寸。 [原生缩览](native-contact.png) · [逐图位置、来源和其他状态](source-geometry.json)

原生解码后，A8 和 A32 透明轮廓边界偏差均控制在 1 像素内，覆盖面积偏差控制在 12% 内。地图上需联接的矿洞墙角和探险断层保留在接缝制作范围。额外的爆毁、触发路径随图元登记，待逐项补齐。 [配准与透明度](render-evidence.json)

在仓库根目录执行 `python -B assets/maps/spring-native-transparent-props-wave-v3/prepare.py --check` 可重建并比较交付文件。具有固定原始存档时可加 `--verify-source`。加 `--verify-client-maps` 与实际客户端根目录可逐张核对地图。

45 条原生站立路径已写入指定客户端并逐项解码。隔离安装验证了精确恢复。 [安装回执](installation-receipt.json)
