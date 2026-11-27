# codex-feature-delivery

[English](README.md) · 简体中文

在一个 Codex 聊天里确定交付边界，并让验收结论对应到可复跑的结果。下面三个快照使用同一笔虚构订单，商品 100 元，手续费 3 元。

| 页面总额 | 支付请求金额 | 审核结论 |
| --- | --- | --- |
| 103 元（`demo-base`，仅显示总计） | 10300 分 | 基线成立 |
| 103 元（`demo-candidate`，手续费已单列） | 10600 分 | 失败，模拟支付重复计入手续费 |
| 103 元（`demo-fixed`，手续费已单列） | 10300 分 | 通过，4 项本地检查均通过 |

> $feature-delivery 在结账确认页单列手续费。订单金额和支付请求必须与改动前一致。这次做到本地验收，先给我方案。

[安装 Skill](#安装-skill) · [复跑案例](#复跑案例)

## 安装 Skill

在已克隆的仓库根目录执行对应命令。只复制 Skill 目录。已有同名 Skill 时，先确认是否需要替换。

macOS / Linux

```bash
mkdir -p "$HOME/.agents/skills" && cp -R skills/feature-delivery "$HOME/.agents/skills/"
```

Windows PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME/.agents/skills" | Out-Null; Copy-Item -Recurse "skills/feature-delivery" "$HOME/.agents/skills/"
```

新开一个 Codex 项目聊天，输入上面的调用示例。「只给方案」在方案处结束。「先给方案」等待确认后继续。边界清楚的已复现小修可以要求直接做到本地验收。[Codex Skills 文档](https://developers.openai.com/codex/skills)

## 复跑案例

需要 Git 和 Python 3，只用标准库和本地模拟支付。以下命令从仓库根目录执行，两个工作树放在旁边的空目录中。如系统提供的是 `python3`，将命令中的 `python` 替换为 `python3`。

```bash
git worktree add --detach ../checkout-candidate demo-candidate
git worktree add --detach ../checkout-fixed demo-fixed
python -m unittest discover -s ../checkout-candidate/examples/checkout -v
python -m unittest discover -s ../checkout-fixed/examples/checkout -v
```

候选版预期以退出码 1 结束，只有非零手续费的请求断言失败。修复版预期以退出码 0 结束。候选版的错误为人工植入。查看 [复跑过程与实测结果](examples/checkout/WALKTHROUGH.md)。

## 审核如何工作

业务规则、授权范围和交付终点由用户决定。展示与支付共享同一个合计时，页面可能显示正确，请求出口仍可能发出错误金额。直接核对出口数据可以发现这种差异。复核发现问题后，执行者用同一失败输入修复并复跑相关检查。

单会话的实现者和复核者共享上下文，交付记录标为「同会话自审」。用户要求独立复核而当前环境缺少独立复核者时，状态停在「待独立复核」。[行为验收题和运行记录](evals/scenarios.md) 记录真实运行进度。

## 完整工作流

```mermaid
flowchart TD
    start["调用 $feature-delivery"]
    base["A 找到真实入口并记录基线"]
    mode{"用户授权到哪一步？"}
    only["交付方案和验收条件后停止"]
    plan["给出方案并等待确认"]
    route{"是否要求双模型交付？"}
    config{"能否使用两个不同模型及所选设置？"}
    blocked["停在编码前并说明解阻条件"]
    assign["A 将获批范围交给 B 并保留 B 的会话标识"]
    normal["主会话直接实现或委派一个获准的执行者"]
    unknown{"是否有影响正确性的未知点？"}
    probe["执行者用小检查验证假设并依据输出调整"]
    build["实现、测试并报告差异和证据"]
    review["复核者检查差异和现有证据覆盖范围"]
    challenge["复核者亲自验证一个可能推翻结论的输入"]
    result{"验收结果如何？"}
    feedback["将输入、期望和实际结果交回同一执行者"]
    fix["原执行者完成修复"]
    retest["复核者复跑原失败输入和相关测试"]
    deliver["在授权终点逐项报告通过、失败或未验证并附证据"]
    start --> base
    base --> mode
    mode -->|"只给方案"| only
    mode -->|"先给方案"| plan
    plan -->|"用户确认后"| route
    mode -->|"已授权实施"| route
    route -->|"是"| config
    route -->|"否"| normal
    config -->|"不可用或启动失败"| blocked
    config -->|"就绪"| assign
    assign --> unknown
    normal --> unknown
    unknown -->|"有"| probe
    unknown -->|"无"| build
    probe --> build
    build --> review
    review --> challenge
    challenge --> result
    result -->|"有可修复的偏差"| feedback
    feedback --> fix
    fix --> retest
    retest --> result
    result -->|"通过或剩余检查受阻"| deliver
```

双模型模式由 B 实现，A 审核并亲自验收。需要改变业务规则或获批范围时，由用户决定。同一会话实现和复核时，记录为「同会话自审」。用户要求独立复核且当前无人可复核时，交付停在「待独立复核」。

## 双模型交付

在客户端先选主会话（A）的模型和思考程度。然后在调用中填写编码子代理（B）的模型与思考程度，例如在支持这组配置的环境中：

> $feature-delivery 双模型交付。A 用当前会话的 gpt-6.2-astra，高思考；B 用 gpt-6.2-sol，中等思考。先给方案。需求是单列手续费，订单金额和支付请求保持原值。

「双模型交付」要求不同模型。A 负责方案和复验，B 负责写代码和返工。当前宿主无法调用所选模型或设置指定思考程度时，交付停在编码前。普通的直接小修继续使用原入口。
