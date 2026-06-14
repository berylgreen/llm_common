# Vibe Coding 提示词：大模型通用 API 调用 Demo

请扮演一位资深的 Python 架构师，根据以下需求文档，为一个“大模型 API 调用演示项目”生成完整的代码实现。

## 项目目标

创建一个高扩展性、配置驱动的 Python 项目，用于演示如何通过统一接口调用不同厂商（OpenAI, Gemini, Claude, Local LLM）的大模型 API。核心要求是**解耦业务逻辑与底层模型实现**，并支持灵活的网络配置（如自定义代理地址）。

## 技术栈要求

- **语言**: Python 3.10+
- **配置管理**: PyYAML
- **环境管理**: python-dotenv
- **设计模式**: 工厂模式 (Factory Pattern) + 策略模式 (Strategy Pattern)
- **类型提示**: 强制使用 Python Type Hints

## 目录结构

请严格按照以下结构创建文件：

```text
llm_demo_project/
├── config/
│   └── settings.yaml       # 核心配置文件
├── core/
│   ├── __init__.py
│   ├── base.py             # BaseLLM 抽象基类
│   ├── factory.py          # LLMFactory 类
├── providers/
│   ├── __init__.py
│   ├── openai_provider.py  # OpenAI 实现
│   ├── gemini_provider.py  # Gemini 实现
├── utils/
│   └── config_loader.py    # 配置加载工具
├── main.py                 # 演示入口
└── .env.example            # 环境变量示例
```

## 详细功能需求

### 1. 配置文件 (`config/settings.yaml`)

必须包含两部分：

- `current_active_profile`: 指定当前生效的配置名称。
- `profiles`: 一个字典，包含多个不同的配置方案。
每个 Profile 需要支持以下字段：
- `provider_type`: 字符串 (如 "openai", "gemini", "custom")。
- `model_name`: 模型名称 (如 "gpt-4", "gemini-pro")。
- `api_key_env_var`: 对应的环境变量名称 (不要在 yaml 里存明文 Key)。
- `network`:
  - `use_custom_url`: 布尔值。
  - `custom_base_url`: 字符串 (仅当 use_custom_url 为 true 时生效)。

### 2. 抽象基类 (`core/base.py`)

定义一个 `BaseLLM` 抽象类 (ABC)，包含抽象方法：

- `generate(prompt: str) -> str`: 简单的文本生成接口。
- `chat(messages: list[dict]) -> str`: 类似 OpenAI 格式的对话接口。

### 3. 具体实现 (`providers/`)

请至少实现两个 Provider：

- **OpenAIProvider**: 使用 `openai` 官方库或 `requests`。重点：如果配置中 `use_custom_url` 为 True，构建 Client 时必须传入 `base_url`。
- **GeminiProvider**: 使用 `google-generativeai` 库。同样需要处理自定义 Endpoint/Transport 的逻辑以支持代理。

### 4. 工厂类 (`core/factory.py`)

实现 `LLMFactory`：

- 方法 `create_llm(profile_name: str = None) -> BaseLLM`。
- 逻辑：如果不传 `profile_name`，默认读取配置中的 `current_active_profile`。根据配置的 `provider_type` 实例化对应的 Provider 类。

### 5. 配置加载 (`utils/config_loader.py`)

- 负责读取 YAML。
- 负责加载 `.env` 文件。
- 提供辅助函数获取特定环境变量的值。

### 6. 入口文件 (`main.py`)

- 演示代码：
    1. 初始化 Factory。
    2. 获取一个 LLM 实例。
    3. 打印当前使用的模型和 API 地址信息（脱敏 Key）。
    4. 发送一个简单的 "Hello, who are you?" 请求并打印回复。

## 编码规范

- 代码必须包含清晰的 Docstring。
- 对可能出现的配置错误（如找不到 Key，找不到 Profile）进行简单的异常处理。
- 确保代码是可运行的，只需用户安装必要的库。

请直接生成所有相关文件的代码。
