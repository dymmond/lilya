from typing import Any
from warnings import warn

from .directives import directives as _directives


def __getattr__(key: str) -> Any:
    warn("`list` is deprecated. Use `directives` instead.", DeprecationWarning, stacklevel=2)
    assert key == "directives"
    return _directives
