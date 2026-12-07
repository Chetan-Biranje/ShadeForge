import os
import re
import stat
from pathlib import Path

from pathspec import GitIgnoreSpec

MAX_FILE_BYTES = 32_768
MAX_REVIEW_BYTES = 131_072
SOURCE_SUFFIXES = frozenset("""
    .py .pyi .js .jsx .ts .tsx .go .rs .java .kt .kts .cs .c .cpp .h .hpp
    .rb .php .swift .scala .lua .dart .vue .svelte .html .css .scss .sql
    .md .rst .sh .ps1
""".split())
SENSITIVE_NAME = re.compile(
    r"credential|secret|token|password|passwd|private.?key|api.?key|service.?account"
    r"|^\.?env(?:[._-]|$)|^id_(?:rsa|dsa|ecdsa|ed25519)|^\.git|^\.ssh|^\.aws"
    r"|^\.config$|^\.netrc$|^\.npmrc$|^\.pypirc$|^\.docker$",
    re.IGNORECASE,
)
SENSITIVE_CONTENT = re.compile(
    r"-----BEGIN [^\r\n-]*PRIVATE KEY-----|PuTTY-User-Key-File:"
    r"|\b(?:gh[pousr]_[A-Za-z0-9_]{16,}|github_pat_[A-Za-z0-9_]{16,}"
    r"|sk-[A-Za-z0-9_-]{16,}|(?:AKIA|ASIA)[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]+)\b"
    r"|\b(?:api[_-]?key|client[_-]?secret|access[_-]?(?:key|token)|private[_-]?key"
    r"|credentials?|password|passwd|token|secret)\b[\x22\x27]?\s*[:=]\s*"
    r"[\x22\x27]?[^\s\x22\x27]+"
    r"|\bBearer\s+[A-Za-z0-9._~+/-]{8,}|://[^/\s:@]+:[^/\s@]+@",
    re.IGNORECASE,
)


class ReviewError(Exception):
    pass


def safe_text(path: Path) -> str | None:
    if path.is_symlink() or not path.is_file():
        return None
    with path.open("rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            return None
        data = handle.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        return None
    try:
        content = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return None if "\x00" in content else content


def repository_root(path: Path) -> Path:
    directory = path if path.is_dir() else path.parent
    for ancestor in (directory, *directory.parents):
        if (ancestor / ".git").exists():
            return ancestor
    cwd = Path.cwd().resolve()
    return cwd if directory.is_relative_to(cwd) else directory


def excluded(path: Path, root: Path, directory: bool) -> bool:
    if path.is_symlink() or SENSITIVE_NAME.search(path.name):
        return True
    ignored = False
    for base in reversed(path.parents):
        if not base.is_relative_to(root):
            continue
        rules = base / ".gitignore"
        if rules.is_symlink() or not rules.exists():
            continue
        contents = safe_text(rules)
        if contents is None:
            raise ReviewError("Ignore rules could not be read safely.")
        relative = path.relative_to(base).as_posix() + ("/" if directory else "")
        decision = GitIgnoreSpec.from_lines(contents.splitlines()).check_file(relative).include
        if decision is not None:
            ignored = decision
    return ignored


def review_files(target: Path, key: str | None = None) -> dict[str, str]:
    target = Path(os.path.abspath(target))
    if any(path.is_symlink() for path in (target, *target.parents)):
        raise ReviewError("Review does not accept symlink paths.")
    if not target.exists():
        raise ReviewError("Review path does not exist.")
    if any(SENSITIVE_NAME.search(part.name) for part in (target, *target.parents)):
        raise ReviewError("Review path is sensitive.")
    root = repository_root(target)
    if any(excluded(part, root, part.is_dir()) for part in (target, *target.parents)
           if part.is_relative_to(root) and part != root):
        raise ReviewError("Review path is ignored or sensitive.")
    files: dict[str, str] = {}
    total = 0

    def add(path: Path) -> None:
        nonlocal total
        if path.suffix.lower() not in SOURCE_SUFFIXES:
            return
        content = safe_text(path)
        name = path.relative_to(root).as_posix()
        if (content is None or not content.strip() or SENSITIVE_CONTENT.search(content)
                or SENSITIVE_CONTENT.search(name) or (key and (key in content or key in name))):
            return
        total += len(content.encode()) + len(name.encode())
        if total > MAX_REVIEW_BYTES:
            raise ReviewError("Review exceeds the size limit. Choose a narrower path.")
        files[name] = content

    if target.is_dir():
        for directory, folders, names in os.walk(target):
            base = Path(directory)
            folders[:] = sorted(name for name in folders if not excluded(base / name, root, True))
            for name in sorted(names):
                path = base / name
                if not excluded(path, root, False):
                    add(path)
    else:
        add(target)
    if not files:
        raise ReviewError("No eligible text files for review.")
    return files
