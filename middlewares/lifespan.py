import contextlib
import os
import asyncio
import aiomqtt
import tomllib
from fastapi import FastAPI
from contextlib import asynccontextmanager
from middlewares.async_queue import AsyncTopicQueue


with open("configs/mqtt_topics.toml", "rb") as f:
    mqtt_configs = tomllib.load(f)


async def listen(client, async_queue):
    async for message in client.messages:
        entity = [entity for entity, topics in mqtt_configs.items() if str(message.topic) == topics.get("subscribe", None)][0]
        payload = message.payload.decode()
        print(f"Received message: {entity} -> {payload}")
        if entity != "traffic_lights":
            async_queue.push(entity, payload)
        else:
            async_queue.push(f"{entity}_{payload.split('_')[0]}", payload)


@asynccontextmanager
async def mqtt_lifespan(server: FastAPI):
    async_queue = AsyncTopicQueue()
    publish_dict = {}
    
    mqtt_server = os.getenv("MQTT_SERVER")
    mqtt_port = int(os.getenv("MQTT_PORT"))
    
    print(f"正在连接到MQTT服务器: {mqtt_server}:{mqtt_port}")
    
    async with aiomqtt.Client(
        hostname=mqtt_server, 
        port=mqtt_port,
        timeout=10  # 连接超时时间设为10秒
    ) as client:
        print("MQTT连接成功！")
        
        # 订阅主题
        for entity, topics in mqtt_configs.items():
            if "subscribe" in topics:
                await client.subscribe(topics["subscribe"])
                print(f"已订阅主题: {topics['subscribe']}")
                async_queue._get_queue(entity)
            if "publish" in topics:
                publish_dict[entity] = topics["publish"]

        
        loop = asyncio.get_event_loop()
        task = loop.create_task(listen(client, async_queue))
        server.state.mqtt_client = client
        server.state.mqtt_async_queue = async_queue
        server.state.mqtt_publish_dict = publish_dict
        
        yield
        
        # 清理资源
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        print("MQTT连接已关闭")
            










