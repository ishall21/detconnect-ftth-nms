from dataclasses import dataclass


@dataclass
class SnmpConfig:
    host: str
    version: str = "3"
    username: str | None = None

def poll_olt(config: SnmpConfig) -> dict:
    raise NotImplementedError("Implement after validating BDCOM firmware MIB/OIDs.")
