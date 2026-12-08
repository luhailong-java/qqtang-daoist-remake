# 碧汐珠豚的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25904 的四级登记为 Model 107、七级登记为 Model 108。原创画法参考 [逐浪鳍灵的四向鳍形](../../creatures/spring-native-crab-fish-role144-v1/30098-motion.png) 和 [翡翠祥龙的水色与玉色](../../items/entry-effects/world-1658/1658-auspicious-jade-dragon.png)。幼体短吻、短背鳍，成年轮廓拉长并长出额珠、青鳞及较高的背脊。尾鳍与胸鳍按相位独立摆动。

| 阶段 | 悬游 | 前游 |
| --- | --- | --- |
| Model 107 | [四向读回](107/stand/contact.png) | [四向读回](107/walk/contact.png) |
| Model 108 | [四向读回](108/stand/contact.png) | [四向读回](108/walk/contact.png) |

四条 BGRA 资源共 96 个声明帧，逐帧记录豚身、地影和可分辨气泡的位置。Model 107 的两条资源保持 `230224` 字节，站和走分别在 `205416`、`204248` 接入已验证原创 Model 111 的等偏移后段。Model 108 的两条保持 `700700` 字节，站和走在 `579804`、`573556` 接入原创 Model 112 的等偏移后段。清单只包含 107 和 108 的四条路径，伙伴整图哈希与分段依据均可复核。实机召唤、成长和播放待验收。 [绘制、逐帧与尾段证明](art-evidence.json) · [固定源契约](source-contract.json) · [独立清单](manifest.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-current-porpoise-v1/prepare.py --check
python -B assets/native-client-world/spring-native-pet-growth-jade-current-porpoise-v1/verify-installation.py
```
