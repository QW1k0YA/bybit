#!/usr/bin/env python
# verify_system.py - 系统完整性检查

import sys
import os
from pathlib import Path

def check_files():
    """检查必要文件是否存在"""
    print("\n" + "="*60)
    print("📋 系统文件检查")
    print("="*60)
    
    required_files = [
        ("api.py", "Bybit API 客户端"),
        ("strategies.py", "交易策略模块"),
        ("main.py", "单次交易入口"),
        ("main_scheduled.py", "定时交易入口"),
        ("requirements.txt", "依赖配置"),
        ("README.md", "使用指南"),
    ]
    
    all_ok = True
    for file, desc in required_files:
        if os.path.exists(file):
            print(f"✅ {file:<25} - {desc}")
        else:
            print(f"❌ {file:<25} - {desc} （缺失）")
            all_ok = False
    
    return all_ok

def check_imports():
    """检查关键依赖"""
    print("\n" + "="*60)
    print("📦 依赖包检查")
    print("="*60)
    
    packages = [
        ("pandas", "数据处理"),
        ("pybit", "Bybit API"),
        ("requests", "HTTP请求"),
        ("schedule", "定时任务"),
        ("logging", "日志记录 (内置)"),
    ]
    
    all_ok = True
    for pkg, desc in packages:
        try:
            __import__(pkg)
            print(f"✅ {pkg:<15} - {desc}")
        except ImportError:
            print(f"❌ {pkg:<15} - {desc} （未安装）")
            all_ok = False
    
    return all_ok

def check_syntax():
    """检查Python语法"""
    print("\n" + "="*60)
    print("🔍 代码语法检查")
    print("="*60)
    
    files_to_check = [
        "api.py",
        "strategies.py",
        "main.py",
        "main_scheduled.py",
    ]
    
    import py_compile
    all_ok = True
    
    for file in files_to_check:
        try:
            py_compile.compile(file, doraise=True)
            print(f"✅ {file:<25} - 语法正确")
        except py_compile.PyCompileError as e:
            print(f"❌ {file:<25} - 语法错误: {e}")
            all_ok = False
    
    return all_ok

def check_logs_dir():
    """检查日志目录"""
    print("\n" + "="*60)
    print("📂 日志目录检查")
    print("="*60)
    
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"✅ 创建日志目录: {log_dir}/")
    else:
        print(f"✅ 日志目录已存在: {log_dir}/")
    
    return True

def main():
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  🚀 Bybit 定时交易系统 - 完整性检查".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    checks = [
        ("文件检查", check_files),
        ("依赖检查", check_imports),
        ("语法检查", check_syntax),
        ("目录检查", check_logs_dir),
    ]
    
    results = []
    for name, func in checks:
        try:
            result = func()
            results.append((name, result))
        except Exception as e:
            print(f"\n⚠️  {name} 出错: {e}")
            results.append((name, False))
    
    # 总结
    print("\n" + "="*60)
    print("📊 检查总结")
    print("="*60)
    
    all_passed = all(result for _, result in results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {name}")
    
    print("="*60)
    
    if all_passed:
        print("\n✅ 系统检查完全通过！可以开始使用定时交易系统。\n")
        print("推荐命令:")
        print("  [1] 测试模式:   python main.py")
        print("  [2] 生产模式:   python main_scheduled.py")
        print("  [3] 快速启动:   run.bat (Windows)\n")
        return 0
    else:
        print("\n❌ 系统检查未全部通过，请修复上述问题。\n")
        print("建议步骤:")
        print("  1. 安装缺失的依赖: pip install -r requirements.txt")
        print("  2. 检查文件完整性")
        print("  3. 重新运行此检查脚本\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
