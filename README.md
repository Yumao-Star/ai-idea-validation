# ai-idea-validation

把「AI 点子验证工作流」打包成 Claude Code Skill：**三维度重写下指令 → 立项 Proposal → 跨模型元评审 → 快速实验**。

解决一个常见问题：AI 几秒钟就能给你十几个"听着靠谱"的点子，但真去做，大多跑不通——因为大模型天性是**求稳求平均**，给的是最保险的标准答案；而且它分不清 *plausible*（听着合理）和 *promising*（值得做）。

> 方法论整理自知识视频《正儿八经的知识 EP03》（作者：Y歪叫授，抖音号 88109760786，2026-11-03 发布）。本仓库为学习笔记与工程化封装，非官方内容。

## 安装

```bash
git clone https://github.com/<your-name>/ai-idea-validation ~/.claude/skills/ai-idea-validation
```

（Windows：克隆到 `C:\Users\<你>\.claude\skills\ai-idea-validation`。）

Claude Code 会在匹配的场景自动加载；也可直接说"用 ai-idea-validation 过一遍这个选题"。

## 它做什么

1. **重写指令（三维度）**
   - 高度：目标往上提一层（"修这次闪退"→"以后别再闪退"）
   - 深度：不让 AI 扮演专家，改问"顶尖的人会用什么数据/工具/方法？直接调用"；可加"不讲理的极限目标"
   - 广度：名词换动词（"做 PPT"→"让一群很忙的人 20 分钟内看懂前因后果、当场拍板"）
2. **写立项 Proposal**：解决什么问题 / 用什么方法 / 实验怎么跑 / 风险自评
3. **元评审**：换一个模型、干净上下文，只审四件事——可行性、撞车（撞哪几篇）、最容易死的环节、最省钱的测试
4. **快速实验**：给出一张可立即执行的"最小验证卡"

## 目录结构

```
SKILL.md                      # 技能主文件（工作流指令）
references/
  method.md                   # 完整方法论笔记（3 个原因 + 3 个维度 + 验证 3 步，含证据出处）
  prompt-templates.md         # 8 个可直接复制的提示词模板
scripts/
  meta_review.py              # 调用第二个模型做元评审（Anthropic 兼容端点）
```

## meta_review.py 用法

```bash
python scripts/meta_review.py --proposal proposal.md --refs paper1.txt paper2.txt --out review.md
```

环境变量（可选）：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `META_REVIEW_BASE_URL` | `http://127.0.0.1:15721` | 任意 Anthropic 兼容端点；默认是本地 CC Switch 代理 |
| `META_REVIEW_API_KEY` | `ANTHROPIC_AUTH_TOKEN` 或 `PROXY_MANAGED` | API Key |
| `META_REVIEW_MODEL` | `claude-sonnet-4-6` | 评审模型 |
| `META_REVIEW_MAX_TOKENS` | `8000` | 输出上限（推理型模型会消耗较多 token，过小会没有正文） |

没有第二模型？技能里附了"红队评审"兜底提示词（模板 7），但请注意单模型自评有虚高局限。

## 设计原则

- 生成与评审分家：写方案的模型不给自己打分
- 整篇原文优先：判断"有没有人做过"靠全文，不靠摘要
- 每个点子都必须附一条"最便宜的验证方式"
- 好点子是试出来的

## License

代码与文档均以 [MIT License](LICENSE) 授权。
方法论内容整理自原视频（作者：Y歪叫授），转载/复用相关知识内容请注明出处。
