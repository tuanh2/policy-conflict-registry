"""
Interactive CLI utility for interacting with PolicyConflictRegistry on GenLayer.
Uses `genlayer call` for view methods and `genlayer write` for state-changing transactions.
"""

import sys
import json
import argparse
import subprocess
from typing import List, Optional


def run_cli_command(cmd: List[str]) -> str:
    """Executes a command and returns the output."""
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"[Error] Command failed with code {e.returncode}:")
        print(e.stderr or e.stdout)
        sys.exit(1)


def cmd_get_rule(contract: str, rule_id: int):
    print(f"[*] Querying rule #{rule_id} from contract {contract}...")
    output = run_cli_command(["genlayer", "call", contract, "get_rule", "--args", str(rule_id)])
    print("[+] Result:")
    print(output)


def cmd_is_clean(contract: str, rule_id: int):
    print(f"[*] Checking if rule #{rule_id} is clean (ACTIVE and 0 conflicts)...")
    output = run_cli_command(["genlayer", "call", contract, "is_rule_clean", "--args", str(rule_id)])
    print(f"[+] Clean status: {output}")


def cmd_get_relationship(contract: str, rule_a: int, rule_b: int):
    print(f"[*] Querying relationship between rule #{rule_a} and #{rule_b}...")
    output = run_cli_command(["genlayer", "call", contract, "get_relationship", "--args", str(rule_a), str(rule_b)])
    print("[+] Result:")
    print(output)


def cmd_get_overview(contract: str):
    print(f"[*] Querying overview for contract {contract}...")
    owner = run_cli_command(["genlayer", "call", contract, "get_owner"])
    total_rules = run_cli_command(["genlayer", "call", contract, "get_total_rules"])
    total_edges = run_cli_command(["genlayer", "call", contract, "get_total_edges"])
    print(f"  Owner:       {owner}")
    print(f"  Total Rules: {total_rules}")
    print(f"  Total Edges: {total_edges}")


def cmd_register_rule(contract: str, title: str, content: str):
    print(f"[*] Registering new rule '{title}' on contract {contract}...")
    output = run_cli_command([
        "genlayer", "write", contract, "register_rule",
        "--args", title, content
    ])
    print("[+] Transaction submitted:")
    print(output)


def cmd_assess_relationship(contract: str, rule_a: int, rule_b: int, proposed: str):
    print(f"[*] Submitting relationship assessment for rules #{rule_a} and #{rule_b} (Proposed: {proposed})...")
    output = run_cli_command([
        "genlayer", "write", contract, "assess_relationship",
        "--args", str(rule_a), str(rule_b), proposed
    ])
    print("[+] Transaction submitted:")
    print(output)


def cmd_deprecate_rule(contract: str, rule_id: int):
    print(f"[*] Deprecating rule #{rule_id} on contract {contract}...")
    output = run_cli_command([
        "genlayer", "write", contract, "deprecate_rule",
        "--args", str(rule_id)
    ])
    print("[+] Transaction submitted:")
    print(output)


def main():
    parser = argparse.ArgumentParser(description="PolicyConflictRegistry CLI Interface")
    parser.add_argument("--contract", "-c", required=True, help="Deployed contract address (0x...)")
    subparsers = parser.add_subparsers(dest="action", required=True)

    # Overview
    subparsers.add_parser("overview", help="Get contract owner, total rules, and total edges")

    # Get rule
    p_rule = subparsers.add_parser("get-rule", help="Get rule details by ID")
    p_rule.add_argument("rule_id", type=int, help="Rule ID (1-based)")

    # Is clean
    p_clean = subparsers.add_parser("is-clean", help="Check if a rule is active and free of conflicts")
    p_clean.add_argument("rule_id", type=int, help="Rule ID")

    # Get relationship
    p_rel = subparsers.add_parser("get-relationship", help="Get relationship between two rules")
    p_rel.add_argument("rule_a", type=int, help="Rule A ID")
    p_rel.add_argument("rule_b", type=int, help="Rule B ID")

    # Register rule
    p_reg = subparsers.add_parser("register", help="Register a new rule")
    p_reg.add_argument("--title", required=True, help="Rule title (max 120 chars)")
    p_reg.add_argument("--content", required=True, help="Rule content (10 - 4000 chars)")

    # Assess relationship
    p_assess = subparsers.add_parser("assess", help="Trigger AI consensus assessment between two rules")
    p_assess.add_argument("rule_a", type=int, help="Rule A ID")
    p_assess.add_argument("rule_b", type=int, help="Rule B ID")
    p_assess.add_argument("--proposed", required=True, choices=["SUPERSEDES", "DIRECT_CONFLICT", "COMPATIBLE"], help="Proposed relation")

    # Deprecate rule
    p_dep = subparsers.add_parser("deprecate", help="Deprecate an existing rule")
    p_dep.add_argument("rule_id", type=int, help="Rule ID")

    args = parser.parse_args()

    if args.action == "overview":
        cmd_get_overview(args.contract)
    elif args.action == "get-rule":
        cmd_get_rule(args.contract, args.rule_id)
    elif args.action == "is-clean":
        cmd_is_clean(args.contract, args.rule_id)
    elif args.action == "get-relationship":
        cmd_get_relationship(args.contract, args.rule_a, args.rule_b)
    elif args.action == "register":
        cmd_register_rule(args.contract, args.title, args.content)
    elif args.action == "assess":
        cmd_assess_relationship(args.contract, args.rule_a, args.rule_b, args.proposed)
    elif args.action == "deprecate":
        cmd_deprecate_rule(args.contract, args.rule_id)


if __name__ == "__main__":
    main()
