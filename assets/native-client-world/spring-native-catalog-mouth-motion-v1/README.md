# 商城面饰的原生站走

首批将原创胸章、金玉奖牌、心饰、低位口罩、嘴边小物接入原生面饰层。使用各商品已安装的同编号高分辨率画稿。对勋章背向只画颈绳，侧向护胸件保留本侧徽记，嘴边小物按四向落在对应挂点。保留原生空帧、偏移、左右镜像、复帧和时间相关字节。 [逐图原画与原生用途](ORIGINAL_ART.md) · [路由与帧证据](render-evidence.json) · [装配清单](manifest.json)

关羽和赵云的原生叠放预览使用两位角色的已有画稿和固定站走层深。对低位衣饰和口罩比较原生原图在两位角色上半脸区域的遮盖，逐帧验证没有增加覆盖。隔离副本已通过装配、读回、重复执行和逐字节还原。实时换装、角色配装和播放节拍待实机验收。 [隔离回执](fixture-receipt.json) · [叠放 1](preview/01.png) · [叠放 2](preview/02.png) · [叠放 3](preview/03.png) · [叠放 4](preview/04.png) · [叠放 5](preview/05.png)

```powershell
python -B assets/native-client-world/spring-native-catalog-mouth-motion-v1/prepare.py --check --fixture
```

附加 `--verify-baseline <combined.json>` 可核对既有隔离客户端中各条固定原生路径及数据包哈希。
