"""Extract action items from a meeting transcript."""

import sys

from client import extract_raw
from parser import parse_items


def main(path: str) -> None:
    with open(path) as fh:
        raw = extract_raw(fh.read())
    for item in parse_items(raw):
        print(f"{item['owner']}: {item['task']} (due {item['due']})")


if __name__ == "__main__":
    main(sys.argv[1])
