# 台账与调度约定

本工具只管理一个项目的**独占工位**，不代替素材清单、项目计划或真实测试。多个并行工位应各有台账和不相交的写入范围，不在无法保证文件锁的同步盘上共享 SQLite。默认用本机的 SQLite；示例路径 `./relay.sqlite3`，不要发布真实台账。

模式选择和暂停是台账的持久状态。旧台账默认仍为协作模式，不会自动启用第二模式。单人启动、暂停及恢复见 [单人模式](solo.md)。

## 最小事件流

1. 用 `queue TASK OWNER pending:唯一标识` 保存下一任务以及创建定时前的待确认标识。创建**一条**同标识定时，在平台确认成功后 `bind pending:唯一标识 定时ID`。若当前直接工作，无需等待平台；同一条记录可以即刻被直接认领。
2. `claim TASK OWNER 工作者 [--wake 定时ID]`。定时回调先校验其保存的版本和项目，再提供 `--wake`；若不是当前已绑定 ID 即退出。人工/活跃主执行不带 `--wake`。成功领取一次会清掉旧绑定并返回 `consumed_wake`。如需撤销，只撤销这个已经确认被消费的、属于本项目的定时。
3. `beat TOKEN` 续租；`submit TOKEN 证据相对路径` 送验。辅助脚本只登记引用，执行者仍要核对证据确实存在、可以复核以及本次接受的范围。遇到阻塞用 `block TOKEN 原因`。
4. `advance TASK 验收范围 NEXT OWNER pending:新标识` 在同个事务记录本项证据和下一棒。没有下一项时用 `finish TASK 验收范围`。只接受交付的一部分时，验收写明边界；无法保存或复核时不要提交空证据。
5. 恢复任务只在台账未被运行占用时补接力。若定时已创建但回复丢了，按项目、任务和唯一待确认标识核对平台，确认同一条才绑定。只有确证没排上才 `reject-wake 标识 原因`，之后可 `reserve TASK 新标识`。已确认失效的已绑定定时也用该命令登记，不误取消其他任务。未知不等于失败。逾期先核对旧程序/编辑器确已停止，再 `recover TASK 证据`；旧令牌不得续写或交付。已自行安全停下但被阻塞的任务可 `resume TASK 解阻证据`，或 `skip TASK 原因 NEXT OWNER 新标识` 记录阻塞并接独立项。不把恢复判成通过。
6. **仅协作模式**：主执行派发到复杂执行者前校验同一个额度窗口、数据新鲜度、保留比例与预计消耗，留足缓冲；一次派有独立验收点的一组。等待审批/进度不是重新派单的理由。目标分钟数只是请求，不保证平台时效。

## 中断后的继续位置

运行中用 `checkpoint TOKEN 可复核的产物或交接文件路径` 登记当前保存点。文件先保存并实查，再登记；旧工作者的令牌和过期令牌不能覆盖记录。保存点不等于验收，也不延长租约。提前知道要交出会话时，保存后以 `block` 释放工位并注明原因；后续凭解阻证据 `resume`，再领同一条。

意外中断后，先确认旧进程或编辑器不再写入，等待租约到期，再以 `recover TASK 证据` 重新排同一项。新 `claim` 会带回原来的 `checkpoint`：核验产物、输入版本和剩余步骤后从该处继续。没有保存点或证据失效时，从最近通过核验的边界重做，不算作通过。检查点不保护台账以外的写入，仍需执行者核对。未获确认的调度器与不支持调度的平台均按手动恢复处理。

## 最小示例（无网络，无调度副作用）

```text
python scripts/relay.py --db ./relay.sqlite3 queue A01 primary pending:a01-test
python scripts/relay.py --db ./relay.sqlite3 bind pending:a01-test sample-wake-id
python scripts/relay.py --db ./relay.sqlite3 claim A01 primary a01-worker --wake sample-wake-id
python scripts/relay.py --db ./relay.sqlite3 status
python scripts/relay.py budget 90 55 4
python -m unittest discover -s tests -v
```

预算命令参数是**剩余百分比、最低保留百分比、预估消耗百分点**。额度无法读取用 `unknown`；返回非零即不可启动受额度约束的工作。运行中仍需按保存点重新读真实额度。脚本不会代读账单、代发代理或打开编辑器。将本地日志和证据放在授权的工程位置，不上传私人路径、密钥、地图、录屏或账号信息。

