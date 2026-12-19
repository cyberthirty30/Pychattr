# Pychattr

Pychattr provides separate Python 2 and Python 3 implementations of a subset of the Linux `chattr` command: `chattr.py2` and `chattr.py3`. The `chattr.py` dispatcher automatically selects the matching implementation for the running Python version. All implementations communicate directly with the kernel through `fcntl.ioctl()` and the `FS_IOC_GETFLAGS` / `FS_IOC_SETFLAGS` interfaces, so they do not depend on the `/usr/bin/chattr` binary.

It is designed for controlled environments such as Linux-based CTF and King of the Hill machines where the system `chattr` executable may be unavailable.

> [!WARNING]
> Immutable and append-only attributes can make files difficult or impossible to remove or modify until the attributes are cleared. Use Pychattr only on systems you own or are explicitly authorized to test. Removing an immutable file may require both clearing the flag and elevated privileges.

## Features

- Pure Python implementation with no third-party packages
- Direct use of Linux filesystem inode flags
- Add, remove, and replace attribute operations
- Recursive directory traversal
- Verbose attribute and silent-error modes
- Multiple target paths in one invocation
- Separate entry points for Python 2 and Python 3
- Suitable for restricted CTF hosts where `chattr` has been removed

## Requirements

- Linux
- A filesystem that implements inode flags
- Python 2 or Python 3
- Appropriate privileges, commonly `root`, for protected attributes

Pychattr is intended primarily for ext-family filesystems, but behavior depends on the kernel and target filesystem. The script may run successfully while individual attributes are unsupported or rejected.

## Installation

Clone the repository on a development machine:

```bash
git clone https://github.com/cyberthirty30/Pychattr.git
cd Pychattr
```

The dispatcher automatically checks the running Python major version:

| File | Runtime | Entry point |
| --- | --- | --- |
| `chattr.py` | Python 2 or 3 | `python chattr.py` |
| `chattr.py2` | Python 2 only | `python2 chattr.py2` |
| `chattr.py3` | Python 3 only | `python3 chattr.py3` |

Make the scripts executable:

```bash
chmod +x chattr.py chattr.py2 chattr.py3
```

Run the automatic dispatcher:

```bash
./chattr.py
```

Run the Python 3 version directly:

```bash
./chattr.py3
```

Run the Python 2 version explicitly:

```bash
python2 chattr.py2
```

To copy Pychattr to another authorized host, first serve or transfer the appropriate file, for example:

```bash
# Run from the Pychattr directory
python3 -m http.server 8000

# On the target host
curl http://<HOST_IP>:8000/chattr.py -o /tmp/chattr
chmod +x /tmp/chattr
```

No build step or package installation is required.

## Usage

```text
chattr [-RVf] [-+=flags] files...
```

Options and attributes may appear before the target paths:

```bash
./chattr.py [operator][flags] [operator][flags] <path> [path...]
./chattr.py2 [operator][flags] [operator][flags] <path> [path...]
./chattr.py3 [operator][flags] [operator][flags] <path> [path...]
```

| Form | Action |
| --- | --- |
| `+flags` | Add flags to the file's current attributes |
| `-flags` | Remove flags from the file's current attributes |
| `=flags` | Replace the file's attributes with exactly these flags |
| `-R` | Apply the operation recursively to directory contents |
| `-V` | Print the old and new attribute values |
| `-f` | Suppress per-path errors |

The `=` operation cannot be combined with `+` or `-` attribute operations in the same invocation.

## Supported Attributes

The implementation maps the following short names to Linux inode flag values:

| Flag | Linux attribute | Description |
| --- | --- | --- |
| `i` | Immutable | Prevents modification, deletion, renaming, and link creation |
| `a` | Append-only | Allows appending but prevents normal truncation or rewriting |
| `A` | No atime update | Does not update the access time when the file is read |
| `c` | Compressed | Requests filesystem compression when supported |
| `C` | No copy-on-write | Disables copy-on-write for supported CoW filesystems |
| `d` | No dump | Excludes the file from some dump/backup operations |
| `D` | Append-only alias | Uses the same numeric value as `a` in this implementation |
| `e` | Extents | Indicates that extents are used; this is commonly filesystem-managed |
| `j` | Compressed alias | Uses the same numeric value as `c` in this implementation |
| `s` | Secure deletion | Requests secure deletion where supported |
| `S` | Synchronous updates | Requests synchronous updates when supported |
| `t` | No atime alias | Uses the same numeric value as `A` in this implementation |
| `T` | Top of directory hierarchy | Marks a directory as a hierarchy root for some allocators |
| `u` | Undeletable | Retains deleted inode data for potential recovery on supported filesystems |
| `x` | DAX | Requests direct-access mode where supported |
| `F` | Project hierarchy | Requests project/inheritance behavior where supported |

> [!NOTE]
> The Linux kernel and filesystem determine whether a flag is supported. `chattr` may expose a different set of attributes and may reject combinations that Pychattr attempts to set.

### Attribute aliases and mappings

The script intentionally uses the same numeric constants for a few aliases:

| Names | Numeric value |
| --- | --- |
| `A` and `t` | `0x00000080` |
| `D` and `a` | `0x00000020` |
| `c` and `j` | `0x00000004` |

Note that Pychattr's mappings differ from a full native `chattr` parser in details or filesystem support. Use the native utility as the reference when one is available.

