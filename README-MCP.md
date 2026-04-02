# 沙盘智能控制系统 MCP Server

这是一个基于 FastMCP v2.14 的 MCP (Model Context Protocol) 服务器，作为 FastAPI 后端服务的代理，为大语言模型提供结构化的工具调用接口。

> 💡 **快速开始**: 查看 [INSTALL.md](./INSTALL.md) 获取详细的安装和配置指南。  
> 📖 **完整文档**: 查看 [MCP_PROJECT_OVERVIEW.md](./MCP_PROJECT_OVERVIEW.md) 了解项目全貌。  
> ⚡ **快速参考**: 查看 [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) 获取常用命令和参数。

## 功能特性

### 查询工具 (Query Tools)
1. **get_car_positions** - 获取所有车辆的实时位置信息
2. **get_temperature** - 获取当前环境温度
3. **get_humidity** - 获取当前环境湿度
4. **get_traffic_light_status** - 获取指定红绿灯状态
5. **get_all_traffic_lights** - 获取所有红绿灯状态

### 控制工具 (Control Tools)
1. **set_traffic_light_duration** - 设置红绿灯颜色和时长
2. **control_street_light** - 控制路灯开关
3. **control_strip_light** - 控制装饰灯带颜色

## 安装依赖

```bash
pip install -r requirements-mcp.txt
```

## 配置说明

在 `.env` 文件中配置后端服务器地址：

```env
# 后端 FastAPI 服务器配置
BACKEND_HOST=localhost
BACKEND_PORT=24009
```

如果未配置，默认使用 `http://localhost:24009`。

## 启动方式

### 方式一：直接运行（stdio transport）

```bash
python mcp_server.py
```

这将启动 MCP 服务器，使用标准输入输出进行通信（适合集成到 Claude Desktop 等客户端）。

### 方式二：在 Claude Desktop 中配置

编辑 Claude Desktop 的配置文件：

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

添加以下配置：

```json
{
  "mcpServers": {
    "sandtable": {
      "command": "python",
      "args": [
        "D:/git-sync/Sandtable/ai/asr-intent-recognition/fastapi-mqtt-server/mcp_server.py"
      ],
      "env": {
        "BACKEND_HOST": "localhost",
        "BACKEND_PORT": "24009"
      }
    }
  }
}
```

## 架构说明

```
┌─────────────┐         MCP Protocol          ┌──────────────┐
│   Claude    │ ◄────────────────────────────► │  MCP Server  │
│  (AI Model) │      (stdio transport)         │ (mcp_server) │
└─────────────┘                                └──────┬───────┘
                                                      │
                                                      │ aiohttp
                                                      │ (HTTP/JSON)
                                                      ▼
                                               ┌──────────────┐
                                               │   FastAPI    │
                                               │   Backend    │
                                               │  (port 24009)│
                                               └──────┬───────┘
                                                      │
                                                      │ MQTT
                                                      ▼
                                               ┌──────────────┐
                                               │ 物理沙盘设备  │
                                               └──────────────┘
```

## 使用示例

### 查询车辆位置
```
User: 现在车辆在哪里？
AI: [调用 get_car_positions 工具]
返回: {"cars": [...], "total": 2, "status": "success"}
```

### 控制红绿灯
```
User: 把3号红绿灯设为绿灯，持续30秒
AI: [调用 set_traffic_light_duration(traffic_id=3, color="green", left_time=30)]
返回: {"message": "红绿灯 3 设置成功：green 30秒", "status": "success"}
```

### 控制路灯
```
User: 打开所有路灯
AI: [调用 control_street_light(light_id=100, status=1)]
返回: {"message": "所有路灯开启好了", "status": "success"}
```

### 控制灯带
```
User: 把灯带设为红色
AI: [调用 control_strip_light(strip_id=100, rgb=[255, 0, 0])]
返回: {"message": "所有灯带打开好了（共 360 个灯珠）", "status": "success"}
```

## 技术特性

- **异步架构**: 使用 `asyncio` 和 `aiohttp` 实现全异步通信
- **FastMCP v2.14**: 使用最新的 FastMCP 框架和最佳实践
- **类型安全**: 完整的类型注解和参数验证
- **错误处理**: 完善的异常捕获和超时控制
- **易于理解**: 工具名称和描述针对大模型优化，便于理解和调用

## 开发说明

### 添加新工具

```python
@mcp.tool()
async def your_new_tool(param1: str, param2: int) -> Dict[str, Any]:
    """
    工具的简短描述（这会显示给 AI）
    
    详细说明工具的功能和使用场景。
    
    Args:
        param1: 参数1的说明
        param2: 参数2的说明
    
    Returns:
        返回值的说明
    """
    return await make_request("GET", "/v1/your-endpoint")
```

### 测试 MCP 工具

可以使用 MCP Inspector 进行测试：

```bash
npx @modelcontextprotocol/inspector python mcp_server.py
```

## 故障排查

### 连接后端失败
- 检查 FastAPI 服务是否在端口 24009 运行
- 验证 `.env` 文件中的 `BACKEND_HOST` 和 `BACKEND_PORT` 配置

### MCP 客户端无法连接
- 确保 Python 路径正确
- 检查 `requirements-mcp.txt` 的依赖是否已安装
- 查看 Claude Desktop 的日志文件

### 工具调用超时
- 检查 MQTT 服务器连接状态
- 增加 `aiohttp.ClientTimeout` 的超时时间

## 许可证

与主项目保持一致
