# Engineering Harness Review

用于 Codex 的工程评审 Skills。产品、研发和测试可以先评审一份 PRD，也可以把接口说明、验收表和负责人决定放在一起核对，再凭同一份报告开展复评或任务交接。

[在 Skills.sh 浏览](https://www.skills.sh/rallyivelt-eng/engineering-harness-review) · [固定版本 v0.1.0-rc.2](https://github.com/rallyivelt-eng/engineering-harness-review/tree/v0.1.0-rc.2)

## 选择 Skill

| Skill | 什么时候用 | 会拿到什么 |
| --- | --- | --- |
| [`requirements-review`](skills/requirements-review/SKILL.md) | 首审已有 PRD，或核对新版落实了哪些反馈 | 首审给出研发就绪评分、逐项扣分依据、正常与异常链路、验收覆盖和编号问题。复审沿用原问题编号，逐项核对产品决定、修订条款和验收依据。 |
| [`engineering-playbook`](skills/engineering-playbook/SKILL.md) | 要求可复核的 PRD 评分，或要把多份材料和多项评审职责放进同一份报告 | 固定评审材料和评分口径，校验快照、原文引文与计分，输出总分或区间、材料覆盖和阻断依据。 |
| [`documentation-review`](skills/documentation-review/SKILL.md) | 需要核对 PRD、接口规则、设计或验收材料是否一致 | 指出互相冲突、过期或缺少依据的陈述，分别引用材料中的规则与适用版本。 |
| [`engineering-handoff`](skills/engineering-handoff/SKILL.md) | 恢复暂停的任务，确认已有测试能否复用，或接续一份旧报告 | 说明当前提交或制品、已有验证依据、未决事项和下一步。 |

## 安装

准备 Codex、Git、Node.js 22.20 或更新版本，以及 Python 3.10 或更新版本。在要评审的目标项目目录执行安装。

**只做 PRD 首审和复评**，一起安装评审入口和配套评分工具。

```sh
npx --yes skills@1.9.0 add https://github.com/rallyivelt-eng/engineering-harness-review/tree/v0.1.0-rc.2 \
  --skill requirements-review engineering-playbook --agent codex --copy --yes
```

**同时做跨文档评审和交接**，安装四个 Skill。

```sh
npx --yes skills@1.9.0 add https://github.com/rallyivelt-eng/engineering-harness-review/tree/v0.1.0-rc.2 \
  --skill engineering-playbook requirements-review documentation-review engineering-handoff \
  --agent codex --copy --yes
```

安装后用 Codex 打开目标项目并开启新会话。命令按标签固定版本。要将已有项目固定到 RC2，可在该项目重新运行相应安装命令。

## 使用示例

### 评审一份 PRD

```text
用 $requirements-review 评审 docs/prd.md。
核对业务规则、跨系统交接、异常后的终态及验收覆盖。
```

首轮报告先给出就绪结论和评分，再列逐项依据、流程与验收检查、可按编号回复的问题。

### 核对 PRD、接口策略和验收表

```text
用 $engineering-playbook 做单轮评审与交接。
必审 docs/prd.md、docs/policy.json 和 docs/acceptance.csv。
找出同一场景下有冲突的规则，引用原文位置，并说明交付前要确认什么。
```

例如 PRD 规定取消预约时归还名额，接口策略规定取消后仍占用名额，报告会指出这一冲突和受影响的验收用例。若业务规则与接口一致、缺的是用例，则会指出验收缺口。

### 复评新版或接续任务

```text
用 $requirements-review 完整复评 docs/prd-v2.md。
对照上次报告和负责人答复，逐条检查原问题是否已落实到业务规则和验收。
```

复评沿用原问题编号。已答复的产品决定、写入新版的规则、已有验收证据分别核对。完整复评会重新计分，并在评分口径和范围可比时解释分差。

要恢复已暂停的任务，可要求 `$engineering-handoff` 核对指定候选、测试回执、先前决定和下一步。

## 怎么读首审报告

1. **结论和覆盖。** 报告绑定材料版本，显示 100 分制总分或区间、已核材料和关键阻断项。
2. **逐项评分。** 每项给出实得分、满分、扣分、原文位置和理由。校验器使用原文快照和评分表复算。缺少校验条件时，报告会标明评分未校验。
3. **流程与验收。** 把需求条款、触发场景、可观察结果和已有验收放在同一行。正常流程和重要的失败、取消、重试及并发场景都能追溯。

| 需求条款 | 触发场景与预期 | 验收状态 |
| --- | --- | --- |
| R1 预订成功 | 剩一个名额时提交，显示确认编号，余量变为 0。 | 已覆盖，由 AC-1 复核。 |
| R2 取消归还 | 取消本人已确认的预订，显示已取消，余量加一。 | 缺失，已读材料没有对应验收用例。 |
| R3 超时恢复 | 提交超时且没有确认记录，结果应以异常处理表为准。 | 待核，需取得该版本的异常处理表。 |

报告底部按严重度列出问题。每个问题包含出处、触发场景、实际影响和需要决定的事项。

## 材料与边界

- 直接处理本地 Markdown、纯文本、CSV 和 JSON。PDF 文本提取需要本机安装 `pypdf`。扫描页和无法读取的附件会作为材料缺口呈现。
- 飞书适配器接收获准读取并保存的 DocxXML 响应，保留版本、源块和表格位置。
- 阶段放行、决定归档和修改源文档沿用目标项目的授权入口。报告依据固定在本次读取材料，版本变化后应重核受影响的结论。

## 验证与源码

`verification.json` 记录 RC2 的干净安装、脚本回归和合成 PRD 首审验证。可从仓库根目录核对当前文件摘要。

```sh
shasum -a 256 -c SHA256SUMS
```
