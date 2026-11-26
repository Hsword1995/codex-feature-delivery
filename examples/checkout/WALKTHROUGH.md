# 结账案例复跑

订单固定输入为 `checkout(10000, 300)`，以整数分传入商品金额和手续费。`checkout` 同时返回确认页明细和模拟支付请求。脚本直接打印这两份结果，无需账号。

从仓库根目录运行 README 的工作树命令。运行脚本查看请求出口，测试则用完全相同的断言核对候选版和修复版。

```bash
git worktree add --detach ../checkout-base demo-base
python examples/checkout/checkout.py
python ../checkout-base/examples/checkout/checkout.py
python ../checkout-candidate/examples/checkout/checkout.py
python ../checkout-fixed/examples/checkout/checkout.py
```

## 干净克隆实测

在新目录用 `git clone --no-local` 克隆，再执行工作树命令及 `python3 -m unittest discover -s ../checkout-<快照>/examples/checkout -v`，其中 `<快照>` 分别为 `base`、`candidate` 和 `fixed`。

- `demo-base` 打印 `总计 103.00 元` 和 `{"currency": "CNY", "amount_cents": 10300}`。3 项基线检查通过，退出码 0。
- `demo-candidate` 打印 `手续费 3.00 元`、`总计 103.00 元` 和 `{"currency": "CNY", "amount_cents": 10600}`。4 项检查中仅 `test_payment_with_fee` 失败，输出 `AssertionError: 10600 != 10300`，退出码 1。
- `demo-fixed` 打印相同的两行确认明细，支付请求为 `{"currency": "CNY", "amount_cents": 10300}`。4 项检查全部通过，退出码 0。用 `cmp` 核对候选版和修复版测试文件，退出码 0。

候选版新增手续费明细时还在请求出口人为加入了 `total_cents + fee_cents`。由于 `total_cents` 已含手续费，只有非零手续费的订单金额会偏离基线。修复版恢复从报价直接取合计，仍展示手续费明细。可用 `git diff demo-candidate demo-fixed -- examples/checkout/checkout.py` 查看修复。
