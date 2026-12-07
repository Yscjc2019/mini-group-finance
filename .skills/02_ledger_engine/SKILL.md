---
name: ledger_engine
description: 当记账凭证 vouchers.json 编制完成后，调用此技能进行借贷试算平衡校验并生成科目余额表。
---
# 过账与试算平衡引擎使用说明

## 执行命令
在项目根目录下运行：
`python3 .skills/02_ledger_engine/post_ledger.py --company <公司目录名>`

例如处理母公司账务：
`python3 .skills/02_ledger_engine/post_ledger.py --company parent_co`

## 异常处理规范
- 如果脚本输出 `ERR_UNBALANCED` 并报错退出，说明你生成的 `vouchers.json` 存在借贷不平，请立即核对每张凭证的借方与贷方金额总和并修正。
- 只有当脚本输出 `SUCCESS` 时，才代表账务过账成功，可读取生成的 `trial_balance.csv` 向用户汇报。
