#!/usr/bin/env python3
"""Make a review scorer kit for a new Summit client from this template.

Usage:
  python3 new_client.py DEST --business "Example Bistro" --owner Alex [--poster Ryan]

Copies the shared code, rules and tests into DEST and writes DEST/client.json with
the names filled in and an empty menu list. Then list the client's menu items in
client.json (see README.md). Never overwrites an existing kit's client.json or
tracker.json, so it can also be used to update a kit's code to the latest template.
"""
import argparse, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = ["scorer.py", "ingest_alerts.py", "ingest_full.py", "tracker.py", "run.sh", "rules.json", "RULES.md", "README.md",
          "tests/run_tests.py", "tests/sample_alerts.json", "tests/sample_full_read.json", "tests/test_alert_script.js",
          "apps-script/ReviewAlerts.template.gs", "apps-script/make_alert_script.py"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dest")
    ap.add_argument("--business", required=True)
    ap.add_argument("--owner", required=True, help="who gets the take-action alerts")
    ap.add_argument("--poster", default="Ryan", help="who posts the replies")
    a = ap.parse_args(argv)
    dest = os.path.abspath(a.dest)
    if dest == HERE or dest.startswith(HERE + os.sep):
        sys.exit("Pick a folder outside the template.")
    for rel in SHARED:
        os.makedirs(os.path.dirname(os.path.join(dest, rel)) or dest, exist_ok=True)
        shutil.copyfile(os.path.join(HERE, rel), os.path.join(dest, rel))
    # every labelled reference set under examples/ (client.json + test_reviews.json)
    for name in sorted(os.listdir(os.path.join(HERE, "examples"))):
        for f in ("client.json", "test_reviews.json"):
            src = os.path.join(HERE, "examples", name, f)
            if os.path.exists(src):
                os.makedirs(os.path.join(dest, "examples", name), exist_ok=True)
                shutil.copyfile(src, os.path.join(dest, "examples", name, f))
    os.chmod(os.path.join(dest, "run.sh"), 0o755)
    cj = os.path.join(dest, "client.json")
    if os.path.exists(cj):
        print("Kept the existing client.json; code and shared rules updated.")
    else:
        c = json.load(open(os.path.join(HERE, "client.template.json")))
        c.update(business=a.business, owner=a.owner, poster=a.poster)
        c["_about"] = c["_about"].replace(" new_client.py fills business, owner and poster.", "")
        json.dump(c, open(cj, "w"), indent=1, ensure_ascii=False)
        print("Made %s for %s. Next: list the menu items in client.json." % (dest, a.business))
    return 0


if __name__ == "__main__":
    sys.exit(main())
