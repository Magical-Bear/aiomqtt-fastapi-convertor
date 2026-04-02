"""
启动 FastAPI 和 MCP Server 的辅助脚本

同时运行两个服务：
1. FastAPI 后端服务器 (端口 24009)
2. MCP Server (stdio transport)
"""
import os
import sys
import subprocess
import multiprocessing
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


def start_fastapi_server():
    """启动 FastAPI 服务器"""
    print("🚀 启动 FastAPI 服务器...")
    backend_port = int(os.getenv("BACKEND_PORT", "24009"))
    
    # 使用 uvicorn 启动
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "main:app",
        "--host", "0.0.0.0",
        "--port", str(backend_port),
        "--reload"  # 开发模式，文件变更自动重载
    ])


def start_mcp_server():
    """启动 MCP Server (stdio)"""
    print("🔧 MCP Server 已准备就绪")
    print("📝 请在 Claude Desktop 中配置 MCP Server")
    print(f"   配置文件路径: {get_claude_config_path()}")
    print("\n配置示例：")
    print_claude_config()


def get_claude_config_path():
    """获取 Claude Desktop 配置文件路径"""
    if sys.platform == "win32":
        return os.path.join(os.getenv("APPDATA"), "Claude", "claude_desktop_config.json")
    elif sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/Claude/claude_desktop_config.json")
    else:
        return "~/.config/Claude/claude_desktop_config.json"


def print_claude_config():
    """打印 Claude Desktop 配置示例"""
    current_dir = Path(__file__).parent.absolute()
    mcp_server_path = current_dir / "mcp_server.py"
    
    config = f"""
{{
  "mcpServers": {{
    "sandtable": {{
      "command": "{sys.executable}",
      "args": [
        "{str(mcp_server_path).replace(os.sep, '/')}"
      ],
      "env": {{
        "BACKEND_HOST": "localhost",
        "BACKEND_PORT": "24009"
      }}
    }}
  }}
}}
"""
    print(config)


def main():
    """主函数"""
    print("=" * 60)
    print("🏜️  沙盘智能控制系统 - 服务启动器")
    print("=" * 60)
    
    # 检查依赖
    print("\n📦 检查依赖...")
    try:
        import fastapi
        import aiohttp
        import fastmcp
        print("✅ 所有依赖已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("\n请运行以下命令安装依赖：")
        print("  pip install -r requirements-mcp.txt")
        return
    
    print("\n" + "=" * 60)
    print("启动模式选择：")
    print("  1. 仅启动 FastAPI 服务器 (端口 24009)")
    print("  2. 显示 MCP Server 配置说明")
    print("  3. 同时启动两个服务（多进程模式）")
    print("=" * 60)
    
    choice = input("\n请选择 (1/2/3): ").strip()
    
    if choice == "1":
        start_fastapi_server()
    elif choice == "2":
        start_mcp_server()
    elif choice == "3":
        # 使用多进程同时启动
        print("\n🚀 启动所有服务...")
        
        # 启动 FastAPI
        fastapi_process = multiprocessing.Process(target=start_fastapi_server)
        fastapi_process.start()
        
        print("\n✅ FastAPI 服务器已启动")
        print(f"   访问地址: http://localhost:{os.getenv('BACKEND_PORT', '24009')}")
        print(f"   API 文档: http://localhost:{os.getenv('BACKEND_PORT', '24009')}/docs")
        
        print("\n" + "=" * 60)
        start_mcp_server()
        
        # 等待 FastAPI 进程
        try:
            fastapi_process.join()
        except KeyboardInterrupt:
            print("\n\n⏹️  正在关闭服务...")
            fastapi_process.terminate()
            fastapi_process.join()
            print("✅ 所有服务已关闭")
    else:
        print("❌ 无效选择")


if __name__ == "__main__":
    main()
