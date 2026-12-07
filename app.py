import json
import subprocess
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Agent+Skill 集团财务驾驶舱", page_icon="📊", layout="wide")

def run_cmd(cmd_list):
    return subprocess.run(cmd_list, capture_output=True, text=True)

def reset_all_healthy():
    pd.DataFrame([
        ["DOC001", "2026-12-01", "股东A", "收到股东投资款存入银行", 1000000, 0],
        ["DOC002", "2026-12-02", "外部供应商甲", "采购一批电子产品入库，款项暂欠", 300000, 0],
        ["DOC003", "2026-12-03", "外部客户乙", "销售一批电子产品，收到银行转账", 200000, 120000],
        ["DOC004", "2026-12-04", "Sub_A", "向旗下子公司Sub_A销售一批货物，款项暂挂应收账款", 150000, 100000],
    ], columns=["doc_id", "date", "counterparty", "description", "amount", "cost_amount"]).to_csv("workspace/parent_co/raw_docs.csv", index=False)

    pd.DataFrame([
        ["SUB001", "2026-12-01", "Parent_Co", "收到母公司投入的注册资本金存入银行", 500000, 0],
        ["SUB002", "2026-12-04", "Parent_Co", "向母公司Parent_Co采购一批货物入库，款项暂欠", 150000, 0],
        ["SUB003", "2026-12-05", "外部客户丙", "将上述从母公司购入的货物对外销售40%，收到银行转账", 80000, 60000],
    ], columns=["doc_id", "date", "counterparty", "description", "amount", "cost_amount"]).to_csv("workspace/sub_a/raw_docs.csv", index=False)

    p_vouchers = [
        {"voucher_id": "V001", "date": "2026-12-01", "summary": "收到股东投资款存入银行", "is_intercompany": False, "counterparty": "股东A", "entries": [{"account_code": "1001", "debit": 1000000.0, "credit": 0.0}, {"account_code": "4001", "debit": 0.0, "credit": 1000000.0}]},
        {"voucher_id": "V002", "date": "2026-12-02", "summary": "采购一批电子产品入库，款项暂欠", "is_intercompany": False, "counterparty": "外部供应商甲", "entries": [{"account_code": "1405", "debit": 300000.0, "credit": 0.0}, {"account_code": "2202", "debit": 0.0, "credit": 300000.0}]},
        {"voucher_id": "V003", "date": "2026-12-03", "summary": "销售一批电子产品，收到银行转账", "is_intercompany": False, "counterparty": "外部客户乙", "entries": [{"account_code": "1001", "debit": 200000.0, "credit": 0.0}, {"account_code": "6001", "debit": 0.0, "credit": 200000.0}, {"account_code": "6401", "debit": 120000.0, "credit": 0.0}, {"account_code": "1405", "debit": 0.0, "credit": 120000.0}]},
        {"voucher_id": "V004", "date": "2026-12-04", "summary": "向旗下子公司Sub_A销售一批货物，款项暂挂应收账款", "is_intercompany": True, "counterparty": "Sub_A", "entries": [{"account_code": "1122", "debit": 150000.0, "credit": 0.0}, {"account_code": "6001", "debit": 0.0, "credit": 150000.0}, {"account_code": "6401", "debit": 100000.0, "credit": 0.0}, {"account_code": "1405", "debit": 0.0, "credit": 100000.0}]},
    ]
    s_vouchers = [
        {"voucher_id": "SV001", "date": "2026-12-01", "summary": "收到母公司投入的注册资本金存入银行", "is_intercompany": True, "counterparty": "Parent_Co", "entries": [{"account_code": "1001", "debit": 500000.0, "credit": 0.0}, {"account_code": "4001", "debit": 0.0, "credit": 500000.0}]},
        {"voucher_id": "SV002", "date": "2026-12-04", "summary": "向母公司Parent_Co采购一批货物入库，款项暂欠", "is_intercompany": True, "counterparty": "Parent_Co", "entries": [{"account_code": "1405", "debit": 150000.0, "credit": 0.0}, {"account_code": "2202", "debit": 0.0, "credit": 150000.0}]},
        {"voucher_id": "SV003", "date": "2026-12-05", "summary": "将上述从母公司购入的货物对外销售40%，收到银行转账", "is_intercompany": False, "counterparty": "外部客户丙", "entries": [{"account_code": "1001", "debit": 80000.0, "credit": 0.0}, {"account_code": "6001", "debit": 0.0, "credit": 80000.0}, {"account_code": "6401", "debit": 60000.0, "credit": 0.0}, {"account_code": "1405", "debit": 0.0, "credit": 60000.0}]},
    ]
    Path("workspace/parent_co/vouchers.json").write_text(json.dumps(p_vouchers, ensure_ascii=False, indent=2), encoding="utf-8")
    Path("workspace/sub_a/vouchers.json").write_text(json.dumps(s_vouchers, ensure_ascii=False, indent=2), encoding="utf-8")
    run_cmd(["python3", ".skills/02_ledger_engine/post_ledger.py", "--company", "parent_co"])
    run_cmd(["python3", ".skills/02_ledger_engine/post_ledger.py", "--company", "sub_a"])
    run_cmd(["python3", ".skills/03_ic_eliminator/consolidate.py"])

st.title("📊 Agent + Skill 迷你集团财务与合并报表驾驶舱")
st.caption("无需打开代码编辑器 | 直观体验「AI 推理记账 + 确定性引擎算账 + 异常拦截 + 集团合并抵消」全流程")

