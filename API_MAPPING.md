# FastAPI v1 路由到 MCP 工具映射

本文档展示了 FastAPI v1 API 端点与 MCP 工具之间的完整映射关系。

## 查询类 API (GET)

### 1. 车辆位置查询

| FastAPI | MCP Tool |
|---------|----------|
| `GET /v1/car-in-which-road` | `get_car_positions()` |

**FastAPI 调用示例：**
```bash
curl http://localhost:24009/v1/car-in-which-road
```

**MCP 工具调用：**
```python
# 在 MCP 客户端中
result = await get_car_positions()
```

**返回格式：**
```json
{
  "cars": [
    {
      "car_id": "0",
      "road_name": "广严大道",
      "near_building": "图书馆",
      "position": {"x": 500.0, "y": 350.0}
    }
  ],
  "total": 1,
  "status": "success"
}
```

---

### 2. 温度查询

| FastAPI | MCP Tool |
|---------|----------|
| `GET /v1/temperature` | `get_temperature()` |

**FastAPI 调用示例：**
```bash
curl http://localhost:24009/v1/temperature
```

**MCP 工具调用：**
```python
result = await get_temperature()
```

**返回格式：**
```json
{
  "temperature": "25.5",
  "status": "success"
}
```

---

### 3. 湿度查询

| FastAPI | MCP Tool |
|---------|----------|
| `GET /v1/humidity` | `get_humidity()` |

**FastAPI 调用示例：**
```bash
curl http://localhost:24009/v1/humidity
```

**MCP 工具调用：**
```python
result = await get_humidity()
```

**返回格式：**
```json
{
  "humidity": "60.2",
  "status": "success"
}
```

---

### 4. 单个红绿灯状态查询

| FastAPI | MCP Tool |
|---------|----------|
| `GET /v1/traffic-light/{traffic_id}` | `get_traffic_light_status(traffic_id)` |

**FastAPI 调用示例：**
```bash
curl http://localhost:24009/v1/traffic-light/0
```

**MCP 工具调用：**
```python
result = await get_traffic_light_status(traffic_id=0)
```

**参数说明：**
- `traffic_id`: 红绿灯编号 (0-4)

**返回格式：**
```json
{
  "traffic_id": 0,
  "color": "green",
  "left_time": 15,
  "status": "success"
}
```

---

### 5. 所有红绿灯状态查询

| FastAPI | MCP Tool |
|---------|----------|
| `GET /v1/traffic-lights` | `get_all_traffic_lights()` |

**FastAPI 调用示例：**
```bash
curl http://localhost:24009/v1/traffic-lights
```

**MCP 工具调用：**
```python
result = await get_all_traffic_lights()
```

**返回格式：**
```json
{
  "traffic_lights": [
    {"traffic_id": 0, "color": "green", "left_time": 15, "status": "success"},
    {"traffic_id": 1, "color": "red", "left_time": 30, "status": "success"},
    {"traffic_id": 2, "color": "yellow", "left_time": 3, "status": "success"},
    {"traffic_id": 3, "color": "green", "left_time": 20, "status": "success"},
    {"traffic_id": 4, "color": "red", "left_time": 25, "status": "success"}
  ],
  "status": "success"
}
```

---

## 控制类 API (POST)

### 6. 设置红绿灯时长

| FastAPI | MCP Tool |
|---------|----------|
| `POST /v1/traffic-light/duration` | `set_traffic_light_duration(traffic_id, color, left_time)` |

**FastAPI 调用示例：**
```bash
curl -X POST http://localhost:24009/v1/traffic-light/duration \
  -H "Content-Type: application/json" \
  -d '{
    "traffic_id": 0,
    "color": "green",
    "left_time": 30
  }'
```

**MCP 工具调用：**
```python
result = await set_traffic_light_duration(
    traffic_id=0,
    color="green",  # 或 "red", "yellow", "红灯", "绿灯", "黄灯"
    left_time=30
)
```

**参数说明：**
- `traffic_id`: 红绿灯编号 (0-4)
- `color`: 灯的颜色，支持英文 (red/green/yellow) 或中文 (红灯/绿灯/黄灯)
- `left_time`: 持续时间（秒）

**返回格式：**
```json
{
  "message": "红绿灯 0 设置成功：green 30秒",
  "status": "success"
}
```

---

### 7. 控制路灯

| FastAPI | MCP Tool |
|---------|----------|
| `POST /v1/street-light/control` | `control_street_light(light_id, status)` |

**FastAPI 调用示例：**
```bash
curl -X POST http://localhost:24009/v1/street-light/control \
  -H "Content-Type: application/json" \
  -d '{
    "light_id": 0,
    "status": 1
  }'
```

**MCP 工具调用：**
```python
result = await control_street_light(
    light_id=0,    # 0-6，或 100 表示所有路灯
    status=1       # 0=关闭，1=开启
)
```

**参数说明：**
- `light_id`: 路灯编号 (0-6)，特殊值 100 表示控制所有路灯
- `status`: 0=关闭，1=开启

**返回格式：**
```json
{
  "message": "0号路灯开启好了",
  "status": "success"
}
```

**控制所有路灯：**
```python
result = await control_street_light(light_id=100, status=1)
# 返回: {"message": "所有路灯开启好了", "status": "success"}
```

