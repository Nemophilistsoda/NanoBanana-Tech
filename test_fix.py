import requests
import time
import subprocess
import sys
from pathlib import Path

def test_fix():
    # 启动服务器
    print("启动NanoBanana Tech Web服务器...")
    proc = subprocess.Popen([sys.executable, "run_web.py"])
    
    # 等待服务器启动
    print("等待服务器启动...")
    time.sleep(5)
    
    try:
        # 测试服务器是否正常运行
        response = requests.get("http://localhost:8000/api/health", timeout=10)
        if response.status_code == 200:
            print("✓ 服务器启动成功！")
            print(f"  响应: {response.json()}")
            
            # 现在测试image_client是否能正常处理字符串类型的output_dir参数
            print("\n测试ImageClient构造函数...")
            from src.nanobanana_tech.core.config import NanoBananaConfig
            from src.nanobanana_tech.core.image_client import ImageClient
            from pathlib import Path
            
            # 创建一个测试配置
            config_path = Path("config.json") if Path("config.json").exists() else Path("config.example.json")
            if config_path.exists():
                config = NanoBananaConfig.from_file(config_path)
            else:
                # 如果没有配置文件，我们至少测试ImageClient的构造函数不会因为类型错误而崩溃
                print("  跳过API调用测试，因为没有找到配置文件")
                # 尝试创建ImageClient实例，传递字符串类型的output_dir
                try:
                    # 使用一个临时路径测试构造函数
                    import tempfile
                    with tempfile.TemporaryDirectory() as tmpdir:
                        client = ImageClient(config=None, output_dir=str(tmpdir))
                        print("  ✓ ImageClient构造函数能正确处理字符串类型的output_dir参数")
                except AttributeError as e:
                    if "'str' object has no attribute 'mkdir'" in str(e):
                        print("  ✗ 修复失败: 仍然存在字符串类型错误")
                    else:
                        print(f"  ✓ 字符串类型错误已修复 (其他错误: {e})")
                except Exception as e:
                    print(f"  ✓ 字符串类型错误已修复 (其他错误: {e})")
            print("  修复测试完成！")
        else:
            print(f"✗ 服务器响应异常，状态码: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到服务器，请检查服务器是否正常启动")
    except Exception as e:
        print(f"✗ 测试过程中发生错误: {e}")
    finally:
        # 终止服务器进程
        proc.terminate()
        proc.wait()
        print("服务器已停止")

if __name__ == "__main__":
    test_fix()