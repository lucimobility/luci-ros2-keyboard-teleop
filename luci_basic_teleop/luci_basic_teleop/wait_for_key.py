# Copyright 2026 LUCI Mobility, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


"""Read one keypress from a terminal without waiting for Enter."""

import os
import select
import sys
import termios
import tty


def read_single_keypress():
    """Wait for one keypress on stdin and return its characters.

    Puts the terminal in raw mode, blocks until a key arrives, then also reads
    any bytes already waiting so that a key that sends a sequence (an arrow
    key sends ESC [ A, for example) comes back whole. The terminal settings
    are always restored, including when a signal handler raises while this
    waits.

    Returns a tuple of single-character strings. Ctrl+C arrives as ('\x03',)
    because raw mode turns off signal generation.
    """
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    keys = []
    try:
        tty.setraw(fd)
        keys.append(os.read(fd, 1).decode(errors='replace'))
        while select.select([fd], [], [], 0)[0]:
            keys.append(os.read(fd, 1).decode(errors='replace'))
    except KeyboardInterrupt:
        keys.append('\x03')
    finally:
        termios.tcsetattr(fd, termios.TCSAFLUSH, saved)
    return tuple(keys)
