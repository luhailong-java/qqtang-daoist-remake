# 灵葫大作战玉绢登录界面

登录面板改为有细纹的象牙纸绢、暖金雕边和深玉标题牌。楷书标题与现有账户、密码标签分层显示。两处输入槽使用深玉底和三层凹口边，保持浅色输入字的对比。登录按钮用深玉，离开与新手帮助用象牙纸绢。悬停略亮，按下变暗并降低字形一像素，新手帮助的原有备用帧降低饱和。画面比较显示面板和按钮在原生尺寸下的实际解码结果。[浅底对照](../assets/native-client-ui/jade-parchment-login-v1/contacts/old-new-light.png) · [深底对照](../assets/native-client-ui/jade-parchment-login-v1/contacts/old-new-dark.png)

本批覆盖 `object/ui/login/` 下的四项资源。画面按现有项目的登录功能排版，容器按固定样本的尺寸、偏移、帧数和像素格式编码。画面输入来自本项目的玉绢画稿、字体与界面文案。按钮状态命名继承上一版自有绘制器。

| 文件 | 帧数 | 内容 |
| --- | ---: | --- |
| `dlg_login.img` | 1 | 346×428 面板、楷书玉牌和深玉输入槽 |
| `btn_login.img` | 3 | 深玉主操作 |
| `btn_quit.img` | 3 | 象牙纸绢次操作 |
| `btn_help.img` | 4 | 象牙纸绢次操作及降饱和备用帧 |

四个 DIMG 均通过原头、全部非像素字节、完整画布、尺寸及偏移对比。11 帧的实际 RGBA 解码、独立 RGB565/A32 像素平面检查和 `--check` 逐字节复现均通过。客户端接入及启动验证待办。[原生清单](../assets/native-client-ui/jade-parchment-login-v1/manifest.json) · [读回证明](../assets/native-client-ui/jade-parchment-login-v1/readback.json)

邮件与组队原图已实际查看。逐成图清单记录使用的玉绢切片、旧图对照及两张对照图全部成员的绝对路径，并列出原画生成时附加的参考图。此批在现有新画稿上做九切与排版，新增图像模型调用为零。[逐图参考](../assets/native-client-ui/jade-parchment-login-v1/REFERENCE_IMAGES.md)
