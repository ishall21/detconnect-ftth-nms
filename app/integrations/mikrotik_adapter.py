from dataclasses import dataclass


@dataclass
class RouterOsConfig:
    host: str
    username: str

def read_pppoe_sessions(config: RouterOsConfig) -> list[dict]:
    raise NotImplementedError("Implement with a read-only RouterOS API account.")
