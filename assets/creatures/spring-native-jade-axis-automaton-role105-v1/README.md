# 玉轴机偶原生站立与行走

探险 1613 关的 6 个普通实体 `NPCID=30039` 均使用 `ImageID=105`。固定版只有 `player105.ini` 使用 `cloth18506`，两个现存的站、走路径共享一套四向六拍。项目玉轴机偶的切角方形玉壳、奶白瓷脸、短黄铜轴钮和小开口扳手都纳入动作。背向绘制玉质后盖与铜轴套。东、北、南各绘六相，西向依循固定版已有精确镜像关系。 [关卡、源帧与裁切](art-evidence.json)

| 方位和原生帧位 | 六张透明图 |
| --- | --- |
| 东向 00–05 | [00](frames/00.png) · [01](frames/01.png) · [02](frames/02.png) · [03](frames/03.png) · [04](frames/04.png) · [05](frames/05.png) |
| 北向 06–11 | [06](frames/06.png) · [07](frames/07.png) · [08](frames/08.png) · [09](frames/09.png) · [10](frames/10.png) · [11](frames/11.png) |
| 西向 12–17 | [12](frames/12.png) · [13](frames/13.png) · [14](frames/14.png) · [15](frames/15.png) · [16](frames/16.png) · [17](frames/17.png) |
| 南向 18–23 | [18](frames/18.png) · [19](frames/19.png) · [20](frames/20.png) · [21](frames/21.png) · [22](frames/22.png) · [23](frames/23.png) |

- [东向母版](e-master.png) · [北向母版](n-master.png) · [南向母版](s-master.png) 保留实际上传的 [同款原身份](../../maps/exploration/creatures/30039-master-v1.png) 和自有机械角色步态参考链。[东向生成回执](e-master.png.generation.json) · [北向生成回执](n-master.png.generation.json) · [南向生成回执](s-master.png.generation.json)
- 东向 04、05 使用 [两相修绘母版](e-repair-master.png)，明确两臂、单扳手和前后脚承重。对应西向 16、17 沿用原生镜像关系。修绘图的宿主缓存出现零填充，交付字节从完成的图像事件无损取回，并与事件中的提示词校对。 [修绘回执](e-repair-master.png.generation.json) · [返回与恢复记录](e-repair-result.json)
- [原生尺寸总览](native-contact.png) 展示四向完整步态。每格沿用原 100 × 100 角色层、对应帧的自身窗口和 Y 落脚行。
- [原生容器](jade-axis-automaton.img) 接到 `object/cloth/cloth18506_stand.img` 和 `object/cloth/cloth18506_walk.img`。隔离测试使用固定版本对象包，实际对局播放与目验待确认。 [接入清单](jade-axis-fixture-v1/manifest.json) · [隔离回执](jade-axis-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-jade-axis-automaton-role105-v1/prepare.py --check --fixture
```
