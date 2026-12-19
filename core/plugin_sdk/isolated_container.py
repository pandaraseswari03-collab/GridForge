"""Process-isolated execution for explicitly configured plugin workers.

This process boundary contains crashes and timeouts; it is not a complete OS
sandbox. A child retains the host user's filesystem/network permissions unless
launched under an external OS/container policy. Never pass Application, Core,
Qt, or live service objects through this API.
"""
from __future__ import annotations

import json
import multiprocessing
import re
import threading
import uuid
from dataclasses import dataclass
from multiprocessing.connection import Connection
from typing import Any, Mapping

_PROTOCOL = 1
_PLUGIN_ID = re.compile(r"^[a-z][a-z0-9_.-]{1,127}$")
_MODULE = re.compile(r"^[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*$")
_IDENT = re.compile(r"^[A-Za-z_]\w*$")


class PluginContainerError(RuntimeError):
    """Base class for worker lifecycle and protocol failures."""


class PluginContainerTimeout(PluginContainerError):
    """The plugin worker exceeded its execution deadline."""


class PluginContainerCrashed(PluginContainerError):
    """The plugin worker exited or its IPC channel failed."""


class PluginContainerProtocolError(PluginContainerError):
    """The worker violated the bounded JSON IPC contract."""


def _json_bytes(value: Any, limit: int, label: str) -> bytes:
    try:
        raw = json.dumps(value, ensure_ascii=False, allow_nan=False,
                         separators=(",", ":")).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise PluginContainerProtocolError(f"{label} must be JSON-compatible") from exc
    if len(raw) > limit:
        raise PluginContainerProtocolError(f"{label} exceeds {limit} bytes")
    return raw


def _decode(raw: bytes, limit: int) -> dict[str, Any]:
    if len(raw) > limit:
        raise PluginContainerProtocolError("worker message exceeds size limit")
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PluginContainerProtocolError("worker returned invalid JSON") from exc
    if not isinstance(value, dict) or value.get("protocol") != _PROTOCOL:
        raise PluginContainerProtocolError("invalid worker protocol envelope")
    return value


