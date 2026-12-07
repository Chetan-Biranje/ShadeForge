import difflib
import os
import re
import tempfile
from pathlib import Path

import typer


class WriteError(Exception):
    pass


def apply_after_confirmation(
    path: Path, previous: str | None, replacement: str, *, create_parent: bool = False
) -> bool:
    if previous == replacement:
        typer.echo("No changes proposed.")
        return False
    diff = difflib.unified_diff(
        (previous or "").splitlines(keepends=True), replacement.splitlines(keepends=True),
        fromfile=str(path) if previous is not None else "/dev/null", tofile=str(path),
    )
    for line in diff:
        visible = re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", lambda m: ascii(m[0])[1:-1], line)
        typer.echo(visible, nl=not visible.endswith("\n"))
        if line[:1] in {"-", "+", " "} and not line.endswith("\n"):
            typer.echo(r"\ No newline at end of file")
    try:
        answer = input("Apply this change? Type y to confirm: ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
    if answer != "y":
        typer.echo("Change declined.")
        return False

    if any(part.is_symlink() for part in (path, *path.parents)):
        raise WriteError("Symlink paths cannot be written.")
    if ((previous is None and path.exists()) or
            (previous is not None and (not path.is_file() or path.read_bytes() != previous.encode()))):
        raise WriteError("Target changed before confirmation. Review the change again.")

    if create_parent:
        path.parent.mkdir(mode=0o700, exist_ok=True)
    descriptor, name = tempfile.mkstemp(dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(replacement.encode())
        if previous is None:
            os.link(temporary, path)
        else:
            os.chmod(temporary, path.stat().st_mode & 0o777)
            os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    typer.echo("Change applied.")
    return True
