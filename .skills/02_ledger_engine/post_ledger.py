import argparse
import csv
import json
import sys
from decimal import Decimal
from pathlib import Path

ACCOUNT_NAMES = {
    "1001": "银行存款",
    "1122": "应收账款",
    "1405": "库存商品",
    "1601": "固定资产",
    "2202": "应付账款",
    "2221": "应交税费",
    "4001": "实收资本",
    "6001": "主营业务收入",
    "6401": "主营业务成本",
    "6602": "管理费用",
}


def main():
    parser = argparse.ArgumentParser(description="过账与试算平衡脚本")
    parser.add_argument("--company", required=True, help="公司目录名，如 parent_co")
    args = parser.parse_args()

    base_dir = Path("workspace") / args.company
    voucher_file = base_dir / "vouchers.json"
    tb_file = base_dir / "trial_balance.csv"

    if not voucher_file.exists():
        print(f"ERR_MISSING_FILE: 找不到凭证文件 {voucher_file}")
        sys.exit(1)

    with open(voucher_file, "r", encoding="utf-8") as f:
        vouchers = json.load(f)

    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")
    ledger = {}

    for v in vouchers:
        v_debit = Decimal("0.00")
        v_credit = Decimal("0.00")
        is_ic = bool(v.get("is_intercompany", False))

        for entry in v.get("entries", []):
            code = str(entry["account_code"])
            debit = Decimal(str(entry.get("debit", 0)))
            credit = Decimal(str(entry.get("credit", 0)))

            v_debit += debit
            v_credit += credit

            if code not in ledger:
                ledger[code] = {
                    "debit": Decimal("0.00"),
                    "credit": Decimal("0.00"),
                    "ic_debit": Decimal("0.00"),
                    "ic_credit": Decimal("0.00"),
                }

            ledger[code]["debit"] += debit
            ledger[code]["credit"] += credit
            if is_ic:
                ledger[code]["ic_debit"] += debit
                ledger[code]["ic_credit"] += credit

        if v_debit != v_credit:
            print(f"ERR_UNBALANCED: 凭证 {v.get('voucher_id')} 借贷不平！借方={v_debit}, 贷方={v_credit}")
            sys.exit(1)

        total_debit += v_debit
        total_credit += v_credit

    if total_debit != total_credit:
        print(f"ERR_UNBALANCED: 总账借贷不平！总借方={total_debit}, 总贷方={total_credit}")
        sys.exit(1)

    with open(tb_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["account_code", "account_name", "debit_total", "credit_total", "net_balance", "ic_net_balance"])
        for code in sorted(ledger.keys()):
            d = ledger[code]["debit"]
            c = ledger[code]["credit"]
            ic_d = ledger[code]["ic_debit"]
            ic_c = ledger[code]["ic_credit"]
            # 净余额约定：借方正数，贷方负数，方便后续合并抵消
            net_bal = d - c
            ic_net_bal = ic_d - ic_c
            writer.writerow([
                code,
                ACCOUNT_NAMES.get(code, "未知科目"),
                f"{d:.2f}",
                f"{c:.2f}",
                f"{net_bal:.2f}",
                f"{ic_net_bal:.2f}",
            ])

    print(f"SUCCESS: 过账完成，共处理 {len(vouchers)} 张凭证，总发生额 {total_debit:.2f}，试算平衡！已输出至 {tb_file}")


if __name__ == "__main__":
    main()