@dataclass(frozen=True, slots=True)
class PluginContainerSpec:
    """Explicit worker entry point and resource ceilings."""

    plugin_id: str
    module_name: str
    class_name: str
    config: Mapping[str, Any] | None = None
    startup_timeout_seconds: float = 10.0
    request_timeout_seconds: float = 5.0
    cpu_time_limit_seconds: int = 10
    memory_limit_bytes: int = 512 * 1024 * 1024
    max_request_bytes: int = 1_048_576
    max_response_bytes: int = 1_048_576
    max_open_files: int = 32

    def __post_init__(self) -> None:
        if not isinstance(self.plugin_id, str) or not _PLUGIN_ID.fullmatch(self.plugin_id):
            raise ValueError("plugin_id must be a canonical lowercase identifier")
        if not isinstance(self.module_name, str) or not _MODULE.fullmatch(self.module_name):
            raise ValueError("module_name must be a dotted Python module identifier")
        if not isinstance(self.class_name, str) or not _IDENT.fullmatch(self.class_name):
            raise ValueError("class_name must be a Python identifier")
        for name in ("startup_timeout_seconds", "request_timeout_seconds"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
                raise ValueError(f"{name} must be positive")
        for name in ("cpu_time_limit_seconds", "memory_limit_bytes",
                     "max_request_bytes", "max_response_bytes", "max_open_files"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if self.max_request_bytes > 16 * 1024 * 1024 or self.max_response_bytes > 16 * 1024 * 1024:
            raise ValueError("IPC message limits cannot exceed 16 MiB")
        config = {} if self.config is None else self.config
        if not isinstance(config, Mapping):
            raise TypeError("config must be a mapping")
        _json_bytes(dict(config), self.max_request_bytes, "plugin config")


def _apply_limits(spec: dict[str, Any]) -> None:
    """Apply best-effort POSIX limits before importing third-party code."""
    try:
        import resource
    except ImportError:
        return
    for name, maximum in (
        ("RLIMIT_CPU", spec["cpu_time_limit_seconds"]),
        ("RLIMIT_AS", spec["memory_limit_bytes"]),
        ("RLIMIT_NOFILE", spec["max_open_files"]),
        ("RLIMIT_CORE", 0),
    ):
        resource_id = getattr(resource, name, None)
        if resource_id is None:
            continue
        try:
            _soft, hard = resource.getrlimit(resource_id)
            ceiling = maximum if hard == resource.RLIM_INFINITY else min(maximum, hard)
            resource.setrlimit(resource_id, (ceiling, ceiling))
        except (OSError, ValueError):
            continue


def _worker(connection: Connection, spec: dict[str, Any]) -> None:
    """Spawn-safe worker; receives and sends JSON bytes, never pickle payloads."""
    try:
        _apply_limits(spec)
        from importlib import import_module
        plugin_type = getattr(import_module(spec["module_name"]), spec["class_name"])
        if not isinstance(plugin_type, type):
            raise TypeError("plugin entry point must be a class")
        plugin = plugin_type()
        initialize = getattr(plugin, "initialize", None)
        if callable(initialize):
            initialize(spec["config"])
        connection.send_bytes(_json_bytes(
            {"protocol": _PROTOCOL, "type": "ready", "plugin_id": spec["plugin_id"]},
            spec["max_response_bytes"], "startup response"))
        while True:
            request = _decode(connection.recv_bytes(spec["max_request_bytes"]),
                              spec["max_request_bytes"])
            request_id = request.get("request_id")
            if not isinstance(request_id, str):
                raise ValueError("request_id must be a string")
            if request.get("operation") == "shutdown":
                shutdown = getattr(plugin, "shutdown", None)
                if callable(shutdown):
                    shutdown()
                connection.send_bytes(_json_bytes(
                    {"protocol": _PROTOCOL, "type": "shutdown", "request_id": request_id},
                    spec["max_response_bytes"], "shutdown response"))
                return
            if request.get("operation") != "invoke" or not isinstance(request.get("payload"), dict):
                raise ValueError("unsupported operation or malformed payload")
            handler = getattr(plugin, "handle", None)
            if not callable(handler):
                raise TypeError("plugin must implement handle(payload)")
            result = handler(request["payload"])
            if not isinstance(result, dict):
                raise TypeError("handle(payload) must return a JSON object")
            connection.send_bytes(_json_bytes(
                {"protocol": _PROTOCOL, "type": "result",
                 "request_id": request_id, "result": result},
                spec["max_response_bytes"], "plugin response"))
    except EOFError:
        return
    except BaseException as exc:
        try:
            connection.send_bytes(_json_bytes(
                {"protocol": _PROTOCOL, "type": "error",
                 "error_type": type(exc).__name__, "message": str(exc)[:2000]},
                spec["max_response_bytes"], "worker error"))
        except BaseException:
            pass
    finally:
        try:
            connection.close()
        except OSError:
            pass


class IsolatedPluginContainer:
    """Own one worker process and serialize bounded request/reply operations.

    POSIX rlimits are best-effort. Network and filesystem access are not
    restricted here; hostile plugins require an external OS/container sandbox.
    """

    def __init__(self, spec: PluginContainerSpec, *, start_method: str = "spawn") -> None:
        if not isinstance(spec, PluginContainerSpec):
            raise TypeError("spec must be PluginContainerSpec")
        if start_method not in multiprocessing.get_all_start_methods():
            raise ValueError(f"unsupported start method: {start_method}")
        self._spec = spec
        self._ctx = multiprocessing.get_context(start_method)
        self._process: multiprocessing.Process | None = None
        self._pipe: Connection | None = None
        self._lock = threading.RLock()
        self._closed = False
        self._last_error: str | None = None

    @property
    def is_alive(self) -> bool:
        return self._process is not None and self._process.is_alive()

    @property
    def last_error(self) -> str | None:
        return self._last_error

    def start(self) -> None:
        with self._lock:
            if self._closed:
                raise PluginContainerError("container is closed")
            if self.is_alive:
                return
            parent, child = self._ctx.Pipe(duplex=True)
            values = {
                "plugin_id": self._spec.plugin_id, "module_name": self._spec.module_name,
                "class_name": self._spec.class_name, "config": dict(self._spec.config or {}),
                "cpu_time_limit_seconds": self._spec.cpu_time_limit_seconds,
                "memory_limit_bytes": self._spec.memory_limit_bytes,
                "max_open_files": self._spec.max_open_files,
                "max_request_bytes": self._spec.max_request_bytes,
                "max_response_bytes": self._spec.max_response_bytes,
            }
            process = self._ctx.Process(target=_worker, args=(child, values),
                                        name=f"GridForgePlugin-{self._spec.plugin_id}", daemon=True)
            process.start()
            child.close()
            self._process, self._pipe = process, parent
            try:
                ready = self._receive(self._spec.startup_timeout_seconds)
                if ready.get("type") == "error":
                    raise PluginContainerError(
                        f"{ready.get('error_type')}: {ready.get('message')}")
                if ready.get("type") != "ready" or ready.get("plugin_id") != self._spec.plugin_id:
                    raise PluginContainerProtocolError("worker startup handshake mismatch")
            except BaseException:
                self._terminate()
                raise

    def invoke(self, payload: Mapping[str, Any], *, timeout_seconds: float | None = None) -> dict[str, Any]:
        if not isinstance(payload, Mapping):
            raise TypeError("payload must be a mapping")
        timeout = self._spec.request_timeout_seconds if timeout_seconds is None else timeout_seconds
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError("timeout_seconds must be positive")
        with self._lock:
            if not self.is_alive:
                self.start()
            request_id = uuid.uuid4().hex
            self._send({"protocol": _PROTOCOL, "request_id": request_id,
                        "operation": "invoke", "payload": dict(payload)})
            response = self._receive(float(timeout))
            if response.get("type") == "error":
                self._last_error = f"{response.get('error_type')}: {response.get('message')}"
                raise PluginContainerError(self._last_error)
            if response.get("type") != "result" or response.get("request_id") != request_id:
                self._terminate()
                raise PluginContainerProtocolError("response does not match active request")
            result = response.get("result")
            if not isinstance(result, dict):
                self._terminate()
                raise PluginContainerProtocolError("plugin result must be a JSON object")
            self._last_error = None
            return result

    def shutdown(self) -> None:
        with self._lock:
            if self._closed:
                return
            if self.is_alive and self._pipe is not None:
                try:
                    request_id = uuid.uuid4().hex
                    self._send({"protocol": _PROTOCOL, "request_id": request_id,
                                "operation": "shutdown"})
                    response = self._receive(min(self._spec.request_timeout_seconds, 2.0))
                    if response.get("type") != "shutdown" or response.get("request_id") != request_id:
                        raise PluginContainerProtocolError("shutdown acknowledgement mismatch")
                except PluginContainerError as exc:
                    self._last_error = str(exc)
            self._terminate()
            self._closed = True

    def _send(self, message: dict[str, Any]) -> None:
        if self._pipe is None or not self.is_alive:
            raise PluginContainerCrashed("plugin worker is not running")
        try:
            self._pipe.send_bytes(_json_bytes(message, self._spec.max_request_bytes, "plugin request"))
        except (OSError, EOFError) as exc:
            raise PluginContainerCrashed("plugin worker IPC send failed") from exc

    def _receive(self, timeout: float) -> dict[str, Any]:
        if self._pipe is None:
            raise PluginContainerCrashed("plugin worker IPC is unavailable")
        if not self._pipe.poll(timeout):
            self._last_error = f"plugin worker exceeded {timeout:.3f}s deadline"
            self._terminate()
            raise PluginContainerTimeout(self._last_error)
        try:
            raw = self._pipe.recv_bytes(self._spec.max_response_bytes)
        except (OSError, EOFError) as exc:
            self._terminate()
            raise PluginContainerCrashed("plugin worker exited without a response") from exc
        try:
            return _decode(raw, self._spec.max_response_bytes)
        except PluginContainerProtocolError:
            self._terminate()
            raise

    def _terminate(self) -> None:
        pipe, self._pipe = self._pipe, None
        process, self._process = self._process, None
        if pipe is not None:
            try:
                pipe.close()
            except OSError:
                pass
        if process is not None:
            if process.is_alive():
                process.terminate()
            process.join(timeout=1.0)
            if process.is_alive():
                process.kill()
                process.join(timeout=1.0)

    def __enter__(self) -> "IsolatedPluginContainer":
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.shutdown()


__all__ = [
    "IsolatedPluginContainer", "PluginContainerCrashed", "PluginContainerError",
    "PluginContainerProtocolError", "PluginContainerSpec", "PluginContainerTimeout",
]
