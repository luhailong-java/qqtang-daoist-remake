# 初始灵伴朱绳玉铃兔

固定档案里松散 Model 100 的春节白兔现在有原创的四向耳朵、脸型、绒尾、朱绳结和玉铃。起跳时前爪和后足收拢，四向各自保留原生升空位置和影子。站姿保留原生复帧，并在独立帧绘制眨眼。48 个原生帧位逐帧按 BGRA 读回。

| 项目原画 | 实际用途 |
| --- | --- |
| [玉纹绒兔](../../native-client-ui/extra-icons-v1/painted-cells/class-011.png) | 白绒、耳内粉色和面部比例参考 |
| [璎珞绒兔](../../native-client-ui/extra-icons-v1/painted-cells/class-012.png) | 朱绳、金线和玉件的春节配色参考 |
| [雪地山兔的四向原画](../../creatures/spring-native-adventure-pair-role141-v1/30101-half1.png) | 正、侧、背的耳根、脚掌和绒尾结构参考 |

[站姿原生回读](stand/contact.png) · [跃步原生回读](walk/contact.png) · [逐帧几何与原画路径](overlay/art-evidence.json) · [安装清单](pet100-silk-rabbit-loose-transaction-v1/manifest.json) · [隔离试装及独立包内轨哈希](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

隔离套件保留原生对象包和索引，并核验两份松散替换都可重复应用和完整恢复。[Model 100 的独立包内资源](../spring-native-catalog-pet100-lane-audit-v1/README.md)也在隔离套件里按原哈希核对。两轨的客户端加载优先级、召唤及动画节拍待实机验收。

```powershell
python -B assets/native-client-world/spring-native-pet100-silk-rabbit-v1/prepare.py --check
```
