"""CLI: plan (keyword matrix) and check (validate candidates JSONL)."""
from __future__ import annotations
import argparse, json, sys
from datetime import date
from .core import Candidate, Criteria, evaluate, keyword_matrix, render_markdown

def _criteria(a) -> Criteria:
    return Criteria(city=a.city, category=a.category,
                    since=date.fromisoformat(a.since) if a.since else None,
                    until=date.fromisoformat(a.until) if a.until else None,
                    target=a.target, require_viral=a.require_viral,
                    exclude=[x.strip() for x in (a.exclude or "").split(",") if x.strip()])

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="search-viral-new-location")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "check"):
        s = sub.add_parser(name)
        s.add_argument("--city", required=True); s.add_argument("--category", required=True)
        s.add_argument("--since"); s.add_argument("--until")
        s.add_argument("--target", type=int, default=10)
        s.add_argument("--require-viral", action="store_true")
        s.add_argument("--exclude", help="comma-separated known/excluded names")
        if name == "check": s.add_argument("candidates", help="JSONL file, one candidate per line")
    a = p.parse_args(argv); c = _criteria(a)
    if a.cmd == "plan":
        for row in keyword_matrix(c):
            print(f"{row['platform']}\t{row['query']}\t{row['search_url']}")
        return 0
    cands = [Candidate(**json.loads(line)) for line in open(a.candidates, encoding="utf-8") if line.strip()]
    result = evaluate(cands, c)
    print(render_markdown(result, c))
    return 0 if result["valid"] else 1
if __name__ == "__main__": sys.exit(main())
