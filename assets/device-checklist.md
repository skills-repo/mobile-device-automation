# 移动设备自动化任务检查清单

复制本模板到任务目录，按步骤逐项勾选；任务清单与证据包分别通过 [scripts/device_task_gate.py](../scripts/device_task_gate.py) 与 [scripts/evidence_bundle_gate.py](../scripts/evidence_bundle_gate.py) 的 `--strict --json` 校验后方可归档。

## 1. 目标与授权

- [ ] 已执行 `list-devices`，记录 `platform` / `kind` / `runtimeKind` / `foldable`
- [ ] 设备归属与授权范围已确认（自有测试设备 / 已获书面授权）
- [ ] 不可逆动作已写明停止边界（默认「确认支付前停止」）
- [ ] 无密码、验证码、支付信息进入对话、清单或日志

## 2. 路线与纪律

- [ ] 工具路线与目标形态一致（设备层 / 视觉驱动 / 目标供应 / 云 farm）
- [ ] 同步、单条执行，无后台命令或命令串联
- [ ] 步数 ≤20、同类失败重试 ≤2，等待用 `wait stable` / `--settle`
- [ ] 安装/重装/卸载走设备层命令，未绕过平台原生命令边界

## 3. 证据与收口

- [ ] 关键节点有截图与只读断言；视觉回归有显式截图与 diff
- [ ] 崩溃/性能/网络证据与退出码、设备标识、时间戳绑定
- [ ] 截图/HAR 已脱敏；代理与 CA 作用域已限定
- [ ] 会话已 `close` 或按 `--shutdown` 语义回收；云设备已按约定解绑
- [ ] `device_task_gate.py --strict --json` 与 `evidence_bundle_gate.py --strict --json` 均 0 error
