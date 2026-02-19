# ⚡ 快速参考卡

## 🚀 启动命令

### 单次执行（测试用）
```bash
python main.py
```

### 定时执行（推荐） ⭐
```bash
python main_scheduled.py
```

### Windows启动
```bash
run.bat
```

### 系统检查
```bash
python verify_system.py
```

---

## ⚙️ 核心配置参数

**位置**：`main_scheduled.py` 第145-150行

```python
TRADE_INTERVAL = 60    # 交易间隔（秒）
                       # 选项：60, 300, 900, 3600, 86400

LEVERAGE = 5           # 杠杆倍数
                       # 推荐：3(保守) 5(平衡) 10(激进)

RUN_DURATION = None    # 运行时长（秒）
                       # None = 无限运行
```

---

## 📊 交易策略

**策略类型**：双均线合约策略

**信号规则**：
- 🟢 短均线 > 长均线 → **做多信号**
- 🔴 短均线 < 长均线 → **做空信号**
- ⚪ 短均线 = 长均线 → **无信号**

**参数**：
- 短期均线：10小时
- 长期均线：50小时
- 交易量：0.03 ETH

---

## 📁 文件位置

| 文件类型 | 位置 |
|---------|------|
| 日志文件 | `logs/` |
| 交易代码 | `*.py` |
| 文档 | `*.md` |
| 配置示例 | `config_example.py` |

---

## 💡 常用配置

### 快速交易（日内）
```python
TRADE_INTERVAL = 60
LEVERAGE = 5
```

### 中期交易
```python
TRADE_INTERVAL = 900   # 15分钟
LEVERAGE = 5
```

### 长期交易
```python
TRADE_INTERVAL = 3600  # 1小时
LEVERAGE = 3
```

---

## 🔌 杠杆倍数选择

| 倍数 | 保证金 | 适用人群 | 风险 |
|------|--------|---------|------|
| 3x   | 33%   | 初学者 | 🟢 低 |
| 5x   | 20%   | ✅ 推荐 | 🟡 中 |
| 10x  | 10%   | 有经验 | 🔴 高 |

---

## 📊 日志查看

### 最新日志
```bash
# Windows
dir logs /OD /B | findstr "log$" | tail -1

# Linux
ls -t logs/*.log | head -1
```

### 查看日志内容
```bash
# Windows
type logs\trading_*.log

# Linux
cat logs/trading_*.log
```

---

## 🎯 快速调试

### 问题：连接失败
```
检查项：
1. VPN/代理是否开启
2. API Key 是否正确
3. 网络连接是否正常
```

### 问题：没有交易信号
```
检查项：
1. K线数据是否充足（需要50条）
2. 查看日志中的均线值
3. 价格是否在波动
```

### 问题：交易失败
```
检查项：
1. 余额是否充足
2. 杠杆设置是否成功
3. 交易对是否有效
```

---

## 🛑 安全操作

### 停止系统
按 `Ctrl + C` 键（安全关闭）

### 查看持仓
https://testnet.bybit.com/trade/derivatives/usdt-perpetual/ETHUSDT

### 备份日志
```bash
# 复制整个 logs 文件夹备份
xcopy logs logs_backup /E /Y
```

---

## 📈 性能指标

| 指标 | 预期值 |
|------|--------|
| 检查间隔 | 60秒 |
| API响应 | <1秒 |
| 日志大小 | 每天 ~100KB |
| CPU占用 | <5% |
| 内存占用 | ~50MB |

---

## 🔗 相关文档

- 📖 [完整使用指南](README.md)
- 🚀 [快速开始](QUICK_START.md)
- 🔧 [实现细节](IMPLEMENTATION.md)
- 📋 [项目总结](SUMMARY.md)
- ⚡ [快速参考](QUICKREF.md) ← 当前文件

---

## 📞 快速问答

**Q: 怎么改交易间隔？**
A: 改 `main_scheduled.py` 中的 `TRADE_INTERVAL = 60`

**Q: 日志在哪里？**
A: `logs/` 文件夹

**Q: 如何停止？**
A: `Ctrl + C`

**Q: 怎么改杠杆？**
A: 改 `main_scheduled.py` 中的 `LEVERAGE = 5`

**Q: 支持哪些交易对？**
A: ETHUSDT, BTCUSDT 等（修改 `SYMBOL` 参数）

---

## ✅ 快速检查清单

启动前检查：
- [ ] 网络连接正常
- [ ] VPN/代理可用
- [ ] API密钥正确
- [ ] 账户有充足余额
- [ ] 依赖包已安装

启动后检查：
- [ ] 日志文件正常产生
- [ ] 连接测试成功
- [ ] 杠杆设置成功
- [ ] 有交易信号时下单

---

## 🎯 今日计划

```
[ ] 1. 运行 python verify_system.py 检查系统
[ ] 2. 运行 python main.py 测试单次交易
[ ] 3. 查看 logs/ 中的日志
[ ] 4. 调整参数（如需要）
[ ] 5. 运行 python main_scheduled.py 启动定时交易
[ ] 6. 定期检查日志和持仓
```

---

**版本**：1.0 | **更新**：2026-02-19 | **状态**：✅ 就绪
