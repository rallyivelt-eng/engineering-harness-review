# Engineering Harness Review RC1

单轮跨文档评审、研发就绪评分与任务交接的 RC1 发布候选。

## 安装

从目标项目目录执行。

```sh
npx --yes skills@1.9.0 add rallyivelt-eng/engineering-harness-review --skill engineering-playbook requirements-review documentation-review engineering-handoff --agent codex --copy --yes
```

在 Codex 中调用 `$engineering-playbook`，列出必审的 PRD、JSON 策略和验收 CSV，要求单轮完成冲突核对、就绪评分和交接。该入口先给总结，再给原文定位与下一步。

## 适用范围

- 本地 Markdown、纯文本、CSV 和 JSON 通过跨文档或专项检查。
- 提取 PDF 文本需要本机 Python 环境中的 `pypdf`。图片页保留为材料缺口。
- 飞书适配使用已获授权并保存的 DocxXML 读取响应，候选保留版本与块定位。当前验证依据为合成响应。
- 校验脚本需要 Python 3.10 或更新版本。项目的正式阶段和记录沿用原有授权入口。

## 验收材料

`verification.json` 保存盲测的文件摘要、断言及校验回执。`SHA256SUMS` 用于核对候选文件，安装测试采用相同 Skill 文件。
