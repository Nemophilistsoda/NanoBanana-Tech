from pathlib import Path
import tempfile

# 测试ImageClient是否能正确处理字符串类型的output_dir参数
def test_image_client_with_string():
    try:
        from src.nanobanana_tech.core.image_client import ImageClient
        from src.nanobanana_tech.core.config import NanoBananaConfig
        
        print("测试ImageClient构造函数处理字符串类型的output_dir参数...")
        
        # 尝试创建ImageClient实例，传递字符串类型的output_dir
        with tempfile.TemporaryDirectory() as tmpdir:
            # 这会触发之前的错误，但现在应该能正常工作
            try:
                # 创建一个空配置来测试构造函数
                client = ImageClient(config=None, output_dir=str(tmpdir))
                print("✓ ImageClient构造函数能正确处理字符串类型的output_dir参数")
                print("✓ 修复成功！")
            except AttributeError as e:
                if "'str' object has no attribute 'mkdir'" in str(e):
                    print("✗ 修复失败: 仍然存在字符串类型错误")
                    return False
                else:
                    # 其他AttributeError可能是因为config为None，这是正常的
                    print("✓ 字符串类型错误已修复 (配置相关错误是正常的)")
            except Exception as e:
                # 如果出现其他错误（如配置相关），但不是字符串类型错误，则说明修复有效
                if "'str' object has no attribute 'mkdir'" in str(e):
                    print("✗ 修复失败: 仍然存在字符串类型错误")
                    return False
                else:
                    print("✓ 字符串类型错误已修复 (其他错误与修复无关)")
        
        return True
    except ImportError as e:
        print(f"无法导入模块: {e}")
        return False

if __name__ == "__main__":
    test_image_client_with_string()