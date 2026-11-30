# Engineering Harness Review

可安装到 Codex 项目中的 PRD 评审、跨文档核对和任务交接 Skills。当前版本为 `v0.1.0-rc.2`。

## 安装与使用

在目标项目目录安装 PRD 评审和评分所需的两个 Skill。

```sh
npx --yes skills@1.9.0 add https://github.com/rallyivelt-eng/engineering-harness-review/tree/v0.1.0-rc.2 --skill requirements-review engineering-playbook --agent codex --copy --yes
```

在 Codex 中打开目标项目，输入「用 $requirements-review 评审 prd.md」。首轮给出研发就绪评分、逐项扣分依据、业务链路与验收覆盖，以及可按编号回复的问题。完整复评会对照上次报告、负责人决定、新版规则和验收证据。

评审涉及接口、验收表等多份材料并需要交接时，可安装完整组合。

```sh
npx --yes skills@1.9.0 add https://github.com/rallyivelt-eng/engineering-harness-review/tree/v0.1.0-rc.2 --skill engineering-playbook requirements-review documentation-review engineering-handoff --agent codex --copy --yes
```

在 Codex 中调用 `$engineering-playbook`，列出需要一起核对的材料。

## 适用范围

- 支持本地 Markdown、纯文本、CSV 和 JSON。PDF 文本需要本机安装 `pypdf`。扫描页和无法读取的附件会作为材料缺口呈现。
- 飞书适配处理获准读取并保存的 DocxXML 响应，保留版本与块定位。
- 评分和来源校验需要 Python 3.10 或更新版本。正式阶段决定沿用目标项目的授权入口。

## 验证

`verification.json` 记录本版本采用的安装与测试核验项。`SHA256SUMS` 可核对发布文件。

```sh
shasum -a 256 -c SHA256SUMS
```
