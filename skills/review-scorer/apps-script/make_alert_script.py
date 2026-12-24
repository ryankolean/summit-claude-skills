#!/usr/bin/env python3
"""Make the take-action alert script (Google Apps Script) for this kit's client.

Usage: python3 apps-script/make_alert_script.py [--live]

Reads client.json (business, owner, owner_email, poster, alert_match, time_zone) and
rules.json (alert stars, red-flag words, reply target), fills ReviewAlerts.template.gs
and writes apps-script/ReviewAlerts.gs. The script starts in test mode unless --live is
given. Making the file sends nothing and installs nothing.
"""
import argparse, json, os, sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(KIT, "apps-script")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", action="store_true", help="start with test mode off")
    ap.add_argument("--client", default=os.path.join(KIT, "client.json"))
    a = ap.parse_args(argv)
    if not os.path.exists(a.client):
        sys.exit("No client.json in this kit. Make the kit with new_client.py first.")
    c = json.load(open(a.client))
    r = json.load(open(os.path.join(KIT, "rules.json")))
    missing = [k for k in ("business", "owner", "owner_email", "poster", "alert_match") if not c.get(k)]
    if missing:
        sys.exit("Fill these in client.json first: " + ", ".join(missing))
    cfg = {
        "business": c["business"], "alertMatch": c["alert_match"],
        "ownerName": c["owner"], "ownerEmail": c["owner_email"], "posterName": c["poster"],
        "timeZone": c.get("time_zone") or "America/Detroit",
        "maxStars": r["alert"]["max_stars"],
        "redFlags": r["alert"]["red_flags"] + c.get("red_flags", []),
        "alertOnRedFlags": c.get("alert_on_red_flags", r["alert"].get("red_flags_alert", False)),
        "freshnessHours": r.get("tracker", {}).get("freshness_hours", 24),
        "dryRun": not a.live,
    }
    src = open(os.path.join(HERE, "ReviewAlerts.template.gs")).read()
    out = src.replace("/*CONFIG*/{}/*END*/", json.dumps(cfg, indent=2, ensure_ascii=False))
    path = os.path.join(HERE, "ReviewAlerts.gs")
    open(path, "w").write(out)
    print("Wrote %s for %s (%s)." % (path, c["business"], "live" if a.live else "test mode"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
