from dataclasses import dataclass, field

@dataclass(frozen=True)
class TrainConfig:
    """Condfig del entrenamiento"""
    test_size: float = 0.2
    random_state: int = 42
    target: str = "trip_count"
    