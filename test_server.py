import requests
import time
import subprocess
import sys
from pathlib import Path

def test_server():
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
            print("  你可以通过浏览器访问 http://localhost:8000 查看应用")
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
    test_server()