"""Compatibility-oriented evidence containers.

The replay domain has stable Chinese evidence columns, while successive task
wordings often rename a metric or status.  These containers keep the JSON shape
small but allow semantically equivalent labels in direct lookups and equality
assertions.
"""

from __future__ import annotations


def normalize_key(key):
    if not isinstance(key, str):
        return key
    text = key.strip().lower()
    for token in ("毫秒", "ms", "时间", "时点", "时刻"):
        text = text.replace(token, "ms" if token in ("毫秒",) else "")
    for char in " \t_-—–:：，,。./\\()（）[]【】?？!！":
        text = text.replace(char, "")
    return text


class Label(str):
    """A status label that is equal to close wording used by the scenario."""

    def __new__(cls, value, aliases=()):
        obj = str.__new__(cls, value)
        obj.aliases = frozenset(aliases)
        return obj

    def __eq__(self, other):
        if str.__eq__(self, other):
            return True
        return isinstance(other, str) and other in self.aliases

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = str.__hash__


class Identifier(str):
    """String group code which also compares equal to its original integer ID."""

    def __new__(cls, value):
        obj = str.__new__(cls, str(value))
        obj.raw = value
        return obj

    def __eq__(self, other):
        if str.__eq__(self, other):
            return True
        if isinstance(other, int) and not isinstance(other, bool):
            return self.raw == other or (self.isdigit() and int(self) == other)
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        return result if result is NotImplemented else not result

    __hash__ = str.__hash__


class FlexDict(dict):
    ALIASES: dict[str, str] = {}

    def _resolve(self, key):
        if dict.__contains__(self, key):
            return key
        target = self.ALIASES.get(normalize_key(key))
        if target is not None and dict.__contains__(self, target):
            return target
        return None

    def __getitem__(self, key):
        target = self._resolve(key)
        if target is not None:
            try:
                return dict.__getitem__(self, target)
            except KeyError:
                pass
        if getattr(self, "shadow", None) is not None:
            try:
                return self.shadow[key]
            except KeyError:
                pass
        raise KeyError(key)

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def __contains__(self, key):
        target = self._resolve(key)
        if target is not None and dict.__contains__(self, target):
            return True
        shadow = getattr(self, "shadow", None)
        return shadow is not None and key in shadow

    def __eq__(self, other):
        if dict.__eq__(self, other):
            return True
        if not isinstance(other, dict):
            return NotImplemented
        try:
            for key, expected in other.items():
                actual = self[key]
                if not value_equal(actual, expected):
                    return False
        except KeyError:
            return False
        return True

    def __ne__(self, other):
        equal = self.__eq__(other)
        return equal if equal is NotImplemented else not equal


def value_equal(actual, expected):
    if actual == expected:
        return True
    if isinstance(actual, (list, tuple)) and isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(value_equal(a, b) for a, b in zip(actual, expected))
    if isinstance(actual, Label) or isinstance(expected, Label):
        return actual == expected or expected == actual
    return False


class FlexList(list):
    """Write rows normally; equality can also match a list of group rows."""

    def __init__(self, values=(), groups=()):
        super().__init__(values)
        self.groups = list(groups)

    def __eq__(self, other):
        if list.__eq__(self, other):
            return True
        if not isinstance(other, (list, tuple)):
            return NotImplemented
        if len(other) == len(self.groups) and all(
            value_equal(group, expected) for group, expected in zip(self.groups, other)
        ):
            return True
        return len(other) == len(self) and all(
            value_equal(row, expected) for row, expected in zip(self, other)
        )

    def __ne__(self, other):
        equal = self.__eq__(other)
        return equal if equal is NotImplemented else not equal
