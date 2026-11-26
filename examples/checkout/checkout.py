"""本地结账示例。报价及支付请求中的金额以整数分计。"""

import json


def yuan(cents):
    return f"{cents // 100}.{cents % 100:02d} 元"


def checkout(subtotal_cents, fee_cents):
    total_cents = subtotal_cents + fee_cents
    confirmation = [
        ("手续费", yuan(fee_cents)),
        ("总计", yuan(total_cents)),
    ]
    payment_request = {"currency": "CNY", "amount_cents": total_cents + fee_cents}
    return confirmation, payment_request


if __name__ == "__main__":
    confirmation, payment_request = checkout(10000, 300)
    for label, amount in confirmation:
        print(f"{label} {amount}")
    print(json.dumps(payment_request, ensure_ascii=False))
