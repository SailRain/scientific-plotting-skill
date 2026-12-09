"""Optional preflight for a quantitative task. Never runs the plotting script."""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def matlab_executable():
    command = shutil.which("matlab")
    if command:
        return command
    if sys.platform == "darwin":
        patterns = [("/Applications", "MATLAB_R*.app/bin/matlab"),
                    (Path.home() / "Applications", "MATLAB_R*.app/bin/matlab")]
    elif os.name == "nt":
        patterns = [(Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "MATLAB",
                     "R*/bin/matlab.exe")]
    else:
        patterns = [("/usr/local/MATLAB", "R*/bin/matlab"), ("/opt/MATLAB", "R*/bin/matlab")]
    for directory, pattern in patterns:
        for candidate in sorted(Path(directory).glob(pattern), reverse=True):
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
    return None


def _python(reason):
    try:
        import numpy
        from matplotlib.backends import backend_agg
    except (ImportError, OSError) as exc:
        raise RuntimeError(f"{reason}. Python plotting is unavailable in {sys.executable}: {exc}") from exc
    return "python", sys.executable, reason


def select_backend(requested="auto", matlab=None):
    """Return the selected backend, its executable, and the reason for selection."""
    if requested == "python":
        return _python("Python requested")
    if requested not in ("matlab", "auto"):
        raise ValueError("Choose auto, matlab, or python.")
    executable = matlab if matlab is not None else matlab_executable()
    reason = "MATLAB executable not found"
    if executable:
        try:
            result = subprocess.run([executable, "-batch", "disp('SCIENTIFIC_PLOTTING_READY')"],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, errors="replace", check=False)
        except FileNotFoundError:
            pass
        else:
            if result.returncode == 0 and "SCIENTIFIC_PLOTTING_READY" in result.stdout.split():
                return "matlab", str(executable), "MATLAB started successfully"
            if not re.search(r"(?i)(license (manager|checkout|check out) (error|failed)|"
                             r"licensing error|unable to (check out|checkout).*license|"
                             r"no (valid |available )?licenses? (found|available))", result.stdout):
                raise RuntimeError(f"MATLAB startup failed. Inspect the startup error:\n{result.stdout.strip()}")
            reason = "MATLAB license unavailable"
    if requested == "matlab":
        raise RuntimeError(f"{reason}. The task explicitly requests MATLAB.")
    return _python(reason)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", nargs="?", choices=("auto", "matlab", "python"), default="auto")
    parser.add_argument("--matlab", help="Path to a specific MATLAB executable")
    args = parser.parse_args()
    try:
        backend, executable, reason = select_backend(args.backend, args.matlab)
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    print(backend)
    print(f"{reason}: {executable}", file=sys.stderr)
