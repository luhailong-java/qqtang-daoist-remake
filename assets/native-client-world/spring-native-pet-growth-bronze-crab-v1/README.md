# 铜潮甲蟹的两级原生动作

铜潮甲蟹是《灵葫大作战》新设计的原创陆行灵伴。固定 `config/PetCfg.ini` 将 Pet25032 的四级登记为 Model 53、七级登记为 Model 54。四级具有红铜小壳、短钳和青玉轴结。七级长出金边潮甲，背架承载可独立摆动的叶面潮具和圆盘潮具。

| 阶段 | 原创动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 53 | 小壳蟹横移，脚、钳片与眼柄分别变向，背面保留独立壳面。 | [站立](53/stand/contact.png) · [横移](53/walk/contact.png) |
| 七级 Model 54 | 铜甲蟹以多关节横移，双潮具跟随步态，前钳独立开合。保留原生的宽幅与较窄动作窗。 | [站立](54/stand/contact.png) · [横移](54/walk/contact.png) |

实看的项目参考为[玉壳灵蟹动作原画](../../characters/motion-generated/transformations/avatar-54-jade-shell-crab/qa/walk-single-direction-keys-v1-ivory.jpg)的前钳、壳缘、节足层次，以及[发条灵鼠步态](../../creatures/spring-native-clockwork-mouse-role107-v1/foot-contact.png)的红铜色、玉轴结和关节分层。

四条松散 BGRA 资源共 96 个原生帧位，保留原生帧窗、朝向、偏移、复帧和地面层。隔离安装、重复应用及逐字节还原通过。召唤、成长切换及地图横移观感待实机验收。 [阶段登记与逐帧证据](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-bronze-crab-v1/prepare.py --check
```
