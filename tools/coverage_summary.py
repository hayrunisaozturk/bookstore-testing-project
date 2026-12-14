"""Summarise a coverage.xml (pytest-cov / coverage.py, Cobertura format).

Usage:  python tools/coverage_summary.py <coverage.xml> [more.xml ...]

Statement and branch coverage are calculated separately, for the TOTAL row
(root element attributes) and for every file (<class> elements):
    statement coverage = lines-covered / lines-valid
    branch coverage    = branches-covered / branches-valid
    combined           = (lines-covered + branches-covered) / (lines-valid + branches-valid)
The combined value is what the terminal report shows in its "Cover" column;
it is neither the statement nor the branch percentage.
Missed lines and partially covered branch lines are listed per file.
"""
import sys
import xml.etree.ElementTree as ET


def pct(covered, valid):
    return f"{covered}/{valid} = {100.0 * covered / valid:.1f}%" if valid else "n/a (0/0)"


def file_counts(cls):
    lines = cls.findall("./lines/line")
    stmt_valid = len(lines)
    stmt_cov = sum(1 for ln in lines if int(ln.get("hits", "0")) > 0)
    br_valid = br_cov = 0
    missed, partial = [], []
    for ln in lines:
        num = int(ln.get("number"))
        if int(ln.get("hits", "0")) == 0:
            missed.append(num)
        if ln.get("branch") == "true":
            # condition-coverage="50% (1/2)"
            frac = ln.get("condition-coverage", "").split("(")[-1].rstrip(")")
            c, v = (int(x) for x in frac.split("/"))
            br_cov += c
            br_valid += v
            if c < v:
                missing = ln.get("missing-branches", "")
                partial.append(f"line {num}: {c}/{v} outcomes"
                               + (f" (missing -> {missing})" if missing else ""))
    return stmt_cov, stmt_valid, br_cov, br_valid, missed, partial


def summarise(path):
    root = ET.parse(path).getroot()
    out = [f"## {path}", "",
           "| File | Statement | Branch | Combined (terminal Cover) |",
           "|---|---|---|---|"]
    details = []
    for cls in root.iter("class"):
        sc, sv, bc, bv, missed, partial = file_counts(cls)
        name = cls.get("filename")
        out.append(f"| {name} | {pct(sc, sv)} | {pct(bc, bv)} | {pct(sc + bc, sv + bv)} |")
        if missed or partial:
            details.append(f"- `{name}`: missed lines {missed if missed else 'none'}; "
                           f"partial branches: {'; '.join(partial) if partial else 'none'}")
    lc, lv = int(root.get("lines-covered")), int(root.get("lines-valid"))
    bc, bv = int(root.get("branches-covered")), int(root.get("branches-valid"))
    out.append(f"| **TOTAL** | **{pct(lc, lv)}** | **{pct(bc, bv)}** | **{pct(lc + bc, lv + bv)}** |")
    out += ["", "Missed statements and branch outcomes:", ""]
    out += details if details else ["- none"]
    return "\n".join(out) + "\n"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    for path in argv[1:]:
        print(summarise(path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
