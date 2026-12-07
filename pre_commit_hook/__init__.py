"""pre-commit hook for Xbomly: scans the repository and fails when an issue is at or above --fail-on (default high).

Results go to a temporary folder, so nothing is written into your repository. Extra arguments are passed to
`xbomly scan`, for example `args: [--fail-on, critical, -r, pci-dss]`.
"""
import subprocess
import sys
import tempfile


def main() -> int:
    args = [a for a in sys.argv[1:]]
    if "--fail-on" not in args:
        args += ["--fail-on", "high"]
    with tempfile.TemporaryDirectory() as out:
        code = subprocess.call(["xbomly", "scan", ".", "--no-sbom", "-q", "-o", out, *args])
        if code == 1:
            print("Xbomly found cryptography issues at or above the --fail-on severity. "
                  "Run `xbomly scan .` to see them.", file=sys.stderr)
        return code


if __name__ == "__main__":
    sys.exit(main())
