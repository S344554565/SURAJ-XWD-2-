"""
reporter.py — Impersonation report helper (legitimate use only)

Ye file automated reporting NAHI karti. Ye:
1. Aapko Meta ke official report links/steps deti hai
2. Har case ka evidence record rakhti hai (tracker DB mein)
3. Follow-up ke liye reminder date calculate karti hai

Usage:
    python reporter.py --url "https://facebook.com/fake.profile" \
                       --handle "fake.handle" \
                       --target "Your Real Name"
"""

import argparse
import sqlite3
from datetime import datetime, timedelta

DB = "cases.db"

# Meta ke official (manual) report channels — yahan se hi file karein
OFFICIAL_CHANNELS = {
    "impersonation_form": "https://www.facebook.com/help/contact/295309487309948",
    "profile_report":     "Profile > ... menu > Find support or report profile "
                          "> Pretending to be someone > Me",
    "copyright_form":     "https://www.facebook.com/help/contact/1758255661104383",
    "business_ip":        "https://business.facebook.com/help/contact/1758255661104383",
}


def print_steps(url: str):
    print("\n=== REPORT KARNE KE STEPS (manual, official) ===")
    print(f"1. Fake profile kholen: {url}")
    print(f"2. Menu se report karein:\n   {OFFICIAL_CHANNELS['profile_report']}")
    print(f"3. Impersonation form (fastest, real cases ke liye):\n   {OFFICIAL_CHANNELS['impersonation_form']}")
    print(f"4. Agar aapke photos use hue hain (copyright, usually faster):\n   {OFFICIAL_CHANNELS['copyright_form']}")
    print(f"5. Business/brand impersonation ke liye:\n   {OFFICIAL_CHANNELS['business_ip']}")
    print("\nTIP: Report karne se PEHLE profile ka screenshot + archive.org snapshot lein.\n")


def save_case(url: str, handle: str, target: str):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    followup = (datetime.utcnow() + timedelta(days=7)).strftime("%Y-%m-%d")
    c.execute(
        """INSERT INTO "case"
           (platform_url, target_name, fake_handle, evidence_url, status, notes, created, last_update)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (url, target, handle, "", "filed",
         f"Follow-up date: {followup}", datetime.utcnow(), datetime.utcnow()),
    )
    conn.commit()
    conn.close()
    print(f"✅ Case saved in {DB}. Follow-up reminder: {followup}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--url", required=True, help="Fake profile ka URL")
    p.add_argument("--handle", default="", help="Fake account ka handle/username")
    p.add_argument("--target", required=True, help="Aapka asli account/naam")
    a = p.parse_args()

    print_steps(a.url)
    save_case(a.url, a.handle, a.target)
