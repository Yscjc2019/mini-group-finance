import csv
import sys
from decimal import Decimal
from pathlib import Path

def read_tb(company):
    path = Path("workspace") / company / "trial_balance.csv"
    if not path.exists():
        print(f"ERR_MISSING_TB: 缺少 {company} 的试算平衡表，请先完成单体结账！")
        sys.exit(1)
    data = {}
    with open(path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            data[row["account_code"]] = {
                "name": row["account_name"],
                "net": Decimal(row["net_balance"]),
                "ic_net": Decimal(row["ic_net_balance"]),
            }
    return data

def main():
    companies = ["parent_co", "sub_a"]
    tbs = {c: read_tb(c) for c in companies}

    all_codes = sorted(set(tbs["parent_co"].keys()) | set(tbs["sub_a"].keys()))
    names = {}
    for c in companies:
        for code, info in tbs[c].items():
            names[code] = info["name"]

    # 汇总单体余额与关联方余额
    agg_net = {code: Decimal("0.00") for code in all_codes}
    agg_ic = {code: Decimal("0.00") for code in all_codes}

    for c in companies:
        for code, info in tbs[c].items():
            agg_net[code] += info["net"]
            agg_ic[code] += info["ic_net"]

    # 校验内部往来（应收1122 + 应付2202 的关联方净额之和应为 0）
    ic_ar_ap = agg_ic.get("1122", Decimal("0.00")) + agg_ic.get("2202", Decimal("0.00"))
    if ic_ar_ap != Decimal("0.00"):
        print(f"ERR_IC_MISMATCH: 集团内部往来对账不平！应收+应付关联差额 = {ic_ar_ap}")
        sys.exit(1)

    # 计算抵消分录（借方为正，贷方为负；抵消即取关联方净额的相反数）
    eliminations = {code: Decimal("0.00") for code in all_codes}
    
    # 1. 抵消内部应收应付
    eliminations["1122"] = -agg_ic.get("1122", Decimal("0.00"))
    eliminations["2202"] = -agg_ic.get("2202", Decimal("0.00"))

    # 2. 抵消内部销售收入（母公司卖给子公司的内部收入）
    ic_rev = agg_ic.get("6001", Decimal("0.00")) # 贷方为负数，如 -150000
    eliminations["6001"] = -ic_rev              # 借方抵消 +150000

    # 3. 内部成本与存货未实现毛利抵消
    # 集团整体视角的内部销售原成本（母公司结转的内部成本，借方为正数，如 +100000）
    parent_ic_cost = tbs["parent_co"].get("6401", {}).get("ic_net", Decimal("0.00"))
    # 子公司留存在库存商品里的内部采购净额（借方为正数，如 +90000）
    sub_ic_inv = tbs["sub_a"].get("1405", {}).get("net", Decimal("0.00"))
    # 集团合并口径下，内部交易抵消的成本与存货未实现利润
    eliminations["1405"] = -(sub_ic_inv * (Decimal("1.00") - parent_ic_cost / (-ic_rev))) if ic_rev != 0 else Decimal("0.00")
    eliminations["6401"] = -(eliminations["6001"] + eliminations["1405"])

    report_path = Path("workspace/group_reports/consolidated_report.md")
    lines = [
        "# 集团合并试算平衡与抵消明细表",
        "",
        "| 科目代码 | 科目名称 | 母公司净额 | 子公司A净额 | 合并前加总 | 内部抵消分录 | 集团合并最终数 |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: |"
    ]

    check_sum = Decimal("0.00")
    for code in all_codes:
        p_val = tbs["parent_co"].get(code, {}).get("net", Decimal("0.00"))
        s_val = tbs["sub_a"].get(code, {}).get("net", Decimal("0.00"))
        sum_val = agg_net[code]
        elim_val = eliminations[code]
        final_val = sum_val + elim_val
        check_sum += final_val
        lines.append(f"| {code} | {names[code]} | {p_val:,.2f} | {s_val:,.2f} | {sum_val:,.2f} | {elim_val:,.2f} | **{final_val:,.2f}** |")

    lines.append("")
    lines.append(f"- **合并后总借贷校验差额**：`{check_sum:.2f}`（0.00 表示完全平衡）")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"SUCCESS: 集团合并报表已生成至 {report_path}，合并校验差额为 {check_sum:.2f}")

if __name__ == "__main__":
    main()
