"""
MCP Server 测试脚本

用于测试 MCP Server 与 FastAPI 后端的通信是否正常
"""
import asyncio
import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from mcp_server import (
    get_car_positions,
    get_temperature,
    get_humidity,
    get_traffic_light_status,
    get_all_traffic_lights,
    set_traffic_light_duration,
    control_street_light,
    control_strip_light,
    BACKEND_URL
)


async def test_query_tools():
    """测试查询工具"""
    print("=" * 60)
    print("🧪 测试查询工具")
    print("=" * 60)
    
    print(f"\n📡 后端服务器: {BACKEND_URL}")
    
    # 测试车辆位置
    print("\n1️⃣  测试获取车辆位置...")
    result = await get_car_positions()
    print(f"   结果: {result}")
    
    # 测试温度
    print("\n2️⃣  测试获取温度...")
    result = await get_temperature()
    print(f"   结果: {result}")
    
    # 测试湿度
    print("\n3️⃣  测试获取湿度...")
    result = await get_humidity()
    print(f"   结果: {result}")
    
    # 测试单个红绿灯
    print("\n4️⃣  测试获取红绿灯状态 (ID=0)...")
    result = await get_traffic_light_status(0)
    print(f"   结果: {result}")
    
    # 测试所有红绿灯
    print("\n5️⃣  测试获取所有红绿灯...")
    result = await get_all_traffic_lights()
    print(f"   结果: {result}")


async def test_control_tools():
    """测试控制工具"""
    print("\n" + "=" * 60)
    print("🎮 测试控制工具")
    print("=" * 60)
    
    # 测试设置红绿灯
    print("\n1️⃣  测试设置红绿灯 (ID=0, green, 30秒)...")
    result = await set_traffic_light_duration(0, "green", 30)
    print(f"   结果: {result}")
    
    await asyncio.sleep(1)
    
    # 测试控制路灯
    print("\n2️⃣  测试开启路灯 (ID=0)...")
    result = await control_street_light(0, 1)
    print(f"   结果: {result}")
    
    await asyncio.sleep(1)
    
    # 测试控制灯带
    print("\n3️⃣  测试设置灯带颜色 (ID=0, 红色)...")
    result = await control_strip_light(0, [255, 0, 0])
    print(f"   结果: {result}")


async def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("🏜️  沙盘智能控制系统 - MCP Server 测试")
    print("=" * 60)
    
    print("\n⚠️  注意：测试前请确保 FastAPI 服务器正在运行")
    print(f"   启动命令: python main.py")
    print(f"   运行端口: {BACKEND_URL}")
    
    input("\n按 Enter 键开始测试...")
    
    # 运行测试
    try:
        await test_query_tools()
        
        print("\n" + "=" * 60)
        choice = input("\n是否测试控制工具？(y/N): ").strip().lower()
        
        if choice == 'y':
            await test_control_tools()
        
        print("\n" + "=" * 60)
        print("✅ 测试完成")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
