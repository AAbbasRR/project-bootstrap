from dataclasses import dataclass


@dataclass(frozen=True)
class Budget:
    total: int
    reserved: int
    always_loaded: int
    task_estimate: int
    available_for_references: int


def calculate(total: int, headroom_percent: int, always_loaded: int, task_estimate: int) -> Budget:
    if total <= 0 or always_loaded < 0 or task_estimate < 0 or not 0 <= headroom_percent <= 100:
        raise ValueError("invalid context budget values")
    reserved = total * headroom_percent // 100
    available = max(0, total - reserved - always_loaded - task_estimate)
    return Budget(total, reserved, always_loaded, task_estimate, available)
