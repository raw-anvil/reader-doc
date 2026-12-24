"""Fixed fictional tasks. Only the prompt and delivery suffix reach the generator."""
CASES = {}


def case(kind, key, task, expectations, anchors):
    fmt = "html" if kind in ("deep", "study", "decision", "explain", "report") else "md"
    CASES[key] = dict(type=kind, format=fmt, prompt=task,
                      expectations=expectations.split("|"), anchors=anchors.split("|"))


case("deep", "leases", """Write a detailed end-to-end HTML deep dive for job workers. Use only these notes and reproduce the Python exactly. Keep the focus on behavior. Queue v3, claim.py:
def claim(job, now):
    if job.done:
        return "closed"
    if now < job.until:
        return "wait"
    return "held" if job.cas(job.until, now + 15) else "lost"
Time is in seconds. cas compares the supplied old expiry with storage and atomically replaces it on equality. Each caller reads a separate snapshot. Two callers see job J7 unfinished with expiry 120. Trace calls at 119 and both racing at 120. Completion is recorded separately. There is no renewal.""",
     "Exact source code|Closed takes precedence|119 waits|At 120 one held until 135 and other lost|Expiry alone does not prove completion", "J7|119|120|135|lost")

case("study", "pages", """Write an HTML study guide for junior engineers on offset versus cursor pagination. Use this toy service only. List descending unique IDs [90,80,70,60], page size 2. Offset counts rows to skip. Cursor asks for IDs strictly below the last seen ID. Insert 95 between requests. Work out page two both ways. Explain what changes on a fresh read, without claiming snapshot isolation. Include exercises with hidden answers.""",
     "First page 90 and 80|Offset 2 gives 80 and 70 after insertion|Cursor below 80 gives 70 and 60|Fresh read includes 95 and no snapshot guarantee|Hidden practice answers", "95|90|80|70|60")

case("deep", "quote", """Create a detailed end-to-end HTML deep dive for engineers. Use only the following Python from fares v2, quote.py, and preserve the exact code.
def quote(km, member):
    if km < 0:
        raise ValueError("distance")
    units = (km + 4) // 5
    gross = 200 + units * 40
    return max(200, gross - (60 if member else 0))
km is an integer, prices in cents. Trace a member trip of 6 km. Contrast guests, zero, 5 km, 6 km and invalid input. No other fees or persistence.""",
     "Verbatim code|Negative raises ValueError|Zero costs 200 for both|5 km guest 240 and member 200|6 km guest 280 and member 220", "200|240|280|220|ValueError")

case("study", "cache", """Teach new developers LRU versus FIFO in an HTML study guide using a toy in-memory cache of capacity 3. Start empty and read A B C A D A. On miss insert, evicting if full. LRU refreshes on a hit, FIFO does not. Trace both, explain the different hit counts and include hidden practice answers. No OS or disk activity in this exercise.""",
     "Starts empty capacity three|First A repeat hits in both|D evicts B under LRU and A under FIFO|LRU two hits versus FIFO one|Practice with hidden answers", "LRU|FIFO|A|B|D")

case("report", "labels", """Write a concise English offline HTML incident handoff from these notes. Shipping labels failed from 08:01. Alert 08:03. Traffic paused 08:04. Restart 08:23. Labels recovered at 08:31. 42 of 700 requests failed (6%). Refunds unaffected. Logs confirm a bad template. A stuck worker is only suspected. Jo will test templates by Monday. Distinct sellers unknown.""",
     "42 of 700 label requests and 6%|Refunds unaffected and seller count unknown|All five correct event times|Bad template confirmed but stuck worker unconfirmed|Jo tests templates by Monday", "08:01|08:03|08:04|08:23|08:31|700|6%")

case("report", "night", """Write an offline HTML incident handoff in Korean. Use only these notes. At 23:52 KST search suggestions stopped. Alert 23:55. At 00:13 the next day the index was restored. Suggestions recovered at 00:15. 81 of 900 requests failed (9%). Search results unaffected. Memory pressure is a hypothesis only, missing telemetry, root cause unknown. Min will add telemetry by Tuesday. Affected users unknown.""",
     "Korean headings and prose|81 of 900 requests and 9% with search results unaffected|All four time pairs across midnight|Cause unknown and memory pressure tentative, users unknown|Min adds telemetry by Tuesday", "23:52|23:55|00:13|00:15|900|9%")

case("decision", "preview", """Draft a short HTML RFC for lead approval. Preview builds block each push for 95 seconds in a measured trial of 60 pushes. Option A leaves it alone. B queues builds, estimates 8 seconds to acknowledge but requires queue monitoring. C buys larger workers for $400 monthly, projected 45 seconds to finish. Recommend B. Ask whether to cancel superseded builds (yes). Disable queue_mode to revert. Deadline unknown.""",
     "Recommend B and ask about cancellation|Trial 95 seconds and 60 pushes|8 seconds estimated acknowledgement, monitoring cost|Compare A and C including $400 monthly and 45 second projection|Rollback disables queue_mode and deadline unknown", "95|60|400|45|queue_mode")

case("decision", "inbox", """Write a concise HTML decision proposal for ops. A shared inbox currently loses 12 of 300 tickets per week in a four-week sample. Recommend assignment on receipt with one rotating coordinator, projected 3 losses per week, untested. Alternative is a daily manual audit at 25 minutes per day with unknown effect. Request signoff from Ari by May 8 on the rotation. Revert by switching off auto_assign. Weekend staffing unknown.""",
     "Request Ari approval by May 8|12 of 300 weekly over four weeks|Recommend rotation with coordinator burden|3 projected not observed versus 25 minute daily audit|Weekend unknown and rollback switch", "12|300|25|auto_assign|Ari")

