# 贺彩队和绿衫舞童入场

贺彩队沿用同编号商城原画里的粉袖、佩玉与靛衣三位角色。原画的面貌和头饰按人物拆取，新增符合服色的手臂、腿和贺彩花球。前后两排以错拍完成举臂、落臂和跳步。每人的肘关节、脚步和落地位置独立变化。 [原画和服饰](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-004.png) · [34 位原生预览](6/native-contact.png) · [动画回放](6/motion.apng)

绿衫舞童取自同编号画稿的金绸发带、绿袍、白袖、手和绣鞋。沿原生动作顺序补绘侧伸、交叉步、抬膝、转肩和收势，将双手和鞋随肘膝的角度定位。末位由金光收势。 [原画和服饰](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-027.png) · [18 位原生预览](38/native-contact.png) · [动画回放](38/motion.apng)

两条原生路径共 52 帧，其中贺彩队保留 21 个独立姿势及原有复帧，绿衫舞童保留 18 个独立位置。核对了原生画布、偏移、全窗与半透明边缘的占用、RGB565/A32 和非像素帧头。隔离副本通过安装、读回、重装及逐字节恢复。实装清单使用独立备份目录，可与先前 48 条入场同时安装。回放用 100 毫秒逐相查看，实机启动时机与帧时长待验收。 [实际图源和商城路由](overlay/art-evidence.json) · [安装清单](final-entrance-loose-transaction-v1/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 可复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-entrances-final-cels-v1/prepare.py --check
```
