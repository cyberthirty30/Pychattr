#!/usr/bin/env python2
# file: chattr.py

import os
import sys
import stat
import fcntl
import struct
import errno

FS_IOC_GETFLAGS = 0x80086601
FS_IOC_SETFLAGS = 0x40086602

FLAGS = {
    'A': 0x00000080,
    'S': 0x00000008,
    'D': 0x00000020,
    'a': 0x00000020,
    'c': 0x00000004,
    'd': 0x00000040,
    'e': 0x00080000,
    'i': 0x00000010,
    'j': 0x00000004,
    's': 0x00000001,
    'u': 0x00000002,
    't': 0x00000080,
    'T': 0x00001000,
    'C': 0x00800000,
    'x': 0x20000000,
    'F': 0x10000000,
}

PROGRAM = "chattr"


def usage():
    sys.stderr.write("Usage: %s [-RVf] [-+=flags] files...\n" % PROGRAM)
    sys.exit(1)


def get_flags(fd):
    buf = struct.pack("I", 0)
    ret = fcntl.ioctl(fd, FS_IOC_GETFLAGS, buf)
    return struct.unpack("I", ret)[0]


def set_flags(fd, flags):
    buf = struct.pack("I", flags)
    fcntl.ioctl(fd, FS_IOC_SETFLAGS, buf)


def parse_flag_string(s):
    value = 0
    for c in s:
        if c not in FLAGS:
            usage()
        value |= FLAGS[c]
    return value


def change_path(path, add, rem, setv, recursive, verbose, silent):
    try:
        st = os.lstat(path)
        if stat.S_ISLNK(st.st_mode):
            return

        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        try:
            current = get_flags(fd)

            if setv is not None:
                new = setv
            else:
                new = current
                if rem:
                    new &= ~rem
                if add:
                    new |= add

            if verbose:
                sys.stdout.write("%s: 0x%x -> 0x%x\n" % (path, current, new))

            if new != current:
                set_flags(fd, new)

        finally:
            os.close(fd)

        if recursive and stat.S_ISDIR(st.st_mode):
            for entry in os.listdir(path):
                if entry not in (".", ".."):
                    change_path(
                        os.path.join(path, entry),
                        add, rem, setv,
                        recursive, verbose, silent
                    )

    except OSError as e:
        if not silent:
            sys.stderr.write("%s: %s: %s\n" %
                             (PROGRAM, path, e.strerror))


def main():
    add = 0
    rem = 0
    setv = None
    recursive = False
    verbose = False
    silent = False

    args = sys.argv[1:]
    if not args:
        usage()

    i = 0
    while i < len(args):
        a = args[i]

        if a == "--":
            i += 1
            break

        if a.startswith("+"):
            add |= parse_flag_string(a[1:])

        elif a.startswith("-") and len(a) > 1:
            for c in a[1:]:
                if c == "R":
                    recursive = True
                elif c == "V":
                    verbose = True
                elif c == "f":
                    silent = True
                else:
                    rem |= parse_flag_string(c)

        elif a.startswith("="):
            setv = parse_flag_string(a[1:])

        else:
            break

        i += 1

    paths = args[i:]
    if not paths:
        usage()

    if setv is not None and (add or rem):
        sys.stderr.write("= is incompatible with + or -\n")
        sys.exit(1)

    for p in paths:
        change_path(p, add, rem, setv, recursive, verbose, silent)


if __name__ == "__main__":
    main()
