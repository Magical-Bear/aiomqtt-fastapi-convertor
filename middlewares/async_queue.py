import asyncio
from typing import Any, Optional, Dict


class AsyncTopicQueue:  
    def __init__(self, default_timeout: int = 45):
        # 存储所有 topic 的队列
        self._queues: Dict[str, asyncio.Queue] = {}
        # 默认超时时间
        self._default_timeout = 45

    def _get_queue(self, topic: str) -> asyncio.Queue:
        """获取指定topic的队列，如果不存在则自动创建"""
        if topic not in self._queues:
            self._queues[topic] = asyncio.Queue(maxsize=1)
        return self._queues[topic]

    def push(self, topic: str, data: Any) -> None:
        """
        存入数据。
        注意：这是非阻塞的，因为我们策略是'踢掉旧数据'，所以不需要 await。
        """
        q = self._get_queue(topic)
        
        # 如果队列满了，强制移除旧数据
        if q.full():
            try:
                q.get_nowait()
            except asyncio.QueueEmpty:
                pass  # 并发极端情况下可能已经被取走，忽略
        
        # 放入新数据
        try:
            q.put_nowait(data)
        except asyncio.QueueFull:
            # 极罕见的并发情况：刚移除完又满了（通常不会发生，除非有多个生产者极速并发）
            # 再次尝试移除并放入，或者选择忽略
            pass

    async def pop(self, topic: str, timeout: Optional[float] = None) -> Any:
        """
        取出数据。
        
        :param topic: 队列的Key
        :param timeout: 等待秒数，默认为 45秒。
        :return: 最新数据 或 None (如果超时)
        """
        q = self._get_queue(topic)
        
        wait_time = timeout if timeout is not None else self._default_timeout
        
        try:
            # Python 3.11 使用 asyncio.timeout 上下文管理器更优雅，
            # 但 asyncio.wait_for 在处理单次等待时依然非常简洁通用。
            item = await asyncio.wait_for(q.get(), timeout=wait_time)
            return item
        except (asyncio.TimeoutError, TimeoutError):
            # 超时返回 None
            return None
    
    def active_topics(self) -> list[str]:
        """查看当前有哪些活跃的队列"""
        return list(self._queues.keys())

    def clear_topic(self, topic: str):
        """清理不再使用的 topic 以释放内存"""
        if topic in self._queues:
            del self._queues[topic]
        elif topic == "all":
            self._queues.clear()