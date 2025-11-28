#!/usr/bin/env python3
"""验证部署与监控配置"""
import asyncio
import httpx
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


async def verify_metrics_endpoint(port=8000):
    """验证metrics端点"""
    print("=" * 60)
    print(f"验证 Prometheus Metrics 端点 (Port: {port})")
    print("=" * 60)
    
    # 显式禁用代理
    async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
        try:
            # 测试健康检查
            print("\n1. 测试健康检查端点...")
            try:
                response = await client.get(f"http://localhost:{port}/health")
                print(f"   状态码: {response.status_code}")
                print(f"   响应: {response.text[:200]}")  # 打印前200个字符
            except Exception as e:
                print(f"   ✗ 请求健康检查失败: {type(e).__name__}: {e}")
                raise
            
            # 测试metrics端点
            print("\n2. 测试 /metrics 端点...")
            response = await client.get(f"http://localhost:{port}/metrics")
            print(f"   状态码: {response.status_code}")
            
            if response.status_code == 200:
                metrics_text = response.text
                print(f"   Metrics 数据长度: {len(metrics_text)} 字节")
                
                # 检查关键指标
                print("\n3. 检查关键业务指标...")
                expected_metrics = [
                    "gateway_messages_received_total",
                    "gateway_messages_processed_total",
                    "gateway_message_processing_seconds",
                    "gateway_rate_limit_hits_total",
                ]
                
                for metric in expected_metrics:
                    if metric in metrics_text:
                        print(f"   ✓ {metric} - 存在")
                    else:
                        print(f"   ✗ {metric} - 缺失")
                
                # 检查HTTP指标
                print("\n4. 检查 HTTP 指标...")
                http_metrics = [
                    "http_requests_total",
                    "http_request_duration_seconds",
                ]
                
                for metric in http_metrics:
                    if metric in metrics_text:
                        print(f"   ✓ {metric} - 存在")
                    else:
                        print(f"   ✗ {metric} - 缺失")
                
                # 显示部分metrics内容
                print("\n5. Metrics 示例（前500字符）:")
                print("-" * 60)
                print(metrics_text[:500])
                print("-" * 60)
                
                return True
            else:
                print(f"   ✗ Metrics端点返回错误状态码: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ✗ 错误: {e}")
            return False


async def verify_docker_files():
    """验证Docker配置文件"""
    print("\n" + "=" * 60)
    print("验证 Docker 配置文件")
    print("=" * 60)
    
    base_path = Path(__file__).parent.parent
    
    files_to_check = [
        ("Dockerfile", base_path / "Dockerfile"),
        ("docker-compose.yml", base_path / "docker-compose.yml"),
        ("Prometheus配置", base_path / "deployments/prometheus/prometheus.yml"),
        ("Grafana数据源", base_path / "deployments/grafana/provisioning/datasources/prometheus.yml"),
        ("Grafana仪表板配置", base_path / "deployments/grafana/provisioning/dashboards/default.yml"),
        ("Grafana仪表板JSON", base_path / "deployments/grafana/dashboards/channel-gateway.json"),
    ]
    
    all_exist = True
    for name, path in files_to_check:
        if path.exists():
            size = path.stat().st_size
            print(f"✓ {name}: 存在 ({size} 字节)")
        else:
            print(f"✗ {name}: 缺失")
            all_exist = False
    
    return all_exist


async def verify_metrics_module():
    """验证metrics模块"""
    print("\n" + "=" * 60)
    print("验证 Metrics 模块")
    print("=" * 60)
    
    try:
        from channel_gateway.core.metrics import (
            messages_received,
            messages_processed,
            message_processing_time,
            rate_limit_hits,
            setup_metrics,
        )
        
        print("✓ metrics模块导入成功")
        print(f"✓ messages_received: {type(messages_received)}")
        print(f"✓ messages_processed: {type(messages_processed)}")
        print(f"✓ message_processing_time: {type(message_processing_time)}")
        print(f"✓ rate_limit_hits: {type(rate_limit_hits)}")
        print(f"✓ setup_metrics: {type(setup_metrics)}")
        
        return True
    except Exception as e:
        print(f"✗ metrics模块导入失败: {e}")
        return False


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("Channel Gateway - 部署与监控配置验证")
    print("=" * 60)
    
    results = []
    
    # 验证Docker配置文件
    results.append(("Docker配置文件", await verify_docker_files()))
    
    # 验证metrics模块
    results.append(("Metrics模块", await verify_metrics_module()))
    
    # 验证metrics端点
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
            
    results.append(("Metrics端点", await verify_metrics_endpoint(port)))
    
    # 总结
    print("\n" + "=" * 60)
    print("验证总结")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 所有验证通过！")
        return 0
    else:
        print("\n⚠️  部分验证失败，请检查上述错误信息")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
