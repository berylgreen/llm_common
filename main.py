"""
大模型 API 调用演示入口
演示如何使用工厂模式调用不同的 LLM Provider
"""

import sys
from pathlib import Path

# 将项目根目录添加到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.factory import LLMFactory


def main():
    """主函数"""
    print("=" * 60)
    print("大模型 API 调用演示")
    print("=" * 60)
    
    try:
        # 1. 初始化工厂
        factory = LLMFactory()
        
        # 2. 列出所有可用配置
        profiles = factory.list_profiles()
        print(f"\n可用的配置方案: {profiles}")
        
        # 3. 创建 LLM 实例 (使用默认配置)
        print("\n正在初始化 LLM 客户端...")
        llm = factory.create_llm()
        
        # 4. 打印当前配置信息
        info = llm.get_info()
        print(f"\n当前配置:")
        print(f"  - Provider: {info['provider']}")
        print(f"  - Model:    {info['model_name']}")
        print(f"  - API URL:  {info['base_url']}")
        print(f"  - API Key:  {info['api_key_preview']}")
        
        # 5. 发送测试请求
        print("\n" + "-" * 60)
        print("发送测试请求: 'Hello, who are you?'")
        print("-" * 60)
        
        response = llm.generate("Hello, who are you? Please respond in one short sentence.")
        print(f"\n模型回复:\n{response}")
        
        # 6. 演示对话模式
        print("\n" + "-" * 60)
        print("演示多轮对话模式")
        print("-" * 60)
        
        messages = [
            {"role": "system", "content": "You are a helpful assistant. Keep your answers brief."},
            {"role": "user", "content": "What is 2 + 2?"},
        ]
        
        response = llm.chat(messages)
        print(f"\n模型回复:\n{response}")
        
    except ValueError as e:
        print(f"\n配置错误: {e}")
        sys.exit(1)
    except RuntimeError as e:
        print(f"\nAPI 调用错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n未知错误: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("演示完成!")
    print("=" * 60)


def demo_switch_profile():
    """
    演示如何在运行时切换不同的配置
    """
    factory = LLMFactory()
    
    # 切换到 Gemini 配置
    gemini_llm = factory.create_llm("gemini_official")
    print(f"切换到: {gemini_llm.get_info()}")
    
    # 切换到 OpenAI 代理配置
    proxy_llm = factory.create_llm("openai_proxy")
    print(f"切换到: {proxy_llm.get_info()}")


if __name__ == "__main__":
    main()
