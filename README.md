# MCP Server 项目总览

## 📁 项目文件结构

```
fastapi-mqtt-server/
├── 核心文件
│   ├── main.py                              # FastAPI 主服务器（端口 24009）
│   ├── mcp_server.py                        # MCP 代理服务器（stdio）
│   └── .env                                 # 环境配置文件
│
├── 文档
│   ├── README-MCP.md                        # MCP Server 概述和架构
│   ├── INSTALL.md                           # 详细安装和配置指南
│   ├── API_MAPPING.md                       # FastAPI v1 路由到 MCP 工具的完整映射
│   ├── USAGE_EXAMPLES.md                    # 详细使用示例和场景
│   ├── API_USAGE.md                         # FastAPI 原有的 API 文档
│   └── MCP_PROJECT_OVERVIEW.md              # 本文档
│
├── 配置和示例
│   ├── claude_desktop_config.example.json   # Claude Desktop 配置示例
│   ├── requirements-mcp.txt                 # MCP Server 依赖清单
│   └── configs/                             # 配置文件目录
│       ├── coordinate_configs.toml          # 坐标和道路配置
│       └── mqtt_topics.toml                 # MQTT 主题配置
│
├── 启动脚本
│   ├── start_servers.py                     # Python 启动器（跨平台）
│   ├── start_servers.bat                    # Windows 批处理启动器
│   └── start_fastapi.bat                    # FastAPI 单独启动（Windows）
│
├── 测试和工具
│   └── test_mcp.py                          # MCP 工具测试脚本
│
└── API 路由
    ├── urls/
    │   ├── v1.py                            # v1 API 路由定义
    │   ├── request_models.py                # 请求数据模型
    │   └── response_models.py               # 响应数据模型
    ├── middlewares/
    │   ├── lifespan.py                      # 生命周期管理
    │   └── async_queue.py                   # 异步队列
    └── utils/
        └── position_semantic.py             # 位置语义化工具
```

---

## 🎯 快速导航

### 新手入门
1. **[INSTALL.md](./INSTALL.md)** - 从零开始安装和配置
2. **[README-MCP.md](./README-MCP.md)** - 理解 MCP Server 的架构和功能
3. **[USAGE_EXAMPLES.md](./USAGE_EXAMPLES.md)** - 查看实际使用示例

### 开发者参考
1. **[API_MAPPING.md](./API_MAPPING.md)** - FastAPI 和 MCP 工具的完整对照表
2. **[mcp_server.py](./mcp_server.py)** - MCP Server 源码和注释
3. **[test_mcp.py](./test_mcp.py)** - 测试脚本

### 配置文件
1. **[.env](./.env)** - 环境变量配置
2. **[claude_desktop_config.example.json](./claude_desktop_config.example.json)** - Claude Desktop 配置模板

---

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements-mcp.txt
```

### 2. 启动 FastAPI 服务器
```bash
# Windows
start_fastapi.bat

# 或使用 Python
python main.py
```

### 3. 配置 Claude Desktop
- 复制 `claude_desktop_config.example.json` 的内容
- 修改路径后添加到 Claude Desktop 配置文件
- 重启 Claude Desktop

### 4. 开始使用
在 Claude Desktop 中直接对话：
```
"车在哪里？"
"打开所有路灯"
"把灯带设为红色"
```

详见：[USAGE_EXAMPLES.md](./USAGE_EXAMPLES.md)

---

## 🏗️ 架构说明

### 系统组件

```
┌────────────────┐
│ Claude Desktop │  ← 用户交互界面
└────────┬───────┘
         │ MCP Protocol (stdio)
         │
┌────────▼───────┐
│  MCP Server    │  ← 工具代理层（本项目）
│ (mcp_server.py)│
└────────┬───────┘
         │ HTTP/JSON (aiohttp)
         │
┌────────▼───────┐
│  FastAPI       │  ← 业务逻辑层
│  (main.py)     │
└────────┬───────┘
         │ MQTT
         │
┌────────▼───────┐
│  物理沙盘设备   │  ← 硬件层
└────────────────┘
```

### 数据流

1. **用户** 在 Claude Desktop 中提问
2. **Claude** 识别意图，选择合适的 MCP 工具
3. **MCP Server** 接收工具调用，转换为 HTTP 请求
4. **FastAPI** 处理请求，通过 MQTT 与设备通信
5. **设备** 响应并返回数据
6. 数据沿原路返回，**Claude** 用自然语言回答用户

---

## 🛠️ MCP 工具清单

### 查询类工具（5个）

| 工具名 | 功能 | 对应 API |
|--------|------|---------|
| `get_car_positions` | 获取所有车辆位置 | `GET /v1/car-in-which-road` |
| `get_temperature` | 获取环境温度 | `GET /v1/temperature` |
| `get_humidity` | 获取环境湿度 | `GET /v1/humidity` |
| `get_traffic_light_status` | 获取单个红绿灯状态 | `GET /v1/traffic-light/{id}` |
| `get_all_traffic_lights` | 获取所有红绿灯状态 | `GET /v1/traffic-lights` |

### 控制类工具（3个）

| 工具名 | 功能 | 对应 API |
|--------|------|---------|
| `set_traffic_light_duration` | 设置红绿灯颜色和时长 | `POST /v1/traffic-light/duration` |
| `control_street_light` | 控制路灯开关 | `POST /v1/street-light/control` |
| `control_strip_light` | 控制灯带颜色 | `POST /v1/strip-light/control` |

详细说明见：[API_MAPPING.md](./API_MAPPING.md)

---

## 📊 技术栈

### MCP Server
- **FastMCP 2.14+** - MCP 框架
- **aiohttp** - 异步 HTTP 客户端
- **Python 3.8+** - 编程语言

### FastAPI Backend
- **FastAPI** - Web 框架
- **Pydantic** - 数据验证
- **aiomqtt** - MQTT 客户端
- **uvicorn** - ASGI 服务器

### 通信协议
- **MCP (Model Context Protocol)** - AI 工具调用
- **HTTP/JSON** - 内部 API 通信
- **MQTT** - 设备控制协议

---

## 🔧 配置说明

### 环境变量 (.env)

```env
# MQTT 服务器
MQTT_SERVER = 192.168.100.5
MQTT_PORT = 21020

