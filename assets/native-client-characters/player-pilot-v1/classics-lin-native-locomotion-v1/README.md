# 林冲原生站立与行走

指定客户端已安装默认衣装下的四向站立和行走。每个方向一个站姿、六个行走位置。头、身和足各得到独立的站走资源，发冠、脸、嘴、衣装和靴缘沿用专属槽位。十条路径换为原创美术，六条专属路径追加到包索引。两组动作共 224 个原生图层帧位。 [全身逐方向预览](../classics-lin-private-body-motion-v1/owned-role15-locomotion-preview.png) · [八层合成验收](../classics-lin-private-body-motion-v1/composition-evidence.json)

`player15.cfg` 只改头、身、足的六个站走绑定。安装先追加图形数据，再切换索引，最后写入角色配置。写入、重复执行、模拟索引写入失败后的恢复及与冲突数据并存时的保护均在隔离目录验证。 [逐项接入清单](manifest.json) · [实际安装读回](installation-receipt.json) · [联合读回](full-installation-readback.json)

在本目录运行 `python -B prepare.py --check` 可重建候选清单并读取全部图层帧窗。安装与恢复使用 `install.py --client-root <客户端目录>`。安装时提供当前包的核验回执作为 `--baseline`，并传 `--apply`。传 `--restore` 可按安装日志恢复；日志和备份位于项目的 `.artifacts` 目录。操作时关闭客户端并避免同时运行其他原生资源安装程序。

实机播放、换装叠放和持枪挂点仍待验收。预览中的林冲使用默认徒手造型。
