"""
Pre-flight verification and deployment guidance for PolicyConflictRegistry.
Validates the local contract file, runner header, dependencies, and outputs exact CLI commands.
"""

import sys
import os
import subprocess
from pathlib import Path


def check_linter(contract_path: Path) -> bool:
    print(f"[*] Checking GenVM linter for {contract_path}...")
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    res = subprocess.run(["genvm-lint", "check", str(contract_path)], capture_output=True, text=True, env=env)
    print(res.stdout)
    if res.returncode != 0:
        print("[!] Lint failed!")
        return False
    print("[+] Linter check PASSED!")
    return True


def check_tests(root_dir: Path) -> bool:
    print("[*] Running local Direct Mode test suite...")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(root_dir)
    env["PYTHONUTF8"] = "1"
    res = subprocess.run([sys.executable, "-m", "pytest", "tests", "-v"], capture_output=True, text=True, env=env, cwd=str(root_dir))
    print(res.stdout)
    if res.returncode != 0:
        print(res.stderr)
        print("[!] Tests failed!")
        return False
    print("[+] All tests PASSED!")
    return True


def main():
    root = Path(__file__).resolve().parent.parent
    contract_file = root / "contracts" / "PolicyConflictRegistry.py"

    print("=" * 70)
    print(" PolicyConflictRegistry — Pre-Deployment Verification Guide")
    print("=" * 70)

    if not contract_file.exists():
        print(f"[!] Contract file not found: {contract_file}")
        sys.exit(1)

    lint_ok = check_linter(contract_file)
    test_ok = check_tests(root)

    if not (lint_ok and test_ok):
        print("[!] Pre-flight checks FAILED. Do not deploy until errors are resolved.")
        sys.exit(1)

    print("=" * 70)
    print(" ALL PRE-FLIGHT CHECKS PASSED. READY FOR DEPLOYMENT.")
    print("=" * 70)
    print("\n[Target Network]: StudioNet / GenLayer Testnet")
    print("[Constructor Arguments]: None (0 arguments required)")
    print("\n[Option A: Deploy via GenLayer CLI]")
    print(f"  genlayer deploy --contract \"{contract_file}\"")
    print("\n[Option B: Deploy via GenLayer Studio UI]")
    print("  1. Open https://studio.genlayer.com")
    print("  2. Connect your Web3 wallet")
    print(f"  3. Create a new contract file and paste the full contents of:")
    print(f"     {contract_file}")
    print("  4. Click 'Deploy' (constructor requires no arguments)")
    print("  5. Confirm the transaction in your wallet and record the Deployed Contract Address.")
    print("=" * 70)


if __name__ == "__main__":
    main()
