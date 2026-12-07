# 商城前六款精选糖泡的原生动画

固定 `Commodity.ini` 第 118–123 条与同版物品索引确认六件商品的对局糖泡路径。六条松散 DIMG 资源各有四帧，按原生宽高和偏移制作收窄、回弹、压扁与高光变化。商品名称与编号沿用登记，糖泡外形与现有原创商城图标一致。 [原生帧预览](native-contact.png) · [商品与资源绑定](routing-evidence.json)

| 物品 | 原创画稿与用途 | 原生资源与帧序 |
| --- | --- | --- |
| 119 星光糖泡 | [星河蓝玉泡](../../native-client-ui/bomb-extra-v1/painted-cells/class-000.png) 提供蓝玉底、月牙、星点和封口。 | [bomb3](119/bomb3_stand.img)，四个独立画面。 |
| 153 红唇糖泡 | [朱砂熔纹泡](../../native-client-ui/bomb-extra-v1/painted-cells/class-002.png) 提供朱红泡壁、金环和三折熔纹。 | [bomb6](153/bomb6_stand.img)，四个独立画面。 |
| 154 小鸡多米糖泡 | [暖阳金漩泡](../../native-client-ui/bomb-extra-v1/painted-cells/class-001.png) 提供橙金漩纹和朱红封口。 | [bomb5](154/bomb5_stand.img)，四个独立画面。 |
| 244 紫晶糖泡 | [桃霞星泡](../../native-client-ui/bomb-extra-v1/painted-cells/class-003.png) 提供桃色透明糖壳和浅金双星。 | [bomb7](244/bomb7_stand.img)，帧序 `0,1,0,3`。 |
| 256 草莓糖泡 | [草莓云泡](../../items/bubble-skins/fruit-dessert/icons/256-strawberry-cloud-bubble.png) 提供金籽、草莓叶和糖壳云纹。 | [bomb18](256/bomb18_stand.img)，帧序 `0,1,0,3`。 |
| 257 西瓜糖泡 | [西瓜云泡](../../items/bubble-skins/fruit-dessert/icons/257-watermelon-cloud-bubble.png) 提供翠绿瓜纹、卷藤和玉质高光。 | [bomb19](257/bomb19_stand.img)，帧序 `0,1,0,3`。 |

本批用原有原创画稿制作 24 个原生帧位，其中 21 个是独立画面。按固定源文件测得的主体窗口拉伸和压缩自有像素，高光压在自身透明轮廓内，地影用新绘椭圆生成。各帧保留原有帧头、窗口、偏移、顺序及复帧。样本已完成隔离试装、解包读回、重复安装和逐字节恢复。自然播放节奏与背景下的实机观感待核。 [逐帧与来源清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-featured-bubbles-first-v1/prepare.py --check --fixture
python -B assets/native-client-world/spring-native-featured-bubbles-first-v1/prepare.py --check --fixture --verify-baseline $verifiedClientSnapshot
```