---

### 8. 控制灯带

| FastAPI | MCP Tool |
|---------|----------|
| `POST /v1/strip-light/control` | `control_strip_light(strip_id, rgb)` |

**FastAPI 调用示例：**
```bash
curl -X POST http://localhost:24009/v1/strip-light/control \
  -H "Content-Type: application/json" \
  -d '{
    "strip_id": 0,
    "rgb": [255, 0, 0]
  }'
```

**MCP 工具调用：**
```python
result = await control_strip_light(
    strip_id=0,           # 0-5，或 100 表示所有灯带
    rgb=[255, 0, 0]       # RGB 颜色值 [R, G, B]
)
```

**参数说明：**
- `strip_id`: 灯带编号 (0-5)，特殊值 100 表示控制所有灯带
- `rgb`: RGB 颜色值列表，格式 [R, G, B]，每个值范围 0-255

**常用颜色示例：**
```python
# 红色
await control_strip_light(strip_id=0, rgb=[255, 0, 0])

# 绿色
await control_strip_light(strip_id=0, rgb=[0, 255, 0])

# 蓝色
await control_strip_light(strip_id=0, rgb=[0, 0, 255])

# 白色
await control_strip_light(strip_id=0, rgb=[255, 255, 255])

# 关闭（黑色）
await control_strip_light(strip_id=0, rgb=[0, 0, 0])

# 控制所有灯带
await control_strip_light(strip_id=100, rgb=[255, 0, 0])
```

**返回格式：**
```json
{
  "message": "灯带 0 颜色设置成功：RGB[255, 0, 0]（60 个灯珠）",
  "status": "success"
}
```

---

## 完整映射表

| # | FastAPI 端点 | HTTP 方法 | MCP 工具 | 功能描述 |
|---|-------------|----------|----------|---------|
| 1 | `/v1/car-in-which-road` | GET | `get_car_positions()` | 获取所有车辆位置信息 |
| 2 | `/v1/temperature` | GET | `get_temperature()` | 获取环境温度 |
| 3 | `/v1/humidity` | GET | `get_humidity()` | 获取环境湿度 |
| 4 | `/v1/traffic-light/{id}` | GET | `get_traffic_light_status(traffic_id)` | 获取指定红绿灯状态 |
| 5 | `/v1/traffic-lights` | GET | `get_all_traffic_lights()` | 获取所有红绿灯状态 |
| 6 | `/v1/traffic-light/duration` | POST | `set_traffic_light_duration(...)` | 设置红绿灯颜色和时长 |
| 7 | `/v1/street-light/control` | POST | `control_street_light(...)` | 控制路灯开关 |
| 8 | `/v1/strip-light/control` | POST | `control_strip_light(...)` | 控制灯带颜色 |

---

## 使用注意事项

### 1. 异步调用
所有 MCP 工具都是异步函数，必须使用 `await` 关键字：

```python
# ✅ 正确
result = await get_temperature()

# ❌ 错误
result = get_temperature()  # 这会返回一个协程对象
```

### 2. 错误处理
工具调用可能返回错误状态：

```python
result = await get_temperature()

if result.get("status") == "success":
    temp = result.get("temperature")
    print(f"当前温度: {temp}°C")
elif result.get("status") == "error":
    error_msg = result.get("message")
    print(f"获取失败: {error_msg}")
```

### 3. 参数验证
FastAPI 和 MCP 都会进行参数验证：

```python
# 红绿灯 ID 必须在 0-4 范围内
await get_traffic_light_status(traffic_id=10)  # ❌ 会失败

# RGB 值必须在 0-255 范围内
await control_strip_light(strip_id=0, rgb=[300, 0, 0])  # ❌ 会失败

# 颜色支持中英文
await set_traffic_light_duration(0, "绿灯", 30)  # ✅ 正确
await set_traffic_light_duration(0, "green", 30)  # ✅ 正确
```

### 4. 超时设置
所有请求默认超时时间为 30 秒，可在 `mcp_server.py` 中修改：

```python
async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as response:
    # ...
```

---

## 测试 API 映射

### 使用 test_mcp.py 测试

```bash
python test_mcp.py
```

### 使用 FastAPI 文档测试

1. 启动 FastAPI 服务器
2. 访问 http://localhost:24009/docs
3. 使用交互式文档测试每个端点

### 使用 MCP Inspector 测试

```bash
npx @modelcontextprotocol/inspector python mcp_server.py
```

---

## 扩展 API

如果需要添加新的 API 端点和 MCP 工具：

1. **在 FastAPI 中添加路由** (`urls/v1.py`)
   ```python
   @v1_router.get("/new-endpoint")
   async def new_endpoint(request: Request):
       # 实现逻辑
       return {"result": "data"}
   ```

2. **在 MCP Server 中添加工具** (`mcp_server.py`)
   ```python
   @mcp.tool()
   async def new_tool_name() -> Dict[str, Any]:
       """工具描述（给 AI 看的）"""
       return await make_request("GET", "/v1/new-endpoint")
   ```

3. **更新本文档**，添加映射关系

4. **更新测试脚本** (`test_mcp.py`)，添加测试用例
