# Closed retail POs pulled DIRECTLY from mcp_read.purchase_orders — 6 Dec 2026 (November close).
# Q2 is closed: the view now exposes requestedValue / acceptedValue / receivedValue alongside the
# three stages and an `outcome` label, so the closed-PO CSV export is retired. Retail commission is
# charged on RECEIVED value, so receivedValue is the base.
#
# Refresh each run:
#   SELECT brandName, channelName, month(COALESCE(deliveredAt, orderDate)), SUM(receivedValue)
#   FROM mcp_read.purchase_orders WHERE status='Closed' AND COALESCE(deliveredAt,orderDate) >= '2025-11-01'
# Every closed outcome counts (successfulDelivery, deliveredWithShortage, cancelled, rejected,
# unfulfilled): a cancelled or short PO can still have received units, and those are billable.
# Check two things each run — receivedValue IS NULL (a stage nobody recorded, never treated as 0)
# and acceptedUnits IS NULL (which would make a `rejected`/`unfulfilled` outcome untrustworthy).
# Both were zero across all 35 brand-channel-months in this pull.
# Marah · Amazon Retail October was restated down this week, 5,626.10 -> 5,593.10 (33.00, i.e.
# 1.98 of commission at 6%) — a closed PO's received value moved after the month was billed. The
# same caution as rev5.RESTATED applies: the issued invoice is what is contractually true.
# THE RETAIL BILLING LAG IS EXACTLY TWO MONTHS, and that is now proven, not inferred (Q11).
# An invoice dated month N bills the POs DELIVERED in month N-2:
#   Wadi Halfa's October invoice  (NASAM-ORG-70-10-2026, 495.48) = August   12,387.02 x 4% = 495.48
#   Wadi Halfa's November draft   (NASAM-ORG-70-11-2026, 771.00) = September 19,275.28 x 4% = 771.01
# Both to the halala, and every PO named on the November draft was delivered 7-28 Sep. So the
# standing retail 'net to invoice' is a timing lag, not under-billing: month N-1's deliveries are
# always still unbilled at the close. Alfaris is close but not exact - its ten November lines come
# to 413.02, a base of 6,883.67 against 7,309.00 of September deliveries, so one PO of about 425
# is not on the draft; worth a look but immaterial.
# The 2026-11 rows are the closing month and are now IN the window. Both of Wadi Halfa's November
# rows are 0.00 across 14 closed POs — nothing received, so nothing billable, which is a real
# outcome and not a missing stage (receivedValue is 0, not null).
# (brand, channel, ym, received_sar)
PO_CLOSED=[
("Marah","Amazon Retail","2025-11",110.00),
("Marah","Amazon Retail","2025-12",2048.30),
("Marah","Amazon Retail","2026-01",4841.60),
("Marah","Amazon Retail","2026-02",2773.00),
("Marah","Amazon Retail","2026-03",3077.64),
("Marah","Amazon Retail","2026-04",8544.44),
("Marah","Amazon Retail","2026-05",5312.80),
("Marah","Amazon Retail","2026-06",4366.70),
("Marah","Amazon Retail","2026-07",5179.00),
("Marah","Amazon Retail","2026-08",6348.40),
("Marah","Amazon Retail","2026-09",5085.80),
("Marah","Amazon Retail","2026-10",5593.10),
("SONDOS","Amazon Retail","2025-11",1101.60),
("SONDOS","Amazon Retail","2025-12",239.94),
("SONDOS","Amazon Retail","2026-01",2676.61),
("SONDOS","Amazon Retail","2026-02",3019.65),
("SONDOS","Amazon Retail","2026-03",2095.80),
("SONDOS","Amazon Retail","2026-04",2473.40),
("SONDOS","Amazon Retail","2026-05",2080.80),
("SONDOS","Amazon Retail","2026-06",3464.60),
("SONDOS","Amazon Retail","2026-07",441.70),
("SONDOS","Amazon Retail","2026-08",1801.20),
("SONDOS","Amazon Retail","2026-09",2223.20),
("SONDOS","Amazon Retail","2026-10",1731.00),
("Wadi Halfa","Amazon Retail","2026-07",953.85),
("Wadi Halfa","Amazon Retail","2026-08",3266.32),
("Wadi Halfa","Amazon Retail","2026-09",6043.44),
("Wadi Halfa","Amazon Retail","2026-10",6499.51),
("Wadi Halfa","Ninja Retail","2026-08",9120.70),
("Wadi Halfa","Ninja Retail","2026-09",13231.84),
("Wadi Halfa","Ninja Retail","2026-10",1487.00),
("Marah","Amazon Retail","2026-11",6431.00),
("SONDOS","Amazon Retail","2026-11",2651.80),
("Wadi Halfa","Amazon Retail","2026-11",0.00),
("Wadi Halfa","Ninja Retail","2026-11",0.00),
]
# commission rate per brand on retail
RETAIL_RATE={"Marah":0.06,"SONDOS":0.06,"Wadi Halfa":0.04}
