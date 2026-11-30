# 经典人物任务人像：三条原生UI候选

自由练习改用孙悟空，新手任务改用林冲；选择面板同时出现两位，均属于项目作者分配，不冒称源RoleID身份。原标签、功能与点击注册位置保留，旧头像不再作为本批人物输入。

复用自有storage/task布局代码与自有金玉面板/按钮画稿。以已冻结92角色UI任务中的显式头像裁口从完整1254RGBA取得高分辨率肖像，完整裁口等比contain，不按Alpha包围框裁切、不擦低Alpha、不借用源Alpha。下身/兵器省略仅为明示头像用途。

精确3条路径：`object/ui/task/btn_free.img`112×91 off[0,0]；`btn_greenHand.img`100×89 off[3,2]，声明画布112×91；`dlg_taskSelect.img`368×326 off[0,0]。均为原DIMG8单帧，原前68非像素字节与全部offset/mode保持，严格EOF。原字节仅作结构依据。

新模型调用0次；孙悟空和林冲原始生成链/实际图像输入、面板直接输入、中文字体路径/SHA与每一成图/接触图全部原图列于[逐成图参考](../assets/native-client-ui/classics-task-portraits-v1/REFERENCE_IMAGES.md)。三国志11游戏立绘及专有造型不作参考。

`python -B scripts/build-native-classics-task-portraits.py --check`只读逐字节复现，根线程负责精确新旧SHA采用与实际客户端安装。新批不修改原renderer、旧837清单、已完成92角色UI、原PYC/INI或程序。未执行原客户端、未GUI代审，用户画面/原生运行/整款终验未完成。

