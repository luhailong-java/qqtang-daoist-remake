# 原生教程对局提示与爆点验收

逐条读取三个固定教程回放，在 15×13 的真实地图范围内核对了 571 个泡泡爆点及横纵覆盖格。记录同时保留实机回看时要核对的放泡、受击、角色退场、拾取包子、使用道具和踢泡通知次数。 [抽样爆点图](tutorial-cue-review.png) · [时序记录](timeline.json)

教程一和教程二里按投放者、样式和格子匹配到 173 个放泡与爆点。教程三观察到 30 批派发与 91 次移动通知，爆点没有对应的主动放泡消息。差值使用原生回放外层毫秒时钟，反映已记录的事件间隔。实际精灵帧速、图层深度和设备上的可读性仍待实机验收。 [回放格式](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/internal/game/qbv/format.go) · [泡泡事件格式](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/internal/protocol/game/bomb_event.go)

运行 `python -B prepare.py --check` 可用冻结数据重建验收图。传 `--verify-source` 从固定归档复核所有事件。另传 `--verify-client <客户端目录>` 可核对指定客户端内三份回放与归档一致。交付记录只保留审查所需的计数、时钟和抽样格子。
