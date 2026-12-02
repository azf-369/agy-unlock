# Modified 2026-12-01: added downloaded-binary discovery paths and the
# antigravity alias (GPL-3.0 section 5a; see NOTICE / CHANGELOG.md).
import os
import glob
import shutil


def clean_path(raw_path):
    """Убирает кавычки/пробелы по краям — как ide/discovery.clean_path."""
    return raw_path.strip().strip('"').strip("'")


def _dedup_newest(paths):
    """Дедуплицирует реальные пути и сортирует по mtime (новейший первым).
    Аналог _dedup_newest из patch.py."""
    seen = set()
    out = []
    existing = {p for p in paths if p and os.path.exists(p)}
    for p in sorted(existing, key=lambda x: os.path.getmtime(x), reverse=True):
        key = os.path.normcase(os.path.realpath(p))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def _win_candidate_dirs():
    """Корни поиска agy.exe на Windows: env-переменные + scoop + Programs."""
    out = []
    for var in ("LOCALAPPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)",
                "ProgramData", "APPDATA"):
        p = os.environ.get(var)
        if not p:
            continue
        out.append(p)
        programs = os.path.join(p, "Programs")
        if os.path.isdir(programs):
            out.append(programs)
    up = os.environ.get("USERPROFILE", "")
    if up:
        out.append(os.path.join(up, "scoop", "apps"))
    scoop = os.environ.get("SCOOP", "")
    if scoop:
        out.append(os.path.join(scoop, "apps"))
    return [p for p in out if p and os.path.isdir(p)]


def _posix_candidate_dirs():
    """Каталоги поиска бинаря agy на POSIX."""
    from patcher.utils.file import get_posix_invoking_user_home
    user_home = get_posix_invoking_user_home()
    out = ["/usr/local/bin", "/usr/bin", "/opt/antigravity/bin", "/opt/antigravity"]
    if user_home:
        out.append(os.path.join(user_home, ".local/bin"))
        out.append(os.path.join(user_home, "bin"))
    else:
        out.append(os.path.expanduser("~/.local/bin"))
        out.append(os.path.expanduser("~/bin"))
    return [p for p in out if p and os.path.isdir(p)]


def _binary_names():
    """Имена бинаря CLI: agy, а также antigravity — именно так его кладёт
    расширение Google Antigravity для VS Code и автообновление CLI."""
    return ("agy.exe", "antigravity.exe") if os.name == "nt" else ("agy", "antigravity")


def _downloaded_dirs():
    """Каталоги, куда CLI и расширение VS Code скачивают бинарь, не добавляя его в PATH
    (~/.gemini/bin, ~/.gemini/antigravity-cli/bin). Без них discovery не видит
    единственную установленную копию CLI и печатает «not found»."""
    home = os.path.expanduser("~")
    return [
        os.path.join(home, ".gemini", "bin"),
        os.path.join(home, ".gemini", "antigravity-cli", "bin"),
    ]


def _win_find():
    cands = []
    w = shutil.which("agy")
    if w:
        # which() возвращает upper-case .EXE из PATHEXT; нормализуем для dedup/вывода
        base, ext = os.path.splitext(w)
        cands.append(base + ext.lower())
    for root in _win_candidate_dirs():
        cands += glob.glob(os.path.join(root, "agy", "bin", "agy.exe"))
        cands += glob.glob(os.path.join(root, "agy", "*", "bin", "agy.exe"))  # scoop version dirs
        cands += glob.glob(os.path.join(root, "agy*", "agy.exe"))
    for d in _downloaded_dirs():
        for name in _binary_names():
            p = os.path.join(d, name)
            if os.path.isfile(p):
                cands.append(p)
    return _dedup_newest(cands)


def _posix_find():
    cands = []
    local_agy = os.path.join(os.getcwd(), "agy")
    if os.path.isfile(local_agy):
        cands.append(local_agy)
    w = shutil.which("agy")
    if w:
        cands.append(w)
    for root in _posix_candidate_dirs():
        cands += glob.glob(os.path.join(root, "agy"))
    for d in _downloaded_dirs():
        for name in _binary_names():
            p = os.path.join(d, name)
            if os.path.isfile(p):
                cands.append(p)
    return _dedup_newest(cands)


def find_agy_binary():
    """Возвращает путь к бинарю agy (agy.exe на Windows, agy на POSIX) или ''.
    Discovery location-agnostic: PATH + стандартные каталоги + scoop."""
    try:
        hits = _win_find() if os.name == "nt" else _posix_find()
    except Exception:
        return ""
    return hits[0] if hits else ""


def resolve_agy_path(raw_path):
    """Разрешает пользовательский путь к бинарию agy.
    Возвращает валидный путь или ''. Файл agy/agy.exe принимается напрямую;
    каталог — ищется внутри через find_agy_binary-подобные globs."""
    if not raw_path:
        return ""
    cleaned = clean_path(raw_path)
    if not cleaned:
        return ""
    resolved = os.path.abspath(os.path.expandvars(os.path.expanduser(cleaned)))

    if os.path.isfile(resolved):
        name = os.path.basename(resolved).lower()
        if name in _binary_names():
            return resolved
        # Произвольный файл — принимаем как есть (пользователь лучше знает)
        return resolved

    if os.path.isdir(resolved):
        # Поиск внутри указанного каталога (включая bin/ и scoop-подобные version/)
        patterns = []
        for name in _binary_names():
            patterns.append(name)
            patterns.append(os.path.join("bin", name))
        hits = []
        for pat in patterns:
            hits += glob.glob(os.path.join(resolved, pat))
            hits += glob.glob(os.path.join(resolved, "*", pat))
        deduped = _dedup_newest(hits)
        if deduped:
            return deduped[0]

    return ""
