"""Agent Connect subsystem.

This package adds the local gateway, device registry, pairing flow, and
protocol definitions used by AI Agent Alpha to reach companion devices.
"""

from .service import AgentConnectService, get_service

__all__ = ["AgentConnectService", "get_service"]
