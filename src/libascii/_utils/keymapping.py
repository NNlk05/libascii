from __future__ import annotations

MODIFIER_MAP = {
    "ctrl": "Control",
    "shift": "Shift",
    "alt": "Alt",
    "meta": "Meta",
}

MODIFIER_ORDER = tuple(MODIFIER_MAP)

MAX_COMBINATIONS = 64

_KEY_ALIASES = {
    " ": "space",
    "space": "space",
    "spacebar": "space",
    "return": "Return",
    "enter": "Return",
    "escape": "Escape",
    "esc": "Escape",
    "tab": "Tab",
    "backspace": "Backspace",
    "delete": "Delete",
    "del": "Delete",
    "insert": "Insert",
    "home": "Home",
    "end": "End",
    "pageup": "PageUp",
    "pgup": "PageUp",
    "pagedown": "PageDown",
    "pgdn": "PageDown",
    "up": "Up",
    "down": "Down",
    "left": "Left",
    "right": "Right",
    **{f"f{i}": f"F{i}" for i in range(1, 13)},
}


def normalize_key_name(key: str) -> str:
    if not isinstance(key, str) or key == "":
        msg = "key name must be a non-empty string"
        raise ValueError(msg)
    if key == " ":
        return "space"
    lowered = key.lower()
    if lowered in _KEY_ALIASES:
        return _KEY_ALIASES[lowered]
    if len(key) == 1 and key.isalpha():
        return key.lower()
    return key


def _dedupe_combos(
    combos: list[tuple[frozenset[str], str | None]],
) -> list[tuple[frozenset[str], str | None]]:
    seen: set[tuple[frozenset[str], str | None]] = set()
    result: list[tuple[frozenset[str], str | None]] = []
    for combo in combos:
        if combo not in seen:
            seen.add(combo)
            result.append(combo)
    return result


def _check_limit(count: int) -> None:
    if count > MAX_COMBINATIONS:
        msg = (
            f"Keybinding expands to {count} combinations; "
            f"maximum is {MAX_COMBINATIONS}"
        )
        raise ValueError(msg)


def expand_keybinding(keybinding: str) -> list[tuple[frozenset[str], str]]:
    if not isinstance(keybinding, str) or keybinding == "":
        msg = "keybinding must be a non-empty string"
        raise ValueError(msg)
    if keybinding != " " and keybinding.strip() == "":
        msg = "keybinding must not be blank"
        raise ValueError(msg)
    combinations: list[tuple[frozenset[str], str]] = []
    for pattern in keybinding.split(" or "):
        if pattern != " " and pattern.strip() == "":
            msg = "keybinding contains an empty alternative"
            raise ValueError(msg)
        pattern_combos: list[tuple[frozenset[str], str | None]] = [
            (frozenset(), None)
        ]
        raw_tokens = pattern.split("+")
        for raw_token in raw_tokens:
            token = raw_token if raw_token == " " else raw_token.strip()
            if token == "":
                msg = "keybinding contains an empty token"
                raise ValueError(msg)
            if token.startswith("[") and token.endswith("]"):
                modifier = token[1:-1].strip().lower()
                if modifier not in MODIFIER_MAP:
                    msg = f"Unknown modifier: [{modifier}]"
                    raise ValueError(msg)
                growing = sum(
                    1
                    for modifiers, _ in pattern_combos
                    if modifier not in modifiers
                )
                _check_limit(len(pattern_combos) + growing)
                expanded: list[tuple[frozenset[str], str | None]] = []
                for modifiers, key in pattern_combos:
                    expanded.append((modifiers, key))
                    if modifier not in modifiers:
                        expanded.append((modifiers | {modifier}, key))
                pattern_combos = _dedupe_combos(expanded)
            elif token.startswith("{") and token.endswith("}"):
                body = token[1:-1]
                choices = [choice.strip() for choice in body.split(",")]
                if not choices or any(choice == "" for choice in choices):
                    msg = "choice group must contain non-empty choices"
                    raise ValueError(msg)
                if any(key is not None for _, key in pattern_combos):
                    msg = f"Duplicate key in pattern: {token}"
                    raise ValueError(msg)
                _check_limit(len(pattern_combos) * len(choices))
                brace_expanded: list[tuple[frozenset[str], str | None]] = []
                for modifiers, _ in pattern_combos:
                    for choice in choices:
                        brace_expanded.append(
                            (modifiers, normalize_key_name(choice))
                        )
                pattern_combos = _dedupe_combos(brace_expanded)
            elif token.lower() in MODIFIER_MAP:
                modifier = token.lower()
                pattern_combos = _dedupe_combos(
                    [
                        (modifiers | {modifier}, key)
                        for modifiers, key in pattern_combos
                    ]
                )
            else:
                if any(key is not None for _, key in pattern_combos):
                    msg = f"Duplicate key in pattern: {token}"
                    raise ValueError(msg)
                normalized = normalize_key_name(token)
                pattern_combos = [
                    (modifiers, normalized) for modifiers, _ in pattern_combos
                ]
            _check_limit(len(pattern_combos))
        for modifiers, key in pattern_combos:
            if key is None:
                msg = f"keybinding pattern has no key: {pattern!r}"
                raise ValueError(msg)
            combinations.append((modifiers, key))
        combos_deduped = list(dict.fromkeys(combinations))
        combinations = combos_deduped
        _check_limit(len(combinations))
    return combinations


def keybinding_to_events(keybinding: str, event_type: str) -> list[str]:
    events: list[str] = []
    for modifiers, key in expand_keybinding(keybinding):
        ordered = [
            MODIFIER_MAP[modifier]
            for modifier in MODIFIER_ORDER
            if modifier in modifiers
        ]
        parts = [*ordered, event_type, key]
        events.append(f"<{'-'.join(parts)}>")
    return events
