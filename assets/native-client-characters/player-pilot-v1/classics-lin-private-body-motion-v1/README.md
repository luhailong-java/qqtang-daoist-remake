# 林冲四向站立与行走

Role15 的原生站立和行走使用现有原创头型、衣装、发冠、脸部细节和绘制鞋样。每个方向有一个站姿和六个步态位置。走路时前后脚交替支撑，衣摆随躯干略微摆动，头部在原配准区域内轻微起伏。全身按客户端的八个默认层叠放。 [全身逐帧预览](owned-role15-locomotion-preview.png) · [头身足分层](native-body-motion-preview.png)

候选 `player15.cfg` 包含 133 个 32 位数值。与源 INI 解析出的配置相比，只有头、身、足的站立和走路六个数值改成 `11501`。原有共享的 `head1`、`body1`、`foot2` 留给现存使用方。固定客户端的加载顺序是先由 `_fullpath` 和 `fopen` 打开当前客户端下的 `./object/player/player15.cfg`，打开失败时才读取同名 INI。类型派发表从这三个槽位分别构建角色私有的头、身、足资源名。 [二进制绑定和帧窗](source-registration.json) · [候选资源清单](manifest.json)

完整角色需要同时使用发冠、站立脸部和嘴部、走路脸部和嘴部、站立衣装与靴缘、走路衣装与靴缘。原生排序从 `player_z.cfg` 的三个方向组核对，站走结果与 INI 相同。叠放后的 28 个位置均通过颈部、衣身与接地靴底连通性检查，使用的像素来自八个原创层。只替换头身足时，每帧仍有 1,300–1,467 个可见旧图像像素达到 A32，须整组评审。 [八层可见度与轮廓](composition-evidence.json) · [行走脸部和嘴部](../classics-lin-private-face-motion-v1/README.md) · [行走衣装](../classics-lin-private-costume-motion-v1/README.md)

此候选覆盖默认衣装的站走。原画红缨枪需要单独的装备挂点与资源绑定，八个默认层没有枪。本次评审图为徒手角色。换装后的挂点和层替换、触发与结算等独立动作均需另行验收。

在仓库根目录执行以下命令可重放候选和原生几何检查。第二条命令可加 `--verify-source` 与固定源包核对。第三条命令使用固定源包重建八层叠放读回。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-body-motion-v1/prepare.py --check --verify-source
python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-costume-motion-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-body-motion-v1/verify-stack.py --check
```

预览和验收记录来自离线读取与组合。实际客户端安装和对局播放由后续安装验收确认。
