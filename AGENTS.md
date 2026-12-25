# AGENTS.md — mobile-device-automation 使用指引

## 加载顺序

1. 先读 [SKILL.md](SKILL.md) 的路由表，按「目标形态 / 交互信号 / 设备归属」三问定位路线，不要一次性加载全部子技能与 playbook。
2. 选型与权衡决策 → 按需读 [references/](references/) 对应篇目。
3. 具体执行动作 → 调用 [skills/](skills/) 下的单个子技能。
4. 任务清单与证据包校验 → 用 [scripts/](scripts/) 两个脚本；输入模板从 [assets/](assets/) 复制。

## 工作纪律

- 先 `list-devices` 读取 `platform` / `kind` / `runtimeKind` / `foldable` 再分流；真机流程不得用于模拟器，云端流程不得假设本地 Android SDK。
- 视觉驱动同步、单条执行：绝不后台运行、绝不串联命令；动作后读截图再决定下一步；等待用 `wait stable` / `--settle`，不用 `sleep`。
- 只读断言只用 `wait text "..."` / `is` / `get` / `find text "..." exists`；裸 `find` 会点击。
- 安装/重装/卸载用设备层 `install` / `reinstall` / `uninstall`，不绕过会话改打裸 `adb` / `hdc` / `bm`。
- 延迟工具 schema（如 `gesture-pinch`）在首次调用前加载；回收设备服务用 `devices: [...]` 限定作用域。
- 不可逆动作先确认停止边界；密码、验证码、支付信息要求用户在设备端输入；遇 `UNAUTHORIZED` / `DAEMON_POLICY_DENIED` 或风控拦截即停，不绕过。
- 归档前跑 `scripts/device_task_gate.py --strict --json` 与 `scripts/evidence_bundle_gate.py --strict --json`。

## 子技能回链

在 `skills/<name>/SKILL.md` 中引用 L2 playbook 或脚本必须用相对深度 `../../references/x.md`、`../../scripts/x.py`，禁止写 `references/x.md`（会从子技能目录解析到不存在的路径）。

## 协作与边界

- iOS / Flutter / React Native 应用开发与设备矩阵 QA → `skills-repo/mobile-developer`。
- 浏览器自动化与 Web E2E → `skills-repo/ai-fullstack-engineer`；软件测试方法论 → `skills-repo/software-tester`。
- 商店增长与订阅变现 → `skills-repo/app-growth-monetization`；隐私合规与安全审计 → `skills-repo/security-guardian`。
- 本库只做移动设备自动化的方法论与字段级门禁，不做反检测、风控对抗、群控刷单或真实设备授权操作。
