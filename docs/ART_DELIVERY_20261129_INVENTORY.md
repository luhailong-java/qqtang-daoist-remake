# 道家Q版库存收尾与启动图标

本阶段新制入场70、幻影103、名片145、平台8、聊天背景10及独立启动图标1，共337个原生资源。真实成功返回17张PNG：入场/幻影8、名片等8、玉葫芦图标1；名片第04页另有一次失败提交，已保留，未知模型侧计数不猜填。原始返回、实际输入、提示词、完整RGBA、原生输出和检查证据均保留。

| 批次 | 原生资源/独立RGBA | 检查与逐成图参考 |
|---|---:|---|
| 入场与幻影 | 173/173 | [报告](NATIVE_ENTRANCE_TRAIL_EXTRA_20261129.md) · [每张实际绝对参考路径、用途及所有拼图原图](../assets/native-client-ui/entrance-trail-extra-v1/REFERENCE_IMAGES.md) |
| 名片、平台、聊天背景 | 163/163 | [报告及逐图参考](NATIVE_PROFILE_EXTRA_20261129.md) · [全部派生图参考JSON](../assets/native-client-ui/profile-extra-v1/reference-inputs.json) |
| 独立玉葫芦ICO | 1/1 | [报告](NATIVE_LAUNCHER_ICON_20261129.md) · [每张实际参考](../assets/native-client-ui/launcher-icon-v1/REFERENCE_IMAGES.md) |

各生成前均实际打开所选图片，并作为内置imagegen的图像输入。新增画稿按用户邮件、组队、纸质、地图及本项目角色参考选材；源图只用于槽位、完整组件、姿态或几何取证。平台第07页额外使用用户已验收的138玉环相位13作玉质/真中空参考，不把该批准推广为本批验收。无同类已验收参考时在各批说明，没有虚构验收。

本批独立回读通过。173入场/幻影及163名片等的Alpha≥8裁切均为0；低Alpha尾部的处理另记，不能笼统声称全部RGBA零省略。六枚platform9021–9026指环在母图与原生解码中都有真正Alpha0主孔。装饰数量、短边余量等WARN保留，各批画面仍待用户认可。

统一包已实际安装4604资源、6968清单记录、6965非空帧位；源结构声明6969位，各计数分别记录。[实际目录逐文件/逐帧回读](native-client-installation-20261129-inventory.json)通过。隔离副本安装/重复安装/两次完整回读/3497文件逐字节恢复已通过：[回执](native-ui-install-fixture-20261129-inventory.json)。原包前缀、2373个未替换索引条目及Client.exe保持原字节；独立ICO已写入icon/jade.ico，未改PE内嵌图标。

同一回执与统一清单已绑定到[当前覆盖账](native-art-coverage-20261129.md)：1005条非库存UI及3205条库存图像路径都有自有替换，候选审计错误0。现有五份品牌文案和四份商品展示层也再次只读回核，[九文件回执](native-ui-existing-layers-readback-20261129-inventory.json)均保持after状态；未执行PYC或把backupVerified=false冒充备份核验。

ICO接入后的原格式19项、精确尾部5项、图标8项正反例均通过。142份顶层Python脚本AST检查和正常构建通过；已选原生文件、非空解码图和清单共10941个唯一文件与dist逐字节SHA相同，[构建回执](ART_BUILD_VERIFY_20261129_INVENTORY.json)。这是当前已选图像构建检查，不证明在制人物、媒体或原程序运行通过。

Loading启动动画已另行安装并静态回读：保留源400×350、CWS6、raw1536即名义6fps及15帧，仅使用自有字标、玉葫芦与原创矢量面板/玉点。[实际安装](native-loading-installation-20261129.json) · [只读回核](native-loading-readback-20261129.json) · [安装恢复及5项负例](native-loading-install-fixture-20261129.json) · [独立媒体证据](NATIVE_LOADING_MOVIE_20261129.md) · [15相位逐张参考及全部拼图原图](../assets/native-client-ui/loading-movie-v1/REFERENCE_IMAGES.md)。这次复用两张既有自有母图，新增模型调用0。该媒体回执与4604图像清单分开，未把它伪加成一个IMG路径；图像覆盖账中的媒体0仅指其图像清单范围。原宿主播放/停止、Flash实际光栅及真实速度仍未验。

完整人物动作仍在制作。赤砂四向站姿实际返回3稿（含两次真实修稿），原图及独立测量完整保留，三稿注册门槛均未通过；人物原生导出仍0，未把整身图反切冒充八层角色。仅备好4页共享中性分层测试。[三稿逐张实际参考](../assets/native-client-characters/player-pilot-v1/role16/ACTUAL_GENERATION_REFERENCE_RECORDS_20261129.md)。地图新增范围230路径已核清为615帧位、609非空、498独立RGBA，首4页请求已准备、实际生成0。世界场景、装扮、完整地图状态、怪物/效果、字库、其他启动表面、音频、页面运行全态与手游仍未完成。

本地已存在正常阶段备份`6784861c000a5d362f96c98211970e70b28432bc`。该提交是上阶段可恢复保存，本批新增成果尚待下一正常检查点。唯一origin核验为公开仓库；没有已核实可写的私有备份远端，本次不作公开Push或正式完工发布。
