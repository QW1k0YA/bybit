# diagnose_balance.py - 直接调用 Bybit API（绕过 pybit SDK）
import requests
import time
import hmac
import hashlib
import json

API_KEY = "WariAYhxOEtKUiVYrK"
API_SECRET = "tgTUGfiaEXfVjd86xeYer4jBHFe8eWA5kjuH"

# 1. 生成签名
timestamp = str(int(time.time() * 1000))
recv_window = "5000"
params = f"accountType=UNIFIED&api_key={API_KEY}&recvWindow={recv_window}&timestamp={timestamp}"
signature = hmac.new(
    API_SECRET.encode('utf-8'),
    params.encode('utf-8'),
    hashlib.sha256
).hexdigest()

# 2. 构建请求
url = f"https://api-testnet.bybit.com/v5/account/wallet-balance?{params}&sign={signature}"
headers = {
    "X-BAPI-SIGN": signature,
    "X-BAPI-API-KEY": API_KEY,
    "X-BAPI-TIMESTAMP": timestamp,
    "X-BAPI-RECV-WINDOW": recv_window
}

# 3. 发送请求（禁用 SSL 验证）
print("=" * 60)
print("Bybit 余额诊断（绕过 SDK，直连 API）")
print("=" * 60)
print(f"\n请求 URL: {url[:70]}...")
print(f"账户类型: UNIFIED")

try:
    response = requests.get(url, headers=headers, verify=False, timeout=10)
    print(f"\n✅ HTTP 状态码: {response.status_code}")
    
    data = response.json()
    print(f"✅ API 响应 (retCode): {data.get('retCode')}")
    
    if data.get('retCode') == 0:
        # 成功获取余额
        coins = data['result']['list'][0]['coin']
        print("\n💰 账户余额详情:")
        has_balance = False
        for coin in coins:
            balance = float(coin.get('walletBalance', 0))
            if balance > 0:
                has_balance = True
                print(f"  • {coin['coin']}: {balance:.2f} (可用: {coin.get('availableToWithdraw', '0')})")
        if not has_balance:
            print("  ⚠️  余额为空（但 API 调用成功）")
    else:
        # API 错误
        print(f"\n❌ API 错误: {data.get('retMsg')}")
        print("\n💡 常见原因:")
        if "10003" in str(data.get('retMsg', '')):
            print("   → API Key 缺少「查看资产」权限（最常见！）")
        elif "10001" in str(data.get('retMsg', '')):
            print("   → API Key 无效或已过期")
        else:
            print(f"   → 其他错误: {data.get('retMsg')}")

except Exception as e:
    print(f"\n❌ 请求异常: {str(e)}")

print("\n" + "=" * 60)
print("📌 诊断结论:")
print("  • 如果看到余额 → 你的 pybit SDK 代码有 bug")
print("  • 如果报错 10003 → 缺少「查看资产」权限（需重新创建 API Key）")
print("  • 如果报错 10001 → API Key 无效")
print("=" * 60)