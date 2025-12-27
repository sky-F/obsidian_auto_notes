# Obsidian 智能笔记助手

一款智能的 Obsidian 笔记管理工具，支持 MCP 协议、剪贴板监听、自动摘要生成等功能。

## 功能特性

- **Windows 托盘应用**：提供系统托盘界面，方便快捷操作
- **MCP Server 模式**：作为 MCP Server 运行，可被 Claude Desktop 等 AI 助手调用
- **剪贴板监听**：实时监听系统剪贴板变化，自动检测新内容
- **智能摘要**：支持离线算法（TextRank/TF-IDF/BERT）和 AI 接口（OpenAI）生成摘要
- **自动格式化**：将内容转换为标准 Obsidian Markdown 格式
- **多种运行模式**：支持 MCP、剪贴板、混合、托盘、手动五种运行模式

## 安装

### 1. 克隆或下载项目

```bash
cd D:\my_files\2025\LLM-Trae\obsidian_auto_notes
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 Obsidian 仓库路径

编辑 `config/config.yaml`，设置 `obsidian.vault_path` 为你的 Obsidian 仓库路径：

```yaml
obsidian:
  vault_path: "D:/Obsidian/MyVault"
```

### 4. 配置 AI 摘要（可选）

如果需要使用 AI 摘要功能，在 `config/config.yaml` 中配置 OpenAI API Key：

```yaml
summary:
  ai:
    api_key: "${OPENAI_API_KEY}"
```

或设置环境变量：

```bash
set OPENAI_API_KEY=your_api_key_here
```

## 使用方法

### 运行模式

#### 1. MCP Server 模式

作为 MCP Server 运行，等待 MCP Client 调用：

```bash
python main.py --mode mcp
```

在 Claude Desktop 的配置文件中添加：

```json
{
  "mcpServers": {
    "obsidian": {
      "command": "python",
      "args": ["D:/my_files/2025/LLM-Trae/obsidian_auto_notes/main.py", "--mode", "mcp"]
    }
  }
}
```

#### 2. 剪贴板监听模式

实时监听剪贴板变化：

```bash
python main.py --mode clipboard
```

#### 3. 混合模式（默认）

同时支持 MCP Server 和剪贴板监听：

```bash
python main.py --mode hybrid
```

#### 4. 托盘模式（推荐）

提供 Windows 系统托盘界面，支持以下功能：

- 创建笔记
- 列出笔记
- 读取笔记
- 搜索笔记
- 测试 AI 连接
- 设置仓库路径
- 配置设置
- 启动/停止剪贴板监听

```bash
python main.py --mode tray
```

托盘图标会显示在系统托盘区域，右键点击可打开菜单。

#### 5. 手动模式

提供交互式命令行界面：

```bash
python main.py --mode manual
```

### 命令行参数

```bash
python main.py [OPTIONS]

选项:
  --mode {mcp,clipboard,hybrid,tray,manual}
                        运行模式（默认: hybrid）
  --vault-path VAULT_PATH  Obsidian 仓库路径
  --config CONFIG          配置文件路径
  -h, --help              显示帮助信息
```

## MCP 工具

当以 MCP Server 模式运行时，提供以下工具：

### create_obsidian_note

创建 Obsidian 笔记，支持自动生成摘要。

参数：
- `content` (必填): 笔记内容
- `title` (可选): 笔记标题
- `tags` (可选): 标签列表
- `folder` (可选): 目标文件夹
- `generate_summary` (可选): 是否生成摘要，默认 true

### list_obsidian_notes

列出 Obsidian 仓库中的笔记。

参数：
- `folder` (可选): 文件夹路径

### read_obsidian_note

读取 Obsidian 笔记内容。

参数：
- `note_path` (必填): 笔记路径（相对于仓库根目录）

### search_obsidian_notes

搜索 Obsidian 笔记。

参数：
- `keyword` (必填): 搜索关键词

### get_config

获取当前配置信息。

### set_vault_path

设置 Obsidian 仓库路径。

参数：
- `vault_path` (必填): Obsidian 仓库路径

## 配置说明

### config/config.yaml

```yaml
# Obsidian 配置
obsidian:
  vault_path: "D:/Obsidian/MyVault"  # Obsidian 仓库路径
  default_folder: "AI对话"           # 默认文件夹
  naming_rule: "{date}_{title}"       # 文件命名规则

# 运行模式配置
mode:
  type: "hybrid"                      # 运行模式
  clipboard:
    check_interval: 1                  # 检查间隔（秒）
    min_length: 50                    # 最小内容长度

# 摘要配置
summary:
  method: "hybrid"                    # 摘要方法
  offline:
    algorithm: "textrank"            # 离线算法
  ai:
    provider: "openai"               # AI 提供商
    model: "gpt-3.5-turbo"          # 模型名称
    api_key: "${OPENAI_API_KEY}"     # API 密钥
    max_length: 200                   # 摘要最大长度

# 日志配置
logging:
  level: "INFO"                      # 日志级别
  file: "./logs/app.log"             # 日志文件路径
```

## 项目结构

```
obsidian_auto_notes/
├── src/
│   ├── __init__.py
│   ├── config.py              # 配置管理
│   ├── utils.py              # 工具函数
│   ├── note_generator.py     # 笔记生成
│   ├── summary_manager.py     # 摘要生成主模块
│   ├── summarizer/
│   │   ├── offline.py        # 离线摘要算法
│   │   └── ai.py            # AI 接口摘要
│   ├── obsidian_writer.py    # Obsidian 写入
│   ├── clipboard_monitor.py  # 剪贴板监听
│   └── mcp_server.py        # MCP Server 实现
├── ui/
│   ├── __init__.py
│   ├── tray_app.py          # 托盘应用
│   ├── config_dialog.py      # 配置对话框
│   ├── note_dialog.py        # 笔记对话框
│   ├── notes_list_window.py  # 笔记列表窗口
│   ├── note_reader_window.py  # 笔记读取窗口
│   ├── search_window.py      # 搜索窗口
│   └── ai_test_window.py    # AI 测试窗口
├── config/
│   └── config.yaml          # 配置文件
├── models/                  # 离线模型缓存
├── logs/                    # 日志文件
├── tests/                   # 测试代码
├── main.py                  # 程序入口
└── requirements.txt         # 依赖列表
```

## 注意事项

1. **Obsidian 仓库路径**：首次使用前必须配置正确的 Obsidian 仓库路径
2. **AI 摘要**：使用 AI 摘要功能需要配置 OpenAI API Key，否则会自动回退到离线摘要
3. **剪贴板监听**：剪贴板监听功能需要安装 `pyperclip` 库
4. **BERT 模型**：使用 BERT 离线摘要需要下载模型文件，首次运行会自动下载

## 许可证

MIT License
