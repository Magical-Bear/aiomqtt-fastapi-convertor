# MCP 工具使用示例

本文档展示如何在 Claude Desktop 中使用沙盘智能控制系统的 MCP 工具。

---

## 🚗 查询车辆位置

### 场景 1: 询问车辆在哪里

**用户提问：**
```
现在车辆在哪里？
```

**Claude 的响应流程：**
1. 调用 `get_car_positions()` 工具
2. 解析返回的数据
3. 用自然语言回答

**工具返回数据示例：**
```json
{
  "cars": [
    {
      "car_id": "0",
      "road_name": "广严大道",
      "near_building": "图书馆",
      "position": {"x": 500.0, "y": 350.0}
    },
    {
      "car_id": "1",
      "road_name": "至善北路",
      "near_building": "体育馆",
      "position": {"x": 900.0, "y": 400.0}
    }
  ],
  "total": 2,
  "status": "success"
}
```

**Claude 的回答：**
```
目前有2辆车在沙盘上：

🚗 0号车
- 位置：广严大道
- 附近建筑：图书馆
- 坐标：(500.0, 350.0)

🚗 1号车
- 位置：至善北路
- 附近建筑：体育馆
- 坐标：(900.0, 400.0)
```

---

## 🌡️ 查询环境数据

### 场景 2: 询问温度和湿度

**用户提问：**
```
现在的温度和湿度是多少？
```

**Claude 的响应流程：**
1. 同时调用 `get_temperature()` 和 `get_humidity()` 工具
2. 整合数据
3. 回答用户

**工具返回数据：**
```json
// get_temperature()
{
  "temperature": "25.5",
  "status": "success"
}

// get_humidity()
{
  "humidity": "60.2",
  "status": "success"
}
```

**Claude 的回答：**
```
当前环境状况：
🌡️ 温度：25.5°C
💧 湿度：60.2%

环境舒适，温湿度都在适宜范围内。
```

---

## 🚦 查询红绿灯状态

### 场景 3: 查询单个红绿灯

**用户提问：**
```
3号红绿灯现在是什么状态？
```

**Claude 调用：**
```python
get_traffic_light_status(traffic_id=3)
```

**工具返回：**
```json
{
  "traffic_id": 3,
  "color": "green",
  "left_time": 15,
  "status": "success"
}
```

**Claude 的回答：**
```
3号红绿灯目前是 🟢 绿灯，还剩 15 秒。
```

---

### 场景 4: 查询所有红绿灯

**用户提问：**
```
所有红绿灯的状态是什么？
```

**Claude 调用：**
```python
get_all_traffic_lights()
```

**工具返回：**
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

**Claude 的回答：**
```
所有红绿灯的当前状态：

🚦 0号灯：🟢 绿灯 (15秒)
🚦 1号灯：🔴 红灯 (30秒)
🚦 2号灯：🟡 黄灯 (3秒)
🚦 3号灯：🟢 绿灯 (20秒)
🚦 4号灯：🔴 红灯 (25秒)

其中2个绿灯、2个红灯、1个黄灯。
```

---

## 🎮 控制红绿灯

### 场景 5: 设置单个红绿灯

**用户请求：**
```
把2号红绿灯设为绿灯，持续40秒
```

**Claude 调用：**
```python
set_traffic_light_duration(
    traffic_id=2,
    color="green",
    left_time=40
)
```

**工具返回：**
```json
{
  "message": "红绿灯 2 设置成功：green 40秒",
  "status": "success"
}
```

**Claude 的回答：**
```
✅ 已成功将2号红绿灯设置为 🟢 绿灯，持续时间40秒。
```

---

### 场景 6: 批量控制红绿灯

**用户请求：**
```
把所有红绿灯都设为绿灯30秒
```

**Claude 调用：**
```python
# Claude 会依次调用5次
for traffic_id in range(5):
    await set_traffic_light_duration(
        traffic_id=traffic_id,
        color="green",
        left_time=30
    )
```

**Claude 的回答：**
```
✅ 已成功设置所有红绿灯：
- 0号灯：🟢 绿灯 30秒
- 1号灯：🟢 绿灯 30秒
- 2号灯：🟢 绿灯 30秒
- 3号灯：🟢 绿灯 30秒
- 4号灯：🟢 绿灯 30秒

所有路口现在都可以通行。
```