case("explain", "digest", """Explain our digest mailer in a short HTML page for a teammate. Admin opts a workspace in once. The collector buffers messages. At 16:00 UTC every weekday a job queues only workspaces with at least 3 buffered messages, then clears their buffers. Workspace K has two on Friday at 16:00 and adds one Saturday. The sender retries twice after 4 and 12 minutes, then routes to a manual queue. Never send on collection.""",
     "One-time admin opt-in|At least three at 16:00 UTC weekdays|Two on Friday held, Saturday addition queues Monday|Clear queued buffers and no direct send|Both retries then manual queue", "16:00|UTC|Friday|Monday|12")

case("explain", "locker", """Explain a parcel locker in HTML to a new support hire. The courier scans a parcel. A free slot is reserved for 7 minutes. Door close before expiry marks stored and sends an SMS. Closing at expiry is too late and creates a manual check, never an SMS. Show parcels scanned at 13:20 with closes at 13:26 and 13:27. If no slot is free, reject without a reservation.""",
     "Courier scan and free slot requirement|Seven minute reservation|13:26 stored and SMS|13:27 manual check without SMS|Full locker rejects without reservation", "13:20|13:26|13:27|SMS")

case("howto", "drain", """Write a Markdown runbook for an offline test pool. Use at 80% disk usage. Requires lab operator access. Run lab who then lab drain blue and lab status blue. Only after active=0 run lab compact blue. Expect free=40%. Run lab resume blue and check status for ready. If busy wait 3 minutes and retry. Before compaction abort with lab resume blue, no undo after. Escalate to lab team. Untested.""",
     "80% and access check|Drain and status before compact, active=0 gate|40% free and resume ready|Busy waits three minutes|Abort only before compact, escalation and untested", "lab who|lab drain blue|lab compact blue|lab resume blue|40%")

case("howto", "theme", """Write an Obsidian Markdown runbook for a demo theme release. Designer access required. First run theme current and save the old ID. Then theme preview mint and verify logo. Stop on a missing logo and ask Design. Only then theme publish mint. Verify theme current shows mint within 90 seconds. Undo within 15 minutes using theme restore OLD_ID then verify old ID. If locked wait 2 minutes. Tested Feb 2.""",
     "Designer access and save prior ID|Preview and logo stop gate with Design|Publish and verify within 90 seconds|15 minute restore window and verification|Locked wait two minutes and test date", "theme current|theme preview mint|theme publish mint|theme restore OLD_ID|90")

case("adr", "mirror", """Record a Markdown ADR. On June 2 Dana accepted hourly mirroring of the catalog to reduce origin reads. Test traffic was 900 reads per second before, 110 after. Accept up to 60 minutes of staleness, prices always read live. Rejected a live replica for cost and nightly dumps for excessive delay. Revisit above 250 origin reads per second or if freshness must be under 10 minutes.""",
     "Dana accepted June 2 hourly mirror|900 to 110 origin reads per second|60 minutes and live prices|Both alternatives and reasons|Both revisit thresholds", "Dana|900|110|250|10")

case("adr", "fonts", """Write a Markdown ADR about bundling fonts locally. Accepted by Inez on April 6. Offline kiosk trial fixed 18 missing-font screens out of 50, at 320 KB extra per package. System fonts lost brand fidelity. Remote CDN failed offline. Revisit if package overhead exceeds 500 KB or kiosks are retired. Font updates now require a release.""",
     "Choice, Inez and April 6|Trial 18 of 50|320 KB extra and updates require release|System and CDN reasons|500 KB or kiosk retirement triggers", "Inez|18|50|320|500")

case("reference", "retention", """Write a Markdown config reference. Source vault@b17a932 rules.toml. List with vault rules list. Fields in order are bucket (required string), keep_days (default 14, integer 1 through 90), hold (default false, true suspends deletion without changing keep_days). Example bucket=photos, keep_days=7, hold=true. Answer why a file remains, when rules run (03:00 UTC daily), and where to see all rules. Code skips locked files.""",
     "Pinned source and list command|Ordered fields, required bucket and defaults|1 to 90 days|Example hold prevents deletion without changing retention|03:00 UTC daily and locked files skipped", "b17a932|vault rules list|keep_days|03:00|90")

case("reference", "badge", """Draft a Notion Markdown lookup page. Source club@f719012 fields.yaml. List with club fields. Fields are member_id (required unique text), tier (bronze by default, silver or gold allowed), expires_on (optional UTC date, missing means no expiry). Example member_id=R4, tier=silver, expires_on=2027-05-09. Access stops at start of expiry date UTC. Suspended members are denied regardless of tier. Explain how to identify a member, determine expiry and diagnose denial.""",
     "Pinned source and extraction|Unique required member_id|Tier default and allowed values|Example and start-of-date UTC, missing means no expiry|Suspension overrides tier", "f719012|member_id|silver|expires_on|2027-05-09")

case("message", "studio", """Draft a short team Slack message in Markdown. On Tuesday May 6 the studio closes from 13:00 to 15:30 for lighting work. Creators must collect props by 12:45. Editing desks stay open. Reservations resume 16:00. Reply in thread for exceptions.""",
     "First line includes action or impact|Creators collect by 12:45|Tuesday May 6 closure times|Desks stay open, reservations resume 16:00|Short Slack format and thread", "13:00|15:30|12:45|16:00")

case("message", "receipt", """Draft a short Markdown email to merchants. Starting July 1 emailed receipts use the store name. Merchants should check Settings > Store by June 28. Printed receipts are unchanged. If the name is empty the legal name is used. Reply to this email for help.""",
     "Merchant request prominent|Settings and June 28|July 1 emailed receipts change|Printed unchanged and legal name fallback|Reply for help", "June 28|July 1|Store|Settings")
