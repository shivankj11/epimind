"""
Core structures for shared task queue and result board.

- TaskQueue: FIFO, thread-safe enqueue/dequeue for tasks (strings for now)
- ResultBoard: thread-safe published text storage
- route_agent_response(): helper to route AgentResponse from agents.py

Designed to align with plan in `plan.txt` and AgentResponse in `agents.py`:
    AgentResponse.type ∈ {"publish", "task"}
    AgentResponse.text: str

You can wire these into an orchestration loop elsewhere, e.g.:

    from agents import Agent, Agents, AgentResponse
    from task_system import TaskQueue, ResultBoard, route_agent_response

    task_q = TaskQueue()
    board = ResultBoard()

    task_q.enqueue("[user task]")
    while not task_q.empty():
        task = task_q.dequeue()
        for agent in Agents:  # assuming pre-instantiated agents
            resp: AgentResponse = agent.message(task)  # ensure Agent.message returns AgentResponse
            route_agent_response(resp, task_q, board)

    print(board.snapshot())

Note: ensure `Agent.message()` returns an AgentResponse.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from threading import Lock
from typing import Deque, List, Optional


class TaskQueue:
    """A simple, thread-safe FIFO queue for tasks (strings by default)."""

    def __init__(self) -> None:
        self._q: Deque[str] = deque()
        self._lock = Lock()

    def enqueue(self, task: str) -> None:
        """Add a task to the queue."""
        with self._lock:
            self._q.append(task)

    def dequeue(self) -> Optional[str]:
        """Remove and return the next task, or None if empty."""
        with self._lock:
            if self._q:
                return self._q.popleft()
            return None

    def see_all(self) -> List[str]:
        with self._lock:
            return list(self._q)

    def empty(self) -> bool:
        with self._lock:
            return not self._q

    def size(self) -> int:
        with self._lock:
            return len(self._q)

    def peek(self) -> Optional[str]:
        with self._lock:
            if self._q:
                return self._q[0]
            return None


class ResultBoard:
    """A simple, thread-safe board to collect published outputs."""

    def __init__(self) -> None:
        self._items: List[str] = []
        self._lock = Lock()

    def publish(self, text: str) -> None:
        with self._lock:
            self._items.append(text)

    def snapshot(self) -> List[str]:
        """Return a shallow copy of the current published items."""
        with self._lock:
            return list(self._items)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()


def route_agent_response(response, task_q: TaskQueue, board: ResultBoard) -> None:
    """Route an AgentResponse to the task queue or result board.

    `response` is expected to be compatible with `agents.AgentResponse` and
    have fields: `type` ("publish" | "task") and `text` (str).
    """
    if response is None:
        return

    rtype = response['type']

    if rtype == "publish" and isinstance(response['text'], str):
        board.publish((response['text'], response['description']))
