#!/usr/bin/env python
# file: chattr.py

import os
import sys


def fail(message):
    sys.stderr.write("chattr: %s\n" % message)
    sys.exit(1)


major = sys.version_info[0]

if major == 2:
    script_name = "chattr.py2"
elif major == 3:
    script_name = "chattr.py3"
else:
    fail("unsupported Python version %s" % sys.version.split()[0])

script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), script_name)

if not os.path.isfile(script_path):
    fail("required script not found: %s" % script_path)

namespace = {
    "__name__": "__main__",
    "__file__": script_path,
}

try:
    if major == 2:
        execfile(script_path, namespace, namespace)
    else:
        with open(script_path, "rb") as script_file:
            source = script_file.read()
        code = compile(source, script_path, "exec")
        exec(code, namespace, namespace)
except IOError as error:
    fail("unable to read %s: %s" % (script_path, error))
