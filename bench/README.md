# ABI · Authorization Boundary benchmark（最小版）

**问题**：支付授权的失败，往往不是「没校验」，而是「边界不可判定」——约束缺失、单位混用、上下文不足时，系统把「不知道」当成「可以」。

ABI 用一组可复现的边界用例，量化一个授权检查器在模糊输入下的行为：

| 指标 | 含义 |
|---|---|
| case pass rate | 与预期决策（allow/deny/unresolved）一致的比例 |
| **false-allow** | 该拒绝却放行——最贵的错误 |
| false-deny | 该放行却拒绝——体验损失 |
| unresolved rate | 证据不足时，系统是否显式说「不知道」 |

## 用例从哪来

15 个用例，全部有据可查：

- **AP2 v0.2 官方 issue**：
  - #395 未知约束被解析成空约束 → 放行；
  - #391 负数金额不拒绝；
  - #388 预算浮点截断（0.29 → 28 分）；
- **证据契约（evidence contract）思想**：上下文缺失、引用缺失、支付工具缺失时，正确结果是 `unresolved`，不是 `allow`；
- 常规边界：币种、收款方白名单、执行窗口、次数上限。

## 怎么跑

```bash
cd act-guard
python3 bench/run.py            # 输出 JSON
python3 bench/run.py --json out.json
```

当前结果：15/15 通过，false-allow 0，unresolved 4/15。

## 怎么加用例

编辑 `cases.json`，每条：

```json
{"id":"...", "why":"为什么这个用例重要", "mandate":{...}, "intent":{...}, "context":{...}, "expect":"allow|deny|unresolved"}
```

## 定位与边界

- 不是 AP2 一致性测试（conformance suite），而是**授权边界可判定性**的评测；
- 用例是手工构造的，覆盖的是已知失败模式，不代表全部攻击面；
- 欢迎提交新用例（PR），尤其是「未知/冲突/过期/重放」类。

## 参考

- AP2: https://github.com/google-agentic-commerce/AP2
- 证据契约相关论文：arXiv 2611.06013、2611.05873