---

## 💡 控制路灯

### 场景 7: 开启单个路灯

**用户请求：**
```
打开3号路灯
```

**Claude 调用：**
```python
control_street_light(light_id=3, status=1)
```

**工具返回：**
```json
{
  "message": "3号路灯开启好了",
  "status": "success"
}
```

**Claude 的回答：**
```
✅ 3号路灯已开启。
```

---

### 场景 8: 控制所有路灯

**用户请求：**
```
把所有路灯都关掉
```

**Claude 调用：**
```python
control_street_light(light_id=100, status=0)
```

**工具返回：**
```json
{
  "message": "所有路灯关闭好了",
  "status": "success"
}
```

**Claude 的回答：**
```
✅ 已关闭所有路灯。
```

---

### 场景 9: 根据时间智能控制

**用户请求：**
```
现在是晚上8点，帮我调整路灯
```

**Claude 的逻辑：**
1. 理解晚上需要开灯
2. 调用 `control_street_light(light_id=100, status=1)`

**Claude 的回答：**
```
晚上8点了，我已经帮你打开所有路灯。
✅ 所有路灯已开启，确保道路照明充足。
```

---

## 🌈 控制装饰灯带

### 场景 10: 设置单条灯带颜色

**用户请求：**
```
把1号灯带设为红色
```

**Claude 调用：**
```python
control_strip_light(strip_id=1, rgb=[255, 0, 0])
```

**工具返回：**
```json
{
  "message": "灯带 1 颜色设置成功：RGB[255, 0, 0]（60 个灯珠）",
  "status": "success"
}
```

**Claude 的回答：**
```
✅ 1号灯带已设置为红色（60个灯珠）。
```

---

### 场景 11: 设置所有灯带

**用户请求：**
```
把所有灯带设为蓝色
```

**Claude 调用：**
```python
control_strip_light(strip_id=100, rgb=[0, 0, 255])
```

**工具返回：**
```json
{
  "message": "所有灯带打开好了（共 360 个灯珠）",
  "status": "success"
}
```

**Claude 的回答：**
```
✅ 所有灯带已设置为蓝色（共360个灯珠）。
```

---

### 场景 12: 关闭灯带

**用户请求：**
```
关掉所有装饰灯
```

**Claude 调用：**
```python
control_strip_light(strip_id=100, rgb=[0, 0, 0])
```

**工具返回：**
```json
{
  "message": "所有灯带关闭好了（共 360 个灯珠）",
  "status": "success"
}
```

**Claude 的回答：**
```
✅ 所有装饰灯带已关闭。
```

---

### 场景 13: 创意颜色设置

**用户请求：**
```
给沙盘来个温馨的氛围，用暖色调
```

**Claude 的逻辑：**
1. 理解"温馨"和"暖色调"
2. 选择橙黄色 RGB(255, 150, 0)
3. 调用工具

**Claude 调用：**
```python
control_strip_light(strip_id=100, rgb=[255, 150, 0])
```

**Claude 的回答：**
```
好的！我已经将所有灯带设置为温暖的橙黄色 🟠
这种暖色调会营造出舒适温馨的氛围。

✅ 所有灯带已设置完成（共360个灯珠）
```

---

## 🎯 复杂场景组合

### 场景 14: 夜间模式

**用户请求：**
```
设置夜间模式
```

**Claude 的逻辑：**
1. 打开所有路灯（安全照明）
2. 设置灯带为柔和的暖白色
3. 延长红绿灯时长（减少夜间急刹车）

**Claude 调用：**
```python
# 1. 打开路灯
await control_street_light(light_id=100, status=1)

# 2. 设置灯带为暖白色
await control_strip_light(strip_id=100, rgb=[255, 220, 180])

# 3. 延长所有绿灯时长
for i in range(5):
    await set_traffic_light_duration(i, "green", 45)
```

**Claude 的回答：**
```
✅ 夜间模式已设置：

🌙 照明系统：
- 所有路灯已开启
- 装饰灯设为柔和暖白色

🚦 交通系统：
- 所有红绿灯绿灯时长延长至45秒
- 便于夜间车辆安全通行

一切就绪，祝你晚安！
```

---

### 场景 15: 交通管制

**用户请求：**
```
广严大道有车辆事故，需要临时管制
```