with st.sidebar:
    st.header("🧠 系统架构图谱")
    st.info("**Agent A（单体核算）**：读单推理 -> 调 `post_ledger.py` 校验\n\n**Agent B（集团合并）**：跨账套稽核 -> 调 `consolidate.py` 抵消")
    st.divider()
    st.header("🧪 阶段四：异常压力测试台")

    if st.button("⚠️ 测试1：注入内部往来对账差异", use_container_width=True):
        df_sub = pd.read_csv("workspace/sub_a/raw_docs.csv")
        df_sub.loc[df_sub["doc_id"] == "SUB002", "amount"] = 130000
        df_sub.to_csv("workspace/sub_a/raw_docs.csv", index=False)
        v_path = Path("workspace/sub_a/vouchers.json")
        v_data = json.loads(v_path.read_text(encoding="utf-8"))
        for v in v_data:
            if "采购" in v.get("summary", ""):
                for e in v["entries"]:
                    if e["debit"] > 0: e["debit"] = 130000.0
                    if e["credit"] > 0: e["credit"] = 130000.0
        v_path.write_text(json.dumps(v_data, ensure_ascii=False, indent=2), encoding="utf-8")
        st.warning("已篡改子公司采购额为 130,000（差 2 万）！请去 Tab 3 点「⚡ 一键全集团自动跑批」看拦截效果！")

    if st.button("🚨 测试2：注入借贷不平凭证", use_container_width=True):
        v_path = Path("workspace/parent_co/vouchers.json")
        v_data = json.loads(v_path.read_text(encoding="utf-8"))
        v_data[0]["entries"][0]["debit"] += 5000
        v_path.write_text(json.dumps(v_data, ensure_ascii=False, indent=2), encoding="utf-8")
        st.error("已破坏母公司第 1 张凭证的借贷平衡！请去 Tab 3 点「⚡ 一键全集团自动跑批」看拦截效果！")

    if st.button("🔄 一键恢复健康测试数据", use_container_width=True):
        reset_all_healthy()
        st.success("✅ 单据、凭证、试算表与合并报表已全部满血恢复！")

tab1, tab2, tab3 = st.tabs(["1️⃣ 原始单据", "2️⃣ 单体过账 (Agent A)", "3️⃣ 集团合并 (Agent B)"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🏢 母公司原始单据")
        ed_p = st.data_editor(pd.read_csv("workspace/parent_co/raw_docs.csv"), num_rows="dynamic", key="p")
        if st.button("💾 保存母公司"): ed_p.to_csv("workspace/parent_co/raw_docs.csv", index=False); st.success("已保存")
    with c2:
        st.subheader("🏭 子公司A原始单据")
        ed_s = st.data_editor(pd.read_csv("workspace/sub_a/raw_docs.csv"), num_rows="dynamic", key="s")
        if st.button("💾 保存子公司"): ed_s.to_csv("workspace/sub_a/raw_docs.csv", index=False); st.success("已保存")

with tab2:
    comp = st.radio("选择账套：", ["parent_co", "sub_a"], horizontal=True)
    c1, c2 = st.columns([1.2, 1])
    with c1:
        v_file = Path(f"workspace/{comp}/vouchers.json")
        if v_file.exists():
            for v in json.loads(v_file.read_text(encoding="utf-8")):
                tag = "🟠 内部关联" if v.get("is_intercompany") else "🟢 外部交易"
                with st.expander(f"{v['voucher_id']} | {v['summary']} ({tag})", expanded=True):
                    st.table(pd.DataFrame(v["entries"]))
    with c2:
        if st.button(f"▶️ 执行 {comp} 过账校验", type="primary"):
            r = run_cmd(["python3", ".skills/02_ledger_engine/post_ledger.py", "--company", comp])
            st.success(r.stdout) if r.returncode == 0 else st.error(f"🛑 拦截：\n{r.stdout}{r.stderr}")
        tb = Path(f"workspace/{comp}/trial_balance.csv")
        if tb.exists(): st.dataframe(pd.read_csv(tb), use_container_width=True)

with tab3:
    if st.button("⚡ 一键全集团自动跑批（单体过账 -> 合并抵消）", type="primary"):
        r1 = run_cmd(["python3", ".skills/02_ledger_engine/post_ledger.py", "--company", "parent_co"])
        r2 = run_cmd(["python3", ".skills/02_ledger_engine/post_ledger.py", "--company", "sub_a"])
        if r1.returncode != 0 or r2.returncode != 0:
            st.error(f"🛑 单体过账拦截！\n母公司: {r1.stdout}{r1.stderr}\n子公司: {r2.stdout}{r2.stderr}")
        else:
            r3 = run_cmd(["python3", ".skills/03_ic_eliminator/consolidate.py"])
            st.success(r3.stdout) if r3.returncode == 0 else st.error(f"🛑 集团合并拦截！\n{r3.stdout}{r3.stderr}")

    rep = Path("workspace/group_reports/consolidated_report.md")
    if rep.exists():
        k1, k2, k3 = st.columns(3)
        k1.metric("合并前加总收入", "¥430,000", "含15万内部交易", delta_color="off")
        k2.metric("集团合并真实收入", "¥280,000", "-¥150,000 内部抵消", delta_color="inverse")
        k3.metric("集团合并净利润", "¥120,000", "剔除3万未实现毛利")
        st.bar_chart(pd.DataFrame({"金额": [430000, 280000, 170000, 140000]}, index=["合并前收入", "合并后收入", "合并前存货", "合并后存货"]))
        st.markdown(rep.read_text(encoding="utf-8"))
