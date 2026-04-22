from __future__ import annotations

import time

from .queueing import QUEUE


def main() -> None:
    # In this sample, the in-memory queue already has a worker thread.
    # This module exists to mirror the Node split-process concept.
    while True:
        time.sleep(1.0)
        _ = QUEUE.snapshot()


if __name__ == "__main__":
    main()

