Run: pip install -r requirements.txt
python app.py
Open http://localhost:8000
Requires Python hosting; GitHub Pages alone cannot run Flask. Moshier ephemeris; calendar tithi at local sunrise. Festival rules not implemented.

V5: D1 D2 D3 D9 D10; whole sign houses; local single birth record. D60 not implemented.
V6: Vimshottari 365.25-day year; five levels, active branch. Sixteen vargas; D60 convention sign-relative. Full Flask integration and external reference validation pending.

V7: partial Ashtakoota (Tara, Nadi, Bhakoot), basic Mars flag, two charts, local records. Remaining five kootas not implemented.

V8: global eclipse maxima, lunar phases, sunrise tithi observance candidates. Local eclipse visibility, festival rules, full matching and combustion pending. Flask integration not tested.

V9: Choghadiya day/night and fixed 48-minute Brahma Muhurta convention. Other requested timing systems and local eclipse visibility remain pending. Flask integration not tested in this environment.

V10: Local eclipse maxima and contact times. Contacts are geometric; not all contacts are above horizon. Sea-level observer. Remaining matching, combustion and festival rules not implemented.

V11: combustion uses geocentric longitude separation thresholds (Mars 17, Mercury 14/12, Jupiter 11, Venus 10/8, Saturn 15 degrees; direct/retrograde). Traditional convention, not physical visibility. Hourly scan may miss brief events. Added 30 proportional day/night muhurtas. Gowri, Varjyam, Amrita and Durmuhurta pending.

V12: Adds provisional Durmuhurta weekday slots using proportional day/night fifteenths. Not independently validated. Gowri, Amrit Kalam and Varjyam remain pending. Flask runtime not installed in build environment.

V13: experimental Varjyam windows for the selected nakshatra, scaled to its actual duration. Offset table not independently validated. Amrita and Gowri remain pending. No claim of full application validation.

V14: Sunrise-tithi observance candidates (uposatha, Purnima, Amavasya, Pradosha). Not Myanmar calendar or definitive festival dates. Pradosha requires sunset verification.

V15: Hindu religious observances removed from API and UI. Astronomical phases and experimental sunrise-tithi Uposatha retained. No definitive Myanmar calendar yet.
Amrit Kalam: experimental proportional ghati offsets; table not independently validated.

V16: Separate Hindu observance candidate calendar. Sunrise Ekadashi/Purnima/Amavasya, sunset Pradosha, civil-midnight monthly Shivaratri, Lahiri Makar ingress. Not validated ritual dates; skipped tithis, regional rules and annual lunar festivals remain unsupported. Existing Myanmar uposatha candidates unchanged.

V17: annual festival candidates; approximate Amanta month, no adhika month handling or skipped tithi resolution. Not a validated ritual calendar.

V18: Rangwali Holi candidate follows Holika Dahan candidate; preliminary only. New moon search bounded. Other matching and Gowri rules remain pending.

V19: Holika Dahan candidate checks sunset through four hours afterward; provisional, no Bhadra exceptions. Rangwali Holi follows candidate date.

V20: Gowri proportional slots only; traditional labels pending. Flask integration not tested.

V21: experimental Myanmar civil calendar, 1951–2100; not independently validated. Matching remains partial.

V22: Preliminary traditional Myanmar calendar day flags and dragon direction. Rules not independently validated. Full Flask integration not tested.

V23: bidirectional Myanmar civil date conversion, 1951–2100; 1800 monthly round-trip tests. Flask integration not tested. Matching remains partial.

V24: live selected-zone clock, quick zone selector and server IANA zone list. Coordinates remain independent.

V25: Local natal record search, duplicate prevention, confirmed deletion, JSON backup and validated merge import (2 MB limit). Existing localStorage key retained. Backups contain personal birth details; keep private. No cloud sync.

V26: PWA manifest, icons, network-first navigation with cached shell. API calculations require server connection; no API responses cached. HTTPS or localhost required. Installation not browser-tested.

V27: preliminary Mangala checks from ascendant, Moon and Venus, using whole-sign houses 1,2,4,7,8,12. No cancellation rules. Ashtakoota remains partial (18 points).

V28: Added directional Varna (1 point), first chart groom, second bride. Four factors, 19 possible points; remaining four factors not implemented. Traditional rules not independently validated. Updated visible version and cache.

V29: Added Graha Maitri using natural planetary friendships and Moon sign rulers. Five factors, 24 possible points. Traditional scoring variant not independently validated.
