"""Find the peers that a Telegram request names."""

from __future__ import annotations

import inspect
import re
from functools import lru_cache
from typing import Any

from telethon.tl.tlobject import TLObject

from clitg.catalog import request_registry
from clitg.raw import _type_registry

# Telethon resolves any plain reference given in a parameter of these types.
_PEER_TYPE = re.compile(r"TypeInput(?:Peer|User|Channel|DialogPeer|NotifyPeer)\b")
_PEER_TAGS = ("$peer", "$channel", "$user")
_PEER_ID_FIELDS = {"user_id", "chat_id", "channel_id"}
_SELF_CONSTRUCTORS = {"InputPeerSelf", "InputUserSelf"}


@lru_cache(maxsize=1)
def _constructors() -> dict[str, type[TLObject]]:
    return _type_registry()


def peer_references(method: str, params: dict[str, Any]) -> list[str]:
    """Return every peer that a request names, whatever JSON form or parameter holds it."""

    found: list[str] = []
    _collect_peers(params, request_registry().get(method), found)
    return list(dict.fromkeys(found))


def _collect_peers(fields: dict[str, Any], owner: type[TLObject] | None, found: list[str]) -> None:
    signature = inspect.signature(owner).parameters if owner else {}
    for name, value in fields.items():
        annotation = str(signature[name].annotation) if name in signature else ""
        named = name in _PEER_ID_FIELDS or bool(_PEER_TYPE.search(annotation))
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, dict):
                tag = next((key for key in _PEER_TAGS if key in item), None)
                if tag:
                    found.append(str(item[tag]))
                elif item.get("_") in _SELF_CONSTRUCTORS:
                    found.append("me")
                else:
                    _collect_peers(item, _constructors().get(str(item.get("_"))), found)
            elif named and isinstance(item, str | int):
                found.append(str(item))
