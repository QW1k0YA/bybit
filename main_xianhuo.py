# main.py - ETH 配置版
from api import BybitTestnetClient
from strategies import SimpleMovingAverageStrategy

API_KEY = "WariAYhxOEtKUiVYrK"
API_SECRET = "tgTUGfiaEXfVjd86xeYer4jBHFe8eWA5kjuH"

def main():
    print("=" * 60)
    print("Bybit Testnet 量化交易系统（ETH 交易对）")
    print("=" * 60)
    
    client = BybitTestnetClient(
        api_key=API_KEY,
        api_secret=API_SECRET,
        use_testnet=True
    )
    
    print("\n[1] 连接测试...")
    if client.test_connection().get("status") == "ok":
        print("✓ 连接成功")
    
    print("\n[2] 查询余额...")
    account = client.get_account()
    for b in account.get("balances", []):
        if b["asset"] == "USDT":
            print(f"💰 USDT 余额: {float(b['free']):.2f}")
            break
    
    print("\n[3] 运行双均线策略（ETHUSDT）...")
    strategy = SimpleMovingAverageStrategy(client, "ETHUSDT", 10, 50)  # ← 关键：改用 ETH
    strategy.run()
    
    print("\n" + "=" * 60)
    print("✅ 策略执行完成")
    print("=" * 60)
    print("\n📌 订单查询: https://testnet.bybit.com/order/history")

if __name__ == "__main__":
    main()