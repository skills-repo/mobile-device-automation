---
name: vision-driven-mobile-automation
description: >-
  纯视觉驱动的 Android / iOS 设备自动化：仅凭截图理解界面，不依赖 DOM 或无障碍标签，
  通过自然语言命令完成点按、滑动、输入、下拉刷新、双指缩放与系统导航。
  触发词："Midscene"、"视觉驱动"、"无选择器"、"截图点按"、"@midscene/android"、"手机 UI 自动化"。
source:
  type: derived
  repo: web-infra-dev/midscene-skills
  path: skills/android-automation/SKILL.md
  version: 1.0.0
  updated: 2026-12-25
  url: https://github.com/web-infra-dev/midscene-skills/blob/main/skills/android-automation/SKILL.md
  upstream: https://skills.sh/web-infra-dev/midscene-skills/android-device-automation
  derives_from: "改编自 web-infra-dev/midscene-skills（android-device-automation 6231 / vitest-midscene-e2e 2373 installs，⭐335，2026-11-05 活跃，MIT）；本地化为同步截图—分析—动作闭环与环境变量门禁。"
metadata:
  author: skills-repo
  category: 移动设备自动化
  difficulty: 进阶
  version: 1.0.0
---

# 视觉驱动移动端自动化（Vision-Driven Mobile Automation）

> 把 AI 变成「看得见屏幕」的手机操作搭档：不依赖 DOM、选择器或无障碍标签，凡是人眼能看到的界面元素都能基于截图完成操作与断言。

## 何时使用

- Android / iOS 应用界面无稳定选择器、混合栈（Flutter / RN / 原生 / 小游戏）或 WebView 嵌套导致元素树不可靠
- 需要用自然语言描述一次跨屏操作（点按、双击、长按、输入、清空、滚动、拖拽、双指缩放、返回/主页/最近任务）
- 需要对可见状态做视觉断言（如「结算页显示订单总额和支付按钮」）
- 需要在无法访问源码或无障碍树的真机上做端到端验收

## 核心闭环（硬性纪律）

1. **绝不后台运行**：每条 Midscene 命令必须同步执行，读完输出（尤其截图）再决定下一步；后台执行会打断「截图→分析→动作」闭环。
2. **一次只跑一条**：不串联多条命令；等待上一条完成、读截图、再决定下一条。
3. **留足推理时间**：涉及视觉定位模型推理与屏幕交互，单条命令常需约 1 分钟，复杂 `act` 可能更久；不要因超时误判失败而重复触发。
4. **主动汇报结果**：任务结束后汇总关键数据、已完成动作、截图与发现，不静默结束在最后一步命令上。

## 执行形态

- Android 以 `npx -y @midscene/android@1` 为入口，iOS 对应 `@midscene/ios@1`；每条 CLI 命令与 MCP 工具一一对应，Agent 充当「大脑」依据截图决策。
- 单次 `act` 调用内可组合点按、双击、长按、输入、清空、任意方向滚动、下拉刷新、拖拽、双指缩放、按键与系统导航。
- 需要视觉定位能力的模型；执行前核验 `MIDSCENE_MODEL_API_KEY`、`MIDSCENE_MODEL_NAME`、`MIDSCENE_MODEL_BASE_URL`、`MIDSCENE_MODEL_FAMILY` 等环境变量（凭视觉定位模型能力，不猜默认配置）。

## 关键约束

- 视觉驱动与元素引用驱动是两条互补路线：需要可复现的 `@refs` 增量 diff 与设备管理时优先 [device-layer-control](../device-layer-control/SKILL.md)；需要跨栈、无选择器视觉定位时用本技能。
- 截图闭环的步数与等待预算应预先记录到设备任务清单，避免无限循环；字段级校验见 [references/visual-loop-budget.md](../../references/visual-loop-budget.md)。
- 涉及支付、验证码、密码与隐私授权时遵守 [references/device-safety-and-compliance.md](../../references/device-safety-and-compliance.md)，不得绕过平台风控或安全机制。

## 交付清单

- [ ] 全流程同步、单条执行，无后台命令或命令串联
- [ ] 视觉模型环境变量已核验，未硬编码密钥
- [ ] 每步基于当前截图决策，断言为可见状态描述
- [ ] 结束时汇总截图证据、动作序列与最终结论
