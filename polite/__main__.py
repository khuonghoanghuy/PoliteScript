"""Run PoliteScript source with the AST interpreter: python -m polite file.polite."""
import argparse
from pathlib import Path
import sys

from .addons import AddonLoader
from .interpreter import Permissions, RuntimeContext, run_ast


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run a PoliteScript program with the AST interpreter.")
    parser.add_argument("file", nargs="?", help="Path to a .polite script")
    parser.add_argument("--allow-fs", action="store_true", help="Allow sandboxed file I/O")
    parser.add_argument("--quiet", action="store_true", help="Suppress informational output")
    parser.add_argument(
        "--addon",
        action="append",
        default=[],
        metavar="PATH",
        help="Load a .polite or trusted Python .py addon before running the script (repeatable)",
    )
    args = parser.parse_args(argv)

    if args.file:
        target = Path(args.file).resolve()
        if not target.is_file():
            parser.error("script file does not exist: " + args.file)
        source = target.read_text(encoding="utf-8")
        root = target.parent
    else:
        source = 'PleasePrint "PoliteScript AST interpreter ready!"'
        root = Path.cwd()

    context = RuntimeContext(
        quiet=args.quiet,
        permissions=Permissions(allow_fs=args.allow_fs, sandbox_root=root),
    )
    try:
        addon_loader = AddonLoader(context)
        for addon_path in args.addon:
            loaded = addon_loader.load(addon_path)
            if not args.quiet:
                print(f"[ADDON] Loaded {loaded.name} v{loaded.version}", file=sys.stderr)
        output = run_ast(source, context, filename=str(target) if args.file else None)
    except Exception as exc:
        print(f"PoliteScript error: {exc}", file=sys.stderr)
        return 1
    if output:
        print("\n".join(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
