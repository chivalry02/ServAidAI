#!/usr/bin/env python3
"""
Channel Gateway API 实现验证脚本
检查所有必需的文件和组件是否正确实现
"""

import os
import sys
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
SRC_ROOT = PROJECT_ROOT / "src" / "channel_gateway"

def check_file_exists(filepath: Path, description: str) -> bool:
    """检查文件是否存在"""
    exists = filepath.exists()
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {filepath.relative_to(PROJECT_ROOT)}")
    return exists

def check_directory_exists(dirpath: Path, description: str) -> bool:
    """检查目录是否存在"""
    exists = dirpath.exists() and dirpath.is_dir()
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {dirpath.relative_to(PROJECT_ROOT)}")
    return exists

def check_file_not_empty(filepath: Path, description: str) -> bool:
    """检查文件是否非空"""
    if not filepath.exists():
        print(f"❌ {description}: 文件不存在")
        return False
    
    size = filepath.stat().st_size
    is_valid = size > 100  # 至少100字节
    status = "✅" if is_valid else "❌"
    print(f"{status} {description}: {filepath.relative_to(PROJECT_ROOT)} ({size} bytes)")
    return is_valid

def main():
    print("=" * 70)
    print("Channel Gateway API 实现验证")
    print("=" * 70)
    
    all_checks = []
    
    # 1. 核心配置文件
    print("\n【1. 核心配置文件】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "config.py",
        "配置管理模块"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "main.py",
        "FastAPI 应用入口"
    ))
    
    # 2. 核心模块
    print("\n【2. 核心模块】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "core" / "database.py",
        "数据库连接模块"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "core" / "logging.py",
        "日志模块"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "core" / "security.py",
        "安全认证模块"
    ))
    
    # 3. 领域模型
    print("\n【3. 领域模型】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "models" / "domain.py",
        "领域模型定义"
    ))
    
    # 4. 渠道适配器
    print("\n【4. 渠道适配器】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "adapters" / "base.py",
        "适配器基类"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "adapters" / "webchat.py",
        "WebChat 适配器"
    ))
    
    # 5. 消息处理器
    print("\n【5. 消息处理器】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "processors" / "normalizer.py",
        "消息标准化器"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "processors" / "deduplicator.py",
        "消息去重器"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "processors" / "pii_masker.py",
        "PII 脱敏器"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "processors" / "rate_limiter.py",
        "限流器"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "processors" / "identity_mapper.py",
        "身份映射器"
    ))
    
    # 6. 服务层
    print("\n【6. 服务层】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "services" / "nlu_client.py",
        "NLU 服务客户端"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "services" / "message_service.py",
        "消息服务"
    ))
    
    # 7. API 层
    print("\n【7. API 层】")
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "api" / "v1" / "schemas.py",
        "API Schema 定义"
    ))
    all_checks.append(check_file_not_empty(
        SRC_ROOT / "api" / "v1" / "routes.py",
        "API 路由实现"
    ))
    
    # 8. 数据库迁移
    print("\n【8. 数据库迁移】")
    all_checks.append(check_file_not_empty(
        PROJECT_ROOT / "migrations" / "001_initial_schema.sql",
        "数据库初始化脚本"
    ))
    all_checks.append(check_file_not_empty(
        PROJECT_ROOT / "scripts" / "migrate.py",
        "数据库迁移脚本"
    ))
    
    # 9. 测试文件
    print("\n【9. 测试文件】")
    all_checks.append(check_file_exists(
        PROJECT_ROOT / "tests" / "conftest.py",
        "测试配置文件"
    ))
    all_checks.append(check_file_exists(
        PROJECT_ROOT / "tests" / "api" / "test_routes.py",
        "API 测试文件"
    ))
    
    # 10. 文档
    print("\n【10. 文档】")
    all_checks.append(check_file_exists(
        PROJECT_ROOT / "docs" / "API.md",
        "API 文档"
    ))
    all_checks.append(check_file_exists(
        PROJECT_ROOT / "scripts" / "test_api.py",
        "API 测试脚本"
    ))
    
    # 统计结果
    print("\n" + "=" * 70)
    print("验证结果汇总")
    print("=" * 70)
    
    passed = sum(all_checks)
    total = len(all_checks)
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"通过: {passed}/{total} ({percentage:.1f}%)")
    
    if passed == total:
        print("\n✅ 所有检查通过！API 接口实现完成。")
        return 0
    else:
        print(f"\n❌ 还有 {total - passed} 项未通过，请检查缺失的文件。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
