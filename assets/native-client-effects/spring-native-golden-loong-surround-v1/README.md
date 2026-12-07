# 金龙护身

编号 `1425` 的场内挂件。翠鬃金龙盘绕在人物周围，流光顺着角、鬃、腹鳞与尾端游过。龙身留有开口，角色表情在原大合成中仍然清晰。

## 原生接入

- [正式 IMG](ear8.img) 同时对应 `object/ear/ear8_stand.img` 与 `object/ear/ear8_walk.img`。两个已登记散件的源字节一致，两种状态均使用同一组原生画帧。图标保留项目库存资产。
- 站立和行走各有四向六相。原生声明画布 `100×100`，每帧实际像素窗口 `77×82`。首槽挂点为 `[10,8]`，余下三槽为 `[13,8]`。保留首槽和第二槽的逐相镜像及后三槽各相同图关系，也保留站立和行走原始图层顺序。 [登记与逐帧校验](art-evidence.json)
- [四向六相连板](native-contact.png) 按实际挂点显示龙身与移动的金光。 [角色原大合成](native-actor-readability.png) 用项目玉掌竹熊检查脸部留白，所有视角均将金龙画在身躯上方。
- 两条散件都通过隔离试装、安装回读、重跑及逐字节恢复。原生场内穿戴和播放待实机目验。 [离线安装清单](golden-loong-fixture-v1/manifest.json) · [隔离回执](golden-loong-fixture-v1/fixture.json)

## 原画与实传参考

- [金龙盘绕原画](loong-master.png) 是本次生成的透明 RGBA 成品母版。按原生窗口收紧误入边缘的浅透明像素，从同一轮廓制作沿龙身滑动的六个光相。 [实传提示词](loong-prompt.txt) · [生成回执](loong-generation.json)
- [金龙护身图标](../../items/surroundings/icons/1425-golden-loong-ward.png) 提供金鳞、翠鬃、双角与眼睛的身份约束。
- [碧鳞龙舟](../../items/surroundings/icons/3043-jade-scale-dragon-boat.png) 提供项目弯转鳞排和雕刻龙角的线条参照。
- [金云甲](../../items/clothing-adornments/dragon-guard-a/1197-golden-cloud-armor.png) 提供项目春节美术里的暖金铜光泽参照。

## 逐帧文件

每格为 IMG 回读的透明 PNG。列序为每个原生视角槽的循环顺序。

| 原生视角槽 | 蓄光 | 角眉 | 龙鬃 | 绕腹 | 过鳞 | 尾光 |
| --- | --- | --- | --- | --- | --- | --- |
| 第一槽 | [00](frames/frame-00.png) | [01](frames/frame-01.png) | [02](frames/frame-02.png) | [03](frames/frame-03.png) | [04](frames/frame-04.png) | [05](frames/frame-05.png) |
| 第二槽 | [06](frames/frame-06.png) | [07](frames/frame-07.png) | [08](frames/frame-08.png) | [09](frames/frame-09.png) | [10](frames/frame-10.png) | [11](frames/frame-11.png) |
| 第三槽 | [12](frames/frame-12.png) | [13](frames/frame-13.png) | [14](frames/frame-14.png) | [15](frames/frame-15.png) | [16](frames/frame-16.png) | [17](frames/frame-17.png) |
| 第四槽 | [18](frames/frame-18.png) | [19](frames/frame-19.png) | [20](frames/frame-20.png) | [21](frames/frame-21.png) | [22](frames/frame-22.png) | [23](frames/frame-23.png) |
