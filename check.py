#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Checks index.json (README.md, "Format"). Says all that is wrong and exits with 1."""

import json
import re
import sys
from pathlib import Path

FIELDS = {"id", "name", "description", "repository", "platforms", "usb_ids", "categories"}
CATEGORIES = {"audio", "gpu", "headset", "keyboard", "light", "macropad", "mouse", "other"}
PLATFORMS = {f"{system}-{arch}" for system in ("linux", "windows") for arch in ("x86_64", "aarch64")}
RESERVED = {"actions"}
ID = re.compile(r"[a-z0-9_-]{1,64}")
REPOSITORY = re.compile(
    r"https://github\.com/[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/(?!\.{1,2}$)[A-Za-z0-9._-]{1,100}(?<!\.git)"
)
USB_ID = re.compile(r"[0-9a-f]{4}(?::[0-9a-f]{4})?")


def no_repeats(pairs):
    """json keeps the last of two equal keys; that would hide a mistake."""
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError(f"the same key twice in one object: {keys}")
    return dict(pairs)


def check(text):
    """The problems of a list, as texts."""
    try:
        index = json.loads(text, object_pairs_hook=no_repeats)
    except ValueError as e:
        return [f"not JSON: {e}"]
    if not isinstance(index, dict) or set(index) != {"format", "plugins"}:
        return ["the file must have `format` and `plugins` and nothing else"]
    if type(index["format"]) is not int or index["format"] != 1:
        return ["`format` must be 1"]
    if not isinstance(index["plugins"], list):
        return ["`plugins` must be a list"]
    problems = []
    if len(text.encode()) > 1024 * 1024:
        problems.append("the file is larger than 1 MB, which OGM does not read")
    ids, repositories = [], []
    for number, entry in enumerate(index["plugins"], 1):
        if not isinstance(entry, dict):
            problems.append(f"entry {number}: not an object")
            continue
        name = entry.get("id") if isinstance(entry.get("id"), str) else number
        problems += [f"entry {name}: {problem}" for problem in check_entry(entry)]
        ids.append(str(entry.get("id")))
        repositories.append(str(entry.get("repository")).lower())
    for what, values in (("id", ids), ("repository", repositories)):
        for value in sorted({v for v in values if values.count(v) > 1}):
            problems.append(f"{what} {value} is there twice")
    if ids != sorted(ids):
        problems.append(f"the entries must be in the order of their ids: {', '.join(sorted(ids))}")
    return problems


def check_entry(entry):
    if set(entry) != FIELDS:
        missing, unknown = sorted(FIELDS - set(entry)), sorted(set(entry) - FIELDS)
        yield f"missing fields: {missing}, unknown fields: {unknown}"
        return
    if not matches(ID, entry["id"]) or entry["id"] in RESERVED:
        yield "`id` is not possible"
    for field, most in (("name", 80), ("description", 400)):
        text = entry[field]
        if not isinstance(text, str) or not 0 < len(text) <= most:
            yield f"`{field}` must be a text of 1 to {most} characters"
        elif not text.isprintable() or text != " ".join(text.split()):
            yield f"`{field}` has characters or spaces that do not belong there"
    if not matches(REPOSITORY, entry["repository"]):
        yield "`repository` must be https://github.com/<owner>/<repository>"
    yield from check_list(entry, "platforms", lambda v: v in PLATFORMS, 1, 20)
    yield from check_list(entry, "usb_ids", lambda v: USB_ID.fullmatch(v), 0, 1000)
    yield from check_list(entry, "categories", lambda v: v in CATEGORIES, 1, 10)


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def check_list(entry, field, good, least, most):
    values = entry[field]
    if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
        yield f"`{field}` must be a list of texts"
        return
    if not least <= len(values) <= most:
        yield f"`{field}` must have {least} to {most} values"
    if len(set(values)) != len(values):
        yield f"`{field}` has a value twice"
    for value in values:
        if not good(value):
            yield f"`{field}`: {value!r} is not possible"


if __name__ == "__main__":
    found = check(Path(__file__).with_name("index.json").read_text(encoding="utf-8"))
    for problem in found:
        print(problem, file=sys.stderr)
    sys.exit(1 if found else 0)
