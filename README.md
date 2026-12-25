# 移动设备自动化工程师（mobile-device-automation）

> 移动设备自动化与手机 GUI Agent 工程技能库（superpower Level A）：设备发现与模拟器/真机供应、统一设备层 `@refs` 闭环、视觉驱动无选择器操作、云真机驱动与诊断取证。

把 AI 助手变成能安全操作真机、模拟器与云设备的搭档：先按 `list-devices` 判目标形态，再选设备层或视觉闭环，最后用可复算的证据包收口。四个子技能均改编自公开社区 agent skills，全部 `derived`；仅提供方法论与确定性门禁，不替代真机授权、平台风控判定与真实设备操作。

## 安装

```bash
# 整库安装（推荐）：拿到路由层 + 全部 references/scripts/assets
npx skills add skills-repo/mobile-device-automation

# 单技能安装：只要某一个细粒度能力
npx skills add skills-repo/mobile-device-automation@device-layer-control
npx skills add skills-repo/mobile-device-automation@vision-driven-mobile-automation
npx skills add skills-repo/mobile-device-automation@simulator-emulator-provisioning
npx skills add skills-repo/mobile-device-automation@cloud-device-farm-qa
```

## 技能清单

| 子技能 | 覆盖 | 来源 |
|--------|------|------|
| `device-layer-control` | 统一设备层 `agent-device` CLI/MCP/Node API、`@refs` 快照与增量 diff、`press/click/fill/scroll/back --settle`、只读断言、包安装/重装/卸载、`close`/`--shutdown` 生命周期 | derived ← `callstack/agent-device`（agent-device 23674 / ios-simulator 8518 installs，⭐5887，2026-12-25 活跃，MIT） |
| `vision-driven-mobile-automation` | Midscene 纯视觉截图驱动 Android/iOS、自然语言 `act` / `assert`、同步单条闭环纪律与视觉模型环境变量门禁 | derived ← `web-infra-dev/midscene-skills`（android-device-automation 6231 / vitest-midscene-e2e 2373 installs，⭐335，2026-11-05 活跃，MIT） |
| `simulator-emulator-provisioning` | `list-devices` 设备发现、iOS Simulator 与 AVD 启动、物理 iPhone USB/CoreDevice 信任、TV / 折叠屏 / HarmonyOS 目标、延迟工具 schema 先行 | derived ← `software-mansion/argent`（argent-targets 2829 / argent-ui-testing 2847 / argent-create-e2e 12108 installs，⭐3440，2026-12-23 活跃，Apache-2.0） |
| `cloud-device-farm-qa` | 云 Android 模拟器安装 APK/启动/终止并收集崩溃报告、点按/UI 树/截图/录屏、logcat 与 CPU/内存/电量、HAR 抓包与代理域名管控、`detach-emulator` | derived ← `limrun-inc/skills`（limrun-android-emulator 44995 / limrun-ios-simulator 49334 / limrun-detox-testing 49264 / limrun-maestro-testing 47348 installs，⭐3，2026-12-24 活跃，MIT） |

## 架构（superpower Level A）

```
SKILL.md          L1 路由层（唯一入口）
references/       L2 深层 playbook（4 篇，按需加载）
skills/           L3 细粒度子技能（4 个，可单独安装）
scripts/          L4 确定性门禁脚本（2 个，带 --selfcheck）
assets/           L5 可复用模板（3 个）
```

四篇 references 主题：设备目标矩阵与工具选型、视觉循环与步数预算、设备验证与证据采集、安全与合规边界。

## 确定性脚本

```bash
python3 scripts/device_task_gate.py --help
python3 scripts/device_task_gate.py --input assets/device-task-manifest.example.json --strict --json
python3 scripts/device_task_gate.py --selfcheck --json
python3 scripts/evidence_bundle_gate.py --help
python3 scripts/evidence_bundle_gate.py --input assets/evidence-bundle.example.json --strict --json
python3 scripts/evidence_bundle_gate.py --selfcheck --json
```

脚本只做任务清单与证据包的字段级、预算级与授权边界校验，不联网、不调用设备 CLI、不修改系统信任或代理设置。

## 边界

- iOS / Flutter / React Native 应用开发、设备矩阵真机 QA 与商店提审 → `skills-repo/mobile-developer`
- 浏览器自动化与 Web E2E → `skills-repo/ai-fullstack-engineer`；软件测试方法论 → `skills-repo/software-tester`
- 商店增长、ASO 与订阅变现 → `skills-repo/app-growth-monetization`
- 隐私合规与安全审计 → `skills-repo/security-guardian`

## 来源与授权

子技能全部改编自公开 agent skills，来源 URL 与上游路径见各子技能 `source` 字段；上游路径已用 `gh api repos/<o>/<r>/git/trees/HEAD?recursive=1` 实测（含 `software-mansion/argent` 索引态路径漂移校正为 `packages/skills/skills/argent-targets/SKILL.md`）。采用 MIT 许可证；改编为本地化重写方法论并保留来源标注，未复制上游大数据文件。

## 合规声明

不做反检测、模拟器指纹伪装、风控对抗、验证码破解、群控刷单或绕过系统信任机制；密码、设备锁屏密码、支付信息与 2FA 验证码要求用户在设备端输入，不进对话、任务清单或日志。截图与 HAR 归档前脱敏，云设备代理与抓包仅用于自有应用与自有测试环境。
