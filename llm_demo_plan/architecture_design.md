# 大模型 API 调用通用架构方案

这是一个基于 **工厂模式 (Factory Pattern)** 和 **策略模式 (Strategy Pattern)** 的大模型 API 调用通用架构方案。该方案解耦了“业务逻辑”与“模型具体实现”，通过配置文件即可无缝切换不同厂商或代理地址。

## 1. 项目核心架构图 (Conceptual)

```mermaid
graph TD
    Config[配置文件 config.yaml] --> ConfigLoader[配置加载模块]
    ConfigLoader --> ClientFactory[LLM 客户端工厂]
    ClientFactory -->|读取配置 type| Switch{判断模型类型}
    
    Switch -->|OpenAI| OpenAIClient
    Switch -->|Gemini| GeminiClient
    Switch -->|Claude| ClaudeClient
    Switch -->|Custom| CustomClient
    
    OpenAIClient -->|继承| BaseLLM[BaseLLM 抽象基类]
    GeminiClient -->|继承| BaseLLM
    ClaudeClient -->|继承| BaseLLM
    CustomClient -->|继承| BaseLLM
    
    UserCode[业务调用端] -->|调用| BaseLLM
```

## 2. 目录结构设计

建议采用模块化结构，方便扩展：

```text
llm_demo_project/
├── config/
│   └── settings.yaml       # 核心配置文件 (用户主要修改这里)
├── core/
│   ├── __init__.py
│   ├── base.py             # 定义统一的大模型接口 (Abstract Class)
│   └── factory.py          # 根据配置实例化具体的类
├── providers/              # 各个模型的具体实现
│   ├── __init__.py
│   ├── openai_provider.py
│   ├── gemini_provider.py
│   └── custom_provider.py
├── utils/
│   └── config_loader.py    # 读取 yaml 并处理默认值
├── main.py                 # 入口文件 (演示调用)
└── .env                    # 存放敏感信息 (API Keys)
```

## 3. 配置文件设计方案 (核心需求)

这是方案的重点，满足你提出的所有配置需求。建议使用 `.yaml` 格式，比 JSON 支持注释，比 `.ini` 层级更清晰。

**`config/settings.yaml` 示例结构：**

```yaml
# ==========================================
# 全局设置
# ==========================================
# 指定当前使用哪个配置节点
current_active_profile: "dev_proxy_gemini"

# ==========================================
# 模型配置池 (Profiles)
# ==========================================
profiles:
  # 方案 A: 使用官方默认地址 (例如 OpenAI)
  production_openai:
    provider_type: "openai"              # 驱动类型: openai, gemini, anthropic
    model_name: "gpt-4o"                 # 模型名称
    api_key_env_var: "OPENAI_API_KEY"    # 引用环境变量中的 Key，避免明文
    network:
      use_custom_url: false              # 关键开关: 是否使用自定义/代理地址
      custom_base_url: ""                # 只有上面为 true 时才生效

  # 方案 B: 使用反向代理 (例如 Gemini 代理)
  dev_proxy_gemini:
    provider_type: "gemini"
    model_name: "gemini-1.5-pro-latest"
    api_key_env_var: "GEMINI_PROXY_KEY"
    network:
      use_custom_url: true               # 开启代理
      custom_base_url: "https://my-custom-proxy.com/v1beta/" # 你的代理地址

  # 方案 C: 本地模型 (如 Ollama 兼容接口)
  local_llama3:
    provider_type: "openai_compatible"   # 使用 OpenAI 兼容协议
    model_name: "llama3"
    api_key_env_var: "LOCAL_KEY"         # 通常可以是任意字符串
    network:
      use_custom_url: true
      custom_base_url: "http://localhost:11434/v1/"
```

## 4. 模块功能定义

### A. 抽象基类 (BaseLLM)
*   **职责**：定义所有模型必须实现的方法，强制统一接口。
*   **方法签名**：
    *   `chat(messages: list) -> str`: 简单的对话接口。
    *   `stream_chat(messages: list) -> Iterator`: 流式输出接口。

### B. 配置加载器 (ConfigLoader)
*   **职责**：
    1.  读取 `settings.yaml`。
    2.  读取 `.env` 文件。
    3.  即时合并：获取 `current_active_profile` 对应的配置块。
    4.  **关键逻辑**：如果 `use_custom_url` 为 `false`，则在初始化 SDK 时不传递 `base_url` 参数（让 SDK 使用默认）；如果为 `true`，则将 `custom_base_url` 注入到 SDK 的构造函数中。

### C. 工厂类 (LLMFactory)
*   **职责**：根据配置的 `provider_type` 字符串，动态 `import` 并实例化对应的处理类。这样新增模型时不需要修改原有业务代码，只需增加新的 Provider 文件。

### D. 具体 Provider 实现 (如 GeminiProvider)
*   **职责**：
    *   初始化时接收 `api_key`, `model_name`, `base_url`。
    *   内部封装官方 SDK (如 `google-generativeai`) 或 `requests` 调用。
    *   将厂商特定的响应格式（如 `response.text` 或 `response.choices[0].message`）转换为统一的字符串返回。

## 5. 扩展性设计

*   **新增模型**：只需在 `providers/` 下新建一个文件继承 BaseLLM，并在 Factory 中注册（或通过反射自动注册）。
*   **切换环境**：只需修改 `settings.yaml` 中的 `current_active_profile` 字段，无需改动任何 Python 代码。
*   **安全性**：API Key 强制通过环境变量读取，配置文件中仅保留变量名引用，防止提交代码时泄露密钥。
