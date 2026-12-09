from dataclasses import dataclass, replace
from typing import Callable

# ---- Shared plumbing: a registry and one cross-cutting behaviour ----
HANDLERS: dict[type, Callable] = {}
DB: dict[int, "TaskRow"] = {}


def handles(request_type: type):
    def register(fn):
        HANDLERS[request_type] = fn
        return fn
    return register


def send(request):
    handler = HANDLERS[type(request)]
    result = handler(request)
    print(f"  [log] {type(request).__name__} -> {result!r}")  # one place for logging, auth, timing
    return result


@dataclass(frozen=True)
class TaskRow:
    id: int
    title: str
    done: bool = False


# ---- features/add_task.py ----
@dataclass(frozen=True)
class AddTask:
    title: str


@handles(AddTask)
def add_task(cmd: AddTask) -> str:
    if not cmd.title.strip():
        return "title is required"
    task_id = len(DB) + 1
    DB[task_id] = TaskRow(task_id, cmd.title.strip())
    return f"#{task_id} created"


# ---- features/complete_task.py ----
@dataclass(frozen=True)
class CompleteTask:
    id: int


@handles(CompleteTask)
def complete_task(cmd: CompleteTask) -> str:
    if cmd.id not in DB:
        return f"#{cmd.id} not found"
    DB[cmd.id] = replace(DB[cmd.id], done=True)
    return f"#{cmd.id} done"


# ---- features/list_open_tasks.py ----
@dataclass(frozen=True)
class ListOpenTasks:
    pass


@handles(ListOpenTasks)
def list_open_tasks(_: ListOpenTasks) -> list[str]:
    return [f"#{t.id} {t.title}" for t in DB.values() if not t.done]


send(AddTask("Write the post"))
send(AddTask("   "))
send(AddTask("Run every snippet"))
send(CompleteTask(1))
send(CompleteTask(7))
send(ListOpenTasks())
