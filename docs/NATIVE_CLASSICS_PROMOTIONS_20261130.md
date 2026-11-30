# 经典道家Q版宣传图及默认资料头像

13张宣传图及2张默认资料头像已换用经典人物母版，完整保留人物画布、兵器与脚部。旧自有布局代码只在内存中调用；历史布局文件、旧837项UI清单与已完成92条角色UI不修改。

全部15原生路径保持原画布、帧数、偏移、像素模式和非像素合同。12个DIMG mode3、1个24-bit TGA、2个opaque GIF89a；GIF为1帧/500ms/loop0/disposal1/background0/no interlace，原GCE reserved0xc0保留。

默认男资料图为林冲，默认女资料图为孙尚香；广告人物属于作者按主题分配，不是识别源RoleID。广告只是自有世界观主题画，不表示源历史活动、日期、奖励或链接已实现。

本批零新模型调用，沿用14张实际透明母版及无人场景。用户确认的是三英雄预览及共同画风，各派生图尚未单独视觉验收；《三国志11》游戏专有美术不作参考。

| 原生路径 | 新人物 |
|---|---|
| `ui/pawnshop/pawnshopad.img` | 关羽 |
| `ui/selSect/ad2_0113_xinnian.img` | 刘备 |
| `ui/selSect/ad2_0216_qingren.img` | 小乔 |
| `ui/selSect/ad2_0310_zhishu.img` | 宋江 |
| `ui/selSect/ad2_0817_jianh.img` | 赵云 |
| `ui/selSect/ad2_0826_huanlegu.img` | 孙悟空 |
| `ui/selSect/ad2_0831_aizxl.tga` | 诸葛亮 |
| `ui/selSect/ad2_0831_bianf.img` | 貂蝉 |
| `ui/selSect/ad2_0831_kaixue.img` | 唐僧 |
| `ui/selSect/ad2_1110_boss.img` | 武松 |
| `ui/selSect/ad2_1216_sdj.img` | 孙二娘 |
| `ui/selSect/ad_0910_girl.img` | 女儿国王 |
| `ui/selSect/ad_1007_icetea.img` | 林冲 |
| `res/uiRes/avt_boy.gif` | 林冲 |
| `res/uiRes/avt_girl.gif` | 孙尚香 |

[逐成图绝对参考路径/用途及拼图全部原图](../assets/native-client-ui/classics-promotions-v1/REFERENCE_IMAGES.md) · [派生明细](../assets/native-client-ui/classics-promotions-v1/derivations.json)

运行`python -B scripts/build-native-classics-promotions.py --check`做字节只读重放。原客户端未执行，未用GUI代审，本builder不安装、不改Git/聚合包；root另作精确新旧SHA选择、安装fixture与实际目录回读。人物世界动作、其他界面依赖及整款美术尚未完成。