# FastAPI 服务器
BACKEND_HOST = localhost
BACKEND_PORT = 24009

# MCP Server（可选）
MCP_SERVER_PORT = 24010
```

### Claude Desktop 配置

参考 `claude_desktop_config.example.json`：

```json
{
  "mcpServers": {
    "sandtable": {
      "command": "python",
      "args": ["path/to/mcp_server.py"],
      "env": {
        "BACKEND_HOST": "localhost",
        "BACKEND_PORT": "24009"
      }
    }
  }
}
```

---

## 📖 使用场景

### 场景 1: 实时监控
```
用户：现在车辆在哪里？温度和湿度是多少？
→ Claude 调用查询工具，返回实时数据
```

### 场景 2: 设备控制
```
用户：打开所有路灯，把灯带设为蓝色
→ Claude 调用控制工具，执行操作
```

### 场景 3: 智能决策
```
用户：帮我分析交通状况
→ Claude 综合车辆位置和红绿灯数据，给出建议
```

### 场景 4: 复杂编排
```
用户：设置夜间模式
→ Claude 自动：开路灯 + 设置暖色灯带 + 延长绿灯时长
```

更多示例：[USAGE_EXAMPLES.md](./USAGE_EXAMPLES.md)

---

## 🧪 测试

### 运行测试脚本
```bash
python test_mcp.py
```

### 使用 MCP Inspector
```bash
npx @modelcontextprotocol/inspector python mcp_server.py
```

### 访问 FastAPI 文档
```
http://localhost:24009/docs
```

---

## 🐛 故障排查

### 常见问题

1. **MCP Server 无法启动**
   - 检查 Python 路径
   - 验证依赖安装：`pip list | grep fastmcp`
   - 查看 Claude Desktop 日志

2. **FastAPI 连接失败**
   - 确保 FastAPI 在端口 24009 运行
   - 检查防火墙设置
   - 验证 `.env` 配置

3. **工具调用超时**
   - 检查 MQTT 服务器连接
   - 验证设备在线状态
   - 增加超时时间（在 `mcp_server.py` 中）

详细排查：[INSTALL.md](./INSTALL.md#故障排查)

---

## 📚 扩展开发

### 添加新的 MCP 工具

1. **在 FastAPI 中添加路由** (`urls/v1.py`)
   ```python
   @v1_router.get("/new-endpoint")
   async def new_endpoint(request: Request):
       return {"result": "data"}
   ```

2. **在 MCP Server 中添加工具** (`mcp_server.py`)
   ```python
   @mcp.tool()
   async def new_tool() -> Dict[str, Any]:
       """工具描述"""
       return await make_request("GET", "/v1/new-endpoint")
   ```

3. **更新文档**
   - [API_MAPPING.md](./API_MAPPING.md)
   - [USAGE_EXAMPLES.md](./USAGE_EXAMPLES.md)

4. **添加测试** (`test_mcp.py`)

---

## 📝 最佳实践

### 工具命名
- 使用清晰、描述性的名称
- 查询工具以 `get_` 开头
- 控制工具以 `control_` 或 `set_` 开头

### 文档编写
- 在 docstring 中清晰说明功能
- 包含参数说明和返回值格式
- 提供使用场景示例

### 异常处理
- 捕获所有可能的异常
- 返回统一的错误格式
- 设置合理的超时时间

### 性能优化
- 使用异步 I/O（`async/await`）
- 批量操作时考虑并发
- 避免阻塞调用

---

## 🔗 相关资源

### 官方文档
- [FastMCP GitHub](https://github.com/jlowin/fastmcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [Claude Desktop](https://claude.ai/desktop)

### 本项目文档
- [README-MCP.md](./README-MCP.md) - 项目概述
- [INSTALL.md](./INSTALL.md) - 安装指南
- [API_MAPPING.md](./API_MAPPING.md) - API 映射
- [USAGE_EXAMPLES.md](./USAGE_EXAMPLES.md) - 使用示例

---

## 📄 版本信息

- **FastMCP**: v2.14+
- **Python**: 3.8+
- **FastAPI**: Latest
- **aiohttp**: 3.9.0+

---

## 📧 支持

如有问题或建议，请：
1. 查看文档
2. 运行测试脚本诊断
3. 检查日志文件
4. 提交 Issue

---

## 🎉 总结

本项目实现了一个完整的 MCP Server，作为沙盘智能控制系统的 AI 接口：

✅ **8 个 MCP 工具** - 覆盖所有 v1 API 端点
✅ **异步架构** - 高性能、非阻塞
✅ **易于使用** - 自然语言交互
✅ **完善文档** - 从入门到精通
✅ **测试脚本** - 快速验证功能
✅ **跨平台** - Windows/Linux/macOS

开始使用：[INSTALL.md](./INSTALL.md) 🚀