## Examples

### Make a file immutable

```bash
sudo ./chattr.py +i /root/king.txt
```

The file cannot normally be modified, renamed, deleted, or linked until its immutable attribute is removed.

### Remove the immutable attribute

```bash
sudo ./chattr.py -i /root/king.txt
```

### Make a file append-only

```bash
sudo ./chattr.py +a /var/log/critical.log
```

Append-only files cannot be overwritten or truncated by normal file operations.

### Apply attributes recursively

The `-R` switch traverses directories and applies the operation to regular files and directories:

```bash
sudo ./chattr.py -R +i /srv/app
```

Remove the attribute recursively:

```bash
sudo ./chattr.py -R -i /srv/app
```

Symlinks are not opened or modified.

### Set an exact attribute value

```bash
sudo ./chattr.py =d /srv/app/data.txt
```

This replaces the current attribute set with the requested flags:

```bash
sudo ./chattr.py =id /srv/app/data.txt
```

### Print attribute changes

```bash
sudo ./chattr.py -V +i /root/king.txt
```

Output has the form:

```text
/root/king.txt: 0x0 -> 0x10
```

The values are hexadecimal inode-attribute masks.

### Suppress error messages

```bash
sudo ./chattr.py -f -R +i /srv/app
```

### Change several paths

```bash
sudo ./chattr.py +i /root/king.txt /srv/app/backup.txt
```

## How It Works

When `chattr.py` starts, it checks `sys.version_info[0]`:

- Python 2 loads `chattr.py2` with `execfile()`.
- Python 3 loads `chattr.py3` with `compile()` and `exec()`.
- The loaded script receives `__name__ == "__main__"` and `__file__` set to the selected implementation path.

If the selected file is missing, the dispatcher prints `required script not found` and exits with status `1`. Other Python major versions print `unsupported Python version` and also exit with status `1`.

For each path, Pychattr:

1. Uses `lstat()` to avoid following symlinks.
2. Opens the target read-only and non-blocking.
3. Reads the current flags with `FS_IOC_GETFLAGS`.
4. Applies the `+`, `-`, or `=` operation.
5. Writes the new flags with `FS_IOC_SETFLAGS` if the value changed.
6. Recursively visits directory entries when `-R` is enabled.

The implementation uses the following ioctl constants:

```text
FS_IOC_GETFLAGS = 0x80086601
FS_IOC_SETFLAGS = 0x40086602
```

## Error Behavior

Without `-f`, Pychattr reports a formatted error for each path it cannot inspect or modify:

```text
chattr: /path/to/file: Operation not permitted
```

Paths are still processed independently. One failing path does not stop processing of later paths.

Invalid flag names and missing paths cause Pychattr to print its usage text and exit with status `1`.

Combining `=` with `+` or `-` also exits with status `1`:

```text
= is incompatible with + or -
```

## Limitations

- Pychattr does not implement every option provided by the native `chattr`.
- Attribute support varies by kernel, mount options, and filesystem.
- Recursive mode does not follow symlinks.
- The script does not provide a dedicated list/show operation such as `lsattr`.
- It does not display a capability matrix or validate filesystem support before issuing an ioctl.
- Opening a directory with `O_RDONLY | O_NONBLOCK` may fail on some systems or when permissions are insufficient.
- `-` is parsed as a combined option string, so known control switches are `R`, `V`, and `f`.
- Numeric or detailed ioctl support should be verified against the target system.

## Verification

Before applying an attribute to important data, test it on a disposable file on the same filesystem:

```bash
touch /tmp/pychattr-test
sudo ./chattr.py +i /tmp/pychattr-test
sudo ./chattr.py -V /tmp/pychattr-test
sudo ./chattr.py -i /tmp/pychattr-test
rm -f /tmp/pychattr-test
```

If setting or clearing a flag is denied, check for:

- Non-root privileges
- Unsupported filesystem or mount options
- Read-only or protected mounts
- Kernel or security-module restrictions
- Existing attributes that prevent the requested operation

## Troubleshooting

### `Operation not permitted`

Try running with `sudo`, confirm that the mount supports inode flags, and verify that the kernel permits the attribute.

### `Bad address` or `Invalid argument`

The selected flag is likely unsupported by the target filesystem or is invalid in combination with existing flags.

### The script exits after showing usage

Supply at least one path, use a supported flag, and do not combine `=` with `+` or `-`.

### Python reports a syntax or encoding error

Run with Python 2 or Python 3 explicitly:

```bash
python2 chattr.py2 +i file
python3 chattr.py3 +i file
```

## Project Structure

```text
.
├── chattr.py   # Automatic Python 2/3 dispatcher
├── chattr.py2 # Python 2 implementation
├── chattr.py3 # Python 3 implementation
├── .gitignore # Ignores 
├── LICENSE    # MIT license
└── README.md  # Project documentation
```

The repository ignores `.chattr.bak`, a local backup file, so it will not be added as an untracked file by default.

## Contributing

Issues and pull requests are welcome. Keep the Python 2 and Python 3 implementations aligned so they expose the same flags and command-line behavior.

Useful contributions include:

- Additional tests for flag parsing and recursive traversal
- Better filesystem compatibility checks
- Python 2 and Python 3 compatibility fixes
- Documentation improvements
- Support for common `lsattr`-style read-only operations

## License

Pychattr is available under the [MIT License](LICENSE).
