# riskmanager.py
class RiskManager:
    def __init__(self, max_position_size=0.1, max_daily_loss=0.05):
        self.max_position_size = max_position_size
        self.max_daily_loss = max_daily_loss
        self.start_balance = None
    
    def get_usdt_balance(self, account_info):
        """从 Bybit 账户信息提取 USDT 余额"""
        if "error" in account_info or "balances" not in account_info:
            return 0.0
        for b in account_info.get("balances", []):
            if b.get("asset") == "USDT":
                return float(b.get("free", 0))
        return 0.0
    
    def check_risk_limits(self, account_info):
        balance = self.get_usdt_balance(account_info)
        if self.start_balance is None:
            self.start_balance = balance
            print(f"ℹ️ 初始余额: {balance:.2f} USDT")
        
        daily_loss = (self.start_balance - balance) / self.start_balance if self.start_balance > 0 else 0
        if daily_loss > self.max_daily_loss:
            return False, f"日内亏损超限 ({daily_loss:.1%} > {self.max_daily_loss:.1%})"
        return True, f"风控正常 | 余额: {balance:.2f} USDT, 日内亏损: {daily_loss:.1%}"
    
    def calculate_position_size(self, account_info, risk_per_trade=0.01):
        balance = self.get_usdt_balance(account_info)
        if balance <= 0:
            return 0.0
        pos = min(balance * risk_per_trade, balance * self.max_position_size)
        print(f"💡 建议仓位: {pos:.2f} USDT (风险比例: {risk_per_trade:.1%})")
        return pos