**Claude 的逻辑：**
1. 查询车辆位置，确认广严大道情况
2. 将相关路口红绿灯设为红灯
3. 报告管制情况

**Claude 调用：**
```python
# 1. 查询车辆
cars = await get_car_positions()

# 2. 假设0号和1号灯控制广严大道
await set_traffic_light_duration(0, "red", 300)  # 5分钟
await set_traffic_light_duration(1, "red", 300)
```

**Claude 的回答：**
```
⚠️ 交通管制已启动：

📍 管制区域：广严大道
🚦 措施：
- 0号红绿灯：🔴 红灯 300秒（5分钟）
- 1号红绿灯：🔴 红灯 300秒（5分钟）

🚗 当前车辆状况：
- 检测到1辆车在广严大道（图书馆附近）

请确保现场安全后再解除管制。
```

---

### 场景 16: 节日氛围

**用户请求：**
```
今天是春节，布置一下节日氛围
```

**Claude 调用：**
```python
# 设置灯带为中国红
await control_strip_light(strip_id=100, rgb=[255, 0, 0])

# 打开所有路灯
await control_street_light(light_id=100, status=1)
```

**Claude 的回答：**
```
🎊 春节快乐！节日氛围已布置完成：

🏮 装饰灯光：
- 所有灯带设置为喜庆的中国红
- 共360个灯珠营造节日氛围

💡 照明系统：
- 所有路灯已开启，让城市更加明亮

祝你新春快乐，万事如意！🧧
```

---

## 🤖 智能决策示例

### 场景 17: 基于实时数据的建议

**用户请求：**
```
帮我分析现在的交通状况
```

**Claude 的逻辑：**
1. 查询所有车辆位置
2. 查询所有红绿灯状态
3. 分析并提供建议

**Claude 调用：**
```python
cars = await get_car_positions()
lights = await get_all_traffic_lights()
```

**Claude 的回答：**
```
📊 当前交通状况分析：

🚗 车辆分布：
- 共2辆车在道路上
- 0号车：广严大道（图书馆附近）
- 1号车：至善北路（体育馆附近）

🚦 红绿灯状态：
- 绿灯：2个（0号、3号）
- 红灯：2个（1号、4号）
- 黄灯：1个（2号，即将变化）

💡 建议：
- 交通流量较低，整体畅通
- 2号红绿灯即将变化，提醒司机注意
- 无需特殊调整，保持当前配置即可

整体交通状况良好！✅
```

---

## 📝 使用技巧

### 1. 自然语言交互
你不需要记住具体的工具名称，直接用自然语言提问：

```
✅ "车在哪里？"
✅ "打开路灯"
✅ "把灯带设为红色"
✅ "3号红绿灯改成绿灯"
```

### 2. 支持中英文
颜色等参数支持中英文：

```
✅ "红灯" 或 "red"
✅ "绿灯" 或 "green"
✅ "黄灯" 或 "yellow"
```

### 3. 批量操作
可以一次请求多个操作：

```
"打开所有路灯，把灯带设为蓝色，并查询车辆位置"
```

Claude 会自动：
1. 调用 `control_street_light(100, 1)`
2. 调用 `control_strip_light(100, [0,0,255])`
3. 调用 `get_car_positions()`
4. 整合结果回答你

### 4. 上下文理解
Claude 会记住对话上下文：

```
你：车在哪里？
Claude：[显示车辆位置]

你：把那个位置的红绿灯变成绿灯
Claude：[理解"那个位置"指的是车辆所在路口，自动调用相应工具]
```

---

## ⚠️ 注意事项

1. **确保服务运行**：使用 MCP 工具前，确保 FastAPI 服务器在 24009 端口运行
2. **参数范围**：注意各参数的有效范围（红绿灯 0-4，路灯 0-6，灯带 0-5）
3. **特殊值 100**：在路灯和灯带中，100 表示"所有设备"
4. **超时处理**：如果操作超时，Claude 会提示检查设备连接

---

## 🎓 更多创意用法

- **语音控制**：通过 Claude 的语音功能，实现语音控制沙盘
- **自动化场景**：创建"上班模式"、"下班模式"等预设场景
- **数据监控**：定期查询环境数据，生成报表
- **智能调度**：根据车流量自动调整红绿灯时长

发挥你的创意，探索更多可能！🚀
