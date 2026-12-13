# Platform GMV, active brands — mcp_read.revenue pull 13 Dec 2026: (brand, channel, ym, gmv, orders)
# WHICH BRANDS ARE NASAM'S: mcp_read.brands carries an isNasamManaged flag. It is the platform's own
# answer and it settles a question this file used to guess at. Read it every run:
#   SELECT id,"brandName","isActive","isNasamManaged" FROM mcp_read.brands   (includeInactive:true)
# On 29 Nov it names 15 active managed brands. The nine this file has always carried are managed;
# Bimkook is managed too (it was wrongly in UNMAPPED below); five more were connected in November
# and are listed in NEW_MANAGED further down. Every other active brand is isNasamManaged=false —
# self-serve App Store stores, not Nasam clients. That closes the open question UNMAPPED used to
# carry: they are not prospects mid-onboarding and not test data.
# NAME: the platform renamed the brand "Invita" to "Inivita" in Nov 2026. It is kept as "Invita"
# here, the name the whole series and every past delivery uses; the pull selects "Inivita" and
# emits "Invita". The CLIENT key in build.py has always been "Inivita" — they are not the same key.
# totalRevenue excludes shipping and is already net of cancels/returns.
#
# Two brand-channels are EXCLUDED here because the platform backfilled a long history when the
# channel was first connected, and GMV from before Nasam served it is not Nasam's to show:
#   Sonbol · Salla   — connected 13 Aug 2026, backfilled to Feb 2026. Counted from the integration
#                      date only, via add6.SONBOL_FROM_INTEGRATION (build.py injects it).
#   Al-safa Care · Salla — connected 20 Oct 2026, backfilled a full year (1299 orders from Oct 2025).
#                      EXCLUDED ENTIRELY from the list below: every month of it predates the
#                      integration, so none of it belongs in a Nov 2025 - Sep 2026 window. Only the
#                      2,699.05 earned from 20 Oct 2026 is Nasam's, and that falls in October.
#   Invita · Salla   — connected 10 Sep 2026, backfilled a full year (1.48M SAR, Sep 2025 onward).
#                      Same rule: only the 215,869.85 earned from 10 Sep 2026 is Nasam's, and that
#                      is Nasam's, so the row below is September only. Not yet commissioned (Q9).
# Churned brands come from old_gmv.py (15 Aug snapshot — the platform no longer serves them).
REV_ACT=[
("Arabesque","Salla","2026-05",109.25,1),
("Arabesque","Salla","2026-06",383.53,3),
("Arabesque","Salla","2026-07",1289.44,7),
("Arabesque","Salla","2026-08",376.91,3),
("Arabesque","Salla","2026-09",125.64,1),
("Arabesque","Trendyol","2026-05",2299.68,11),
("Arabesque","Trendyol","2026-06",3654.88,19),
("Arabesque","Trendyol","2026-07",3704.90,12),
("Arabesque","Trendyol","2026-08",10045.89,53),
("Arabesque","Trendyol","2026-09",6236.12,40),
("Arabesque","Trendyol","2026-10",255.35,2),
("Invita","Amazon","2025-11",7479.44,37),
("Invita","Amazon","2025-12",9883.89,48),
("Invita","Amazon","2026-01",9814.10,54),
("Invita","Amazon","2026-02",19227.78,125),
("Invita","Amazon","2026-03",19579.02,127),
("Invita","Amazon","2026-04",16941.30,127),
("Invita","Amazon","2026-05",22888.68,110),
("Invita","Amazon","2026-06",10251.25,57),
("Invita","Amazon","2026-07",12498.20,89),
("Invita","Amazon","2026-08",16415.60,116),
("Invita","Amazon","2026-09",11418.55,87),
("Invita","Amazon","2026-10",7247.35,50),
("Invita","Jahez","2026-03",132.00,1),
("Invita","Jahez","2026-07",79.00,1),
("Invita","Noon","2025-11",5824.50,36),
("Invita","Noon","2025-12",10642.50,58),
("Invita","Noon","2026-01",11781.00,70),
("Invita","Noon","2026-02",6210.48,41),
("Invita","Noon","2026-03",4496.25,27),
("Invita","Noon","2026-04",3795.00,23),
("Invita","Noon","2026-05",825.00,5),
("Invita","Noon","2026-06",1155.00,5),
("Invita","Noon","2026-07",4265.00,27),
("Invita","Noon","2026-08",12002.33,75),
("Invita","Noon","2026-09",5558.40,43),
("Invita","Noon","2026-10",9775.54,62),
("Invita","Salla","2026-09",215869.85,1449),
("Invita","Salla","2026-10",76334.99,472),
("Invita","Trendyol","2025-11",15144.20,83),
("Invita","Trendyol","2025-12",9456.48,45),
("Invita","Trendyol","2026-01",8031.34,37),
("Invita","Trendyol","2026-02",4749.63,23),
("Invita","Trendyol","2026-03",8003.19,45),
("Invita","Trendyol","2026-04",1542.73,8),
("Invita","Trendyol","2026-05",660.00,3),
("Invita","Trendyol","2026-06",961.16,6),
("Invita","Trendyol","2026-07",2867.08,16),
("Invita","Trendyol","2026-08",264.72,2),
("Invita","Trendyol","2026-09",3942.82,21),
("Invita","Trendyol","2026-10",1745.45,11),
("Marah","Noon","2026-08",478.87,6),
("Marah","Noon","2026-09",679.00,11),
("Marah","Salla","2026-04",8389.84,18),
("Marah","Salla","2026-05",4398.61,20),
("Marah","Salla","2026-06",9995.03,26),
("Marah","Salla","2026-07",15389.77,58),
("Marah","Salla","2026-08",5451.03,32),
("Marah","Salla","2026-09",2086.40,13),
("Marah","Salla","2026-10",5234.20,27),
("Marah","Trendyol","2026-03",38.71,1),
("Marah","Trendyol","2026-04",739.21,6),
("Marah","Trendyol","2026-05",6865.19,121),
("Marah","Trendyol","2026-06",3488.84,63),
("Marah","Trendyol","2026-07",1180.74,11),
("Marah","Trendyol","2026-08",17560.13,317),
("Marah","Trendyol","2026-09",15907.16,258),
("Marah","Trendyol","2026-10",4381.33,79),
("Nokush","Amazon","2025-11",1830.40,41),
("Nokush","Amazon","2025-12",1549.86,34),
("Nokush","Amazon","2026-01",1133.21,21),
("Nokush","Amazon","2026-02",3766.07,75),
("Nokush","Amazon","2026-03",3163.41,42),
("Nokush","Amazon","2026-04",3290.10,49),
("Nokush","Amazon","2026-05",4630.67,78),
("Nokush","Amazon","2026-06",3952.03,58),
("Nokush","Amazon","2026-07",2668.25,34),
("Nokush","Amazon","2026-08",1607.42,27),
("Nokush","Amazon","2026-09",395.45,6),
("Nokush","Jahez","2026-10",38.98,1),
("Nokush","Noon","2025-11",56.95,1),
("Nokush","Noon","2025-12",393.40,8),
("Nokush","Noon","2026-01",569.65,7),
("Nokush","Noon","2026-02",829.45,10),
("Nokush","Noon","2026-03",209.95,1),
("Nokush","Noon","2026-04",1370.74,13),
("Nokush","Noon","2026-05",2807.69,44),
("Nokush","Noon","2026-06",1353.00,20),
("Nokush","Noon","2026-07",1892.50,30),
("Nokush","Noon","2026-08",1475.33,28),
("Nokush","Noon","2026-09",484.62,10),
("Nokush","Noon","2026-10",397.85,4),
("Nokush","Salla","2025-11",356.41,3),
("Nokush","Salla","2025-12",1022.55,5),
("Nokush","Salla","2026-01",653.12,4),
("Nokush","Salla","2026-02",953.57,5),
("Nokush","Salla","2026-03",855.08,5),
("Nokush","Salla","2026-04",1241.39,5),
("Nokush","Salla","2026-05",1236.82,6),
("Nokush","Salla","2026-06",900.51,6),
("Nokush","Salla","2026-08",246.00,1),
("Nokush","Salla","2026-09",706.19,5),
("Nokush","Salla","2026-10",1578.63,7),
("Nokush","Trendyol","2025-11",2712.23,38),
("Nokush","Trendyol","2025-12",287.74,10),
("Nokush","Trendyol","2026-01",56.95,1),
("Nokush","Trendyol","2026-02",164.29,3),
("Nokush","Trendyol","2026-03",342.83,7),
("Nokush","Trendyol","2026-04",43.57,1),
("Sense","Noon","2026-08",159.00,3),
("Sense","Noon","2026-09",257.00,5),
("Sense","Noon","2026-10",265.00,5),
("Sense","Salla","2026-04",2004.08,15),
("Sense","Salla","2026-05",3751.67,27),
("Sense","Salla","2026-06",2042.55,18),
("Sense","Salla","2026-07",4879.35,25),
("Sense","Salla","2026-08",1407.68,14),
("Sense","Salla","2026-09",377.76,3),
("Sense","Salla","2026-10",233.45,3),
("Sense","Trendyol","2026-05",1345.56,22),
("Sense","Trendyol","2026-06",6459.64,132),
("Sense","Trendyol","2026-07",745.47,11),
("Sense","Trendyol","2026-08",10317.09,208),
("Sense","Trendyol","2026-09",3170.88,63),
("Sense","Trendyol","2026-10",182.57,3),
("SONDOS","Jahez","2026-04",561.48,6),
("SONDOS","Jahez","2026-06",324.85,1),
("SONDOS","Noon","2026-05",2062.47,38),
("SONDOS","Noon","2026-06",5937.49,132),
("SONDOS","Noon","2026-08",1701.16,19),
("SONDOS","Noon","2026-09",2666.50,35),
("SONDOS","Noon","2026-10",49.00,1),
("SONDOS","Salla","2026-03",217.60,1),
("SONDOS","Salla","2026-04",24706.58,109),
("SONDOS","Salla","2026-05",48459.50,116),
("SONDOS","Salla","2026-06",69284.01,160),
("SONDOS","Salla","2026-07",199016.56,462),
("SONDOS","Salla","2026-08",36095.94,130),
("SONDOS","Salla","2026-09",154113.89,809),
("SONDOS","Salla","2026-10",418458.76,2390),
("SONDOS","Trendyol","2025-12",467.82,10),
("SONDOS","Trendyol","2026-01",380.31,4),
("SONDOS","Trendyol","2026-02",6088.50,114),
("SONDOS","Trendyol","2026-03",2303.84,46),
("SONDOS","Trendyol","2026-04",4114.03,71),
("SONDOS","Trendyol","2026-05",3123.65,43),
("SONDOS","Trendyol","2026-06",2298.80,29),
("SONDOS","Trendyol","2026-07",1269.98,19),
("SONDOS","Trendyol","2026-08",20623.15,258),
("SONDOS","Trendyol","2026-09",41243.67,351),
("SONDOS","Trendyol","2026-10",3987.09,42),
("Wadi Halfa","Trendyol","2026-04",199.00,1),
("Wadi Halfa","Trendyol","2026-05",534.25,2),
("Wadi Halfa","Trendyol","2026-06",366.25,2),
("Wadi Halfa","Trendyol","2026-07",1200.15,7),
("Wadi Halfa","Trendyol","2026-08",180.15,1),
# --- November 2026, the month closed by this run (pull 6 Dec 2026) ---
("Arabesque","Trendyol","2026-11",734.05,6),
("Invita","Amazon","2026-11",30061.73,206),
("Invita","Mahally","2026-11",165.00,1),
("Invita","Noon","2026-11",17432.86,126),
("Invita","Salla","2026-11",33286.75,212),
("Invita","Trendyol","2026-11",7966.34,43),
("Marah","Salla","2026-11",4610.85,17),
("Marah","Trendyol","2026-11",5897.78,90),
("Nokush","Jahez","2026-11",404.20,2),
("Nokush","Salla","2026-11",1377.09,7),
("Sense","Salla","2026-11",1155.95,7),
("Sense","Trendyol","2026-11",932.11,14),
("SONDOS","Mahally","2026-11",1395.98,8),
("SONDOS","Noon","2026-11",98.00,2),
("SONDOS","Salla","2026-11",376993.23,2112),
("SONDOS","Trendyol","2026-11",1059.42,15),
# SONBOL's NON-SALLA channels. Until this run build.py skipped every Sonbol row and injected only
# add6.SONBOL_FROM_INTEGRATION as "Salla", so these channels were BILLED with their GMV shown
# nowhere — Sonbol's October invoice charged 2% on Namshi and Trendyol that no sheet displayed.
# They are safe to add because the platform has just split them OUT of the Salla rollup: Sonbol's
# October Salla reading fell 458,243.01 -> 440,150.38, i.e. by 18,092.63, which is exactly
# Namshi 7,196.40 + Noon 53.40 + Trendyol 10,842.83. Total October GMV is unchanged; only the
# channel split is corrected. Every month here is after the 13 Aug 2026 integration.
# AL-SAFA CARE's NON-SALLA channels, from its 20 Oct 2026 integration. Same omission Sonbol had
# until last week: AL_SAFA_FROM_INTEGRATION is Salla only, so these channels were in no sheet — and
# as of November they are BILLED, 4% on Noon (131.41) and Trendyol (15.32) on NASAM-ORG-114-11-2026.
# The invoice ties exactly to the Noon figure below: 3,285.29 x 4% = 131.41.
("Al-safa Care","Noon","2026-10",1793.68,10),
("Al-safa Care","Noon","2026-11",3285.29,22),
("Al-safa Care","Trendyol","2026-11",382.95,6),
("Sonbol","Namshi","2026-10",7196.40,38),
("Sonbol","Noon","2026-10",53.40,1),
("Sonbol","Trendyol","2026-10",10842.83,43),
("Sonbol","Amazon","2026-11",986.90,4),
("Sonbol","Mahally","2026-11",170.09,1),
("Sonbol","Namshi","2026-11",57869.20,282),
("Sonbol","Noon","2026-11",406.80,2),
("Sonbol","Trendyol","2026-11",146237.55,643),
]
# A CLOSED MONTH'S GMV CAN MOVE AFTER IT WAS BILLED. In the week to 29 Nov the rollup for
# Nokush · Salla fell in two months that were invoiced and paid a year ago:
#   2025-11  777.45 / 6 orders  ->  356.41 / 3 orders
#   2025-12  2,172.19 / 10      ->  1,022.55 / 5
# The rows above now carry the new figures, because the platform's current rollup is what the
# platform reports; the restatement is recorded here so the GMV column is never read as the base
# the commission was charged on. It is not: Nokush's own December 2025 invoice
# (NASAM-ORG-4-12-2025, Paid) bills Salla commission of 80.47, i.e. a base of 1,149.57 — between
# last week's reading and this one, and matching neither. On the same invoice Amazon ties exactly
# (1,549.86 / 34 orders), Noon ties on value but not order count (6 on the invoice, 8 in the view),
# and Trendyol ties on neither. So the revenue rollup and the billing engine's order basis have
# never agreed for old months, and both drift. What is contractually true is the issued invoice,
# which build.py reads from Wafeq and which did not change. The mapping check is unaffected: it
# only ever compares the newest closed month (mapping.BILLED_MONTH), where the drift is slight.
RESTATED=[("Nokush","Salla","2025-11",777.45,356.41),("Nokush","Salla","2025-12",2172.19,1022.55),
# Sonbol October, twice: 459,038.29 (22 Nov) -> 458,243.01 (29 Nov) -> 440,150.38 (6 Dec). The
# second move is not a restatement of value but a CHANNEL SPLIT (see the Sonbol rows above):
# total October GMV is unchanged, the other channels simply left the Salla rollup.
("Sonbol","Salla","2026-10",459038.29,440150.38),
# Two closed, paid months moved by exactly +132.00 each with order counts unchanged, which looks
# like a reclassification rather than trade: 18.48 of commission at Invita's 7% on GMV that only
# appeared after the months were billed.
("Invita","Amazon","2026-01",9682.10,9814.10),
("Invita","Amazon","2026-02",19095.78,19227.78),
# Marah's October retail PO fell again, 5,593.10 -> 5,410.70 (182.40, i.e. 10.94 at 6%).
("Marah","Amazon Retail","2026-10",5593.10,5410.70)]

# Invita - Salla from its integration date (10 Sep 2026), for the run that first reports September.
INVITA_SALLA_FROM_INTEGRATION=(215869.85, 1449)   # 10-30 Sep 2026
# Al-safa Care - Salla from its integration date (20 Oct 2026), by month. build.py injects it.
AL_SAFA_FROM_INTEGRATION={"2026-10":(9428.84,36),"2026-11":(62966.21,143)}   # Salla only; Noon and
# Trendyol are in REV_ACT above from November. Al Safa still has NO invoice of any kind (Q16).

# Brands the PLATFORM syncs that this workbook does NOT cover, with the GMV earned from each one's
# own integration date (everything before that is backfill and is not Nasam's to show).
# isNasamManaged is FALSE for every brand in this block: the platform itself says they are not
# Nasam's clients. None maps to a Wafeq client and none has ever been invoiced. They are reported
# on sheet 1 as their own block and never folded into a total.
#   العيسائي للاطفال موندو توندو also appears in build.py SAAS_SUBS as a Salla app trial that
#   lapsed in June, which fits: these are App Store stores Nasam's app serves, not managed brands.
# (brand, ym, gmv, orders, synced_on)
UNMAPPED=[
# RIWAQ was DEACTIVATED on the platform in the week to 22 Nov while still selling (last order
# 15 Nov, 2,463 confirmed orders). A deactivated brand's revenue rollup stops being maintained, so
# its figures decay on every later pull — Sep had already fallen 98,692 -> 30,711 and Oct had
# vanished entirely. These two rows are therefore FROZEN at the last complete reading, 15 Nov,
# the same treatment old_gmv.py gives the churned brands. Do not refresh them.
("RIWAQ","2026-09",98691.58,547,"2026-09-08"),
("RIWAQ","2026-10",116401.79,740,"2026-09-08"),
("العيسائي للاطفال موندو توندو","2026-10",105783.63,478,"2026-10-25"),
("بريم بوكس PREMBOX","2026-10",12260.91,46,"2026-10-26"),
# Bimkook was here last week. It is isNasamManaged=TRUE, so it is not an unmapped store: it has
# moved to NEW_MANAGED below. Its only in-window sales are 97.48 / 2 orders from 26 Oct.
]
# Synced but with no sales since: MOODYUL (4 Oct). The test store متجر تجريبي, بدر للتقنية and
# ساعات have been deactivated on the platform and drop out of this block.
UNMAPPED_NO_SALES=["MOODYUL"]   # متجر تجريبي, بدر للتقنية and ساعات were deactivated with no sales
UNMAPPED_FROZEN={"RIWAQ":"2026-11-22"}   # deactivated: figures above are the last complete reading

# CONNECTED IN NOVEMBER 2026 — AFTER THIS WORKBOOK'S WINDOW.
# Thirteen brands joined the platform between 2 and 27 Nov 2026. Every one arrived with its history
# backfilled (a year or more of it), so their Nov 2025 - Oct 2026 figures in mcp_read.revenue are
# pre-integration backfill and NONE of it is Nasam's. Keeping them out of REV_ACT is the same
# integration-date rule already applied to Sonbol, Invita·Salla and Al-safa Care. The backfill they
# bring is large enough to matter: Lana Pets alone shows 388k-1.14m SAR a month on Salla from
# Nov 2025, محاسن 5.46m on Zid in September, and folding any of it in would overstate the window by
# millions. Figures below are from each brand's own integration date to 29 Nov 2026.
#
# NEW_MANAGED_ROWS — isNasamManaged=TRUE, each brand counted FROM ITS OWN INTEGRATION DATE only.
# November is now a closed month inside the window, so these are no longer a post-window memo: they
# are managed brands with real in-window GMV and, so far, no revenue at all. build.py injects them
# and they appear in Managed FAM GMV with nothing commissioned, which is the honest picture.
# They are NOT a billing oversight. The onboarding master tracker (Drive, rewritten twice a working
# day) puts them mid-onboarding: The Beauty Secrets and ناتشورال تاتش at "6. Operations",
# عنوان القهوة and محاسن at "5. Prices and go-live", Lana Pets still at "2. Kickoff prep" after
# 46 days. No contract, no Wafeq contact, no rate. The stores are trading at full volume while the
# terms are unagreed. (brand, channel, ym, gmv_from_integration, orders)
NEW_MANAGED_ROWS=[
# الوعل Alwaal flipped to isNasamManaged this week and was BILLED a 1,500 monthly fee for November
# (NASAM-ORG-147-11-2026, fee only, no commission line). Integrated 25 Nov, so only the 32,072.89
# earned from that date is Nasam's — the 81,067.54 the platform shows for all of November includes
# 24 days of backfill. It was in SELF_SERVE_NOV until this run, which was wrong.
("الوعل Alwaal","Salla","2026-11",32072.89,162),
("Lana Pets","Amazon","2026-11",1343.48,6),
("Lana Pets","Mahally","2026-11",8002.04,20),
("Lana Pets","Noon","2026-11",2825.48,20),
("Lana Pets","Salla","2026-11",1058527.70,3233),
("Lana Pets","Trendyol","2026-11",14770.14,90),
("The Beauty Secrets","Amazon","2026-11",499.97,5),
("The Beauty Secrets","Trendyol","2026-11",650.10,9),
("The Beauty Secrets","Zid","2026-11",288571.85,1578),
("عنوان القهوة","Mazeed","2026-11",2485.75,34),
("عنوان القهوة","Trendyol","2026-11",13694.62,303),
("عنوان القهوة","Zid","2026-11",896841.72,10292),
("محاسن","Trendyol","2026-11",304.20,1),
("محاسن","Zid","2026-11",1190058.21,4685),
("ناتشورال تاتش","Amazon","2026-11",5059.41,51),
("ناتشورال تاتش","Mazeed","2026-11",141.11,1),
("ناتشورال تاتش","Trendyol","2026-11",510.85,4),
("ناتشورال تاتش","Zid","2026-11",264059.42,1383),
("Bimkook","Noon","2026-10",97.48,2),
("Bimkook","Noon","2026-11",331.43,7),
]
NEW_MANAGED_FROM={"الوعل Alwaal":"2026-11-25","Lana Pets":"2026-11-02","The Beauty Secrets":"2026-11-05","عنوان القهوة":"2026-11-05",
                  "محاسن":"2026-11-05","ناتشورال تاتش":"2026-11-07","Bimkook":"2026-10-26"}

# MANAGED BUT CONNECTED AFTER NOVEMBER — nothing of theirs belongs in this window.
# The platform flagged four more brands isNasamManaged in the week to 13 Dec. Their integration
# dates are all December, so every riyal the revenue view shows them earning in November is
# pre-integration backfill:
#   دخوني   — THE BIGGEST THING ON THE PLATFORM. 322,782,365.67 SAR and 904,112 orders all-time,
#             history back to 29 Mar 2025, and 24,940,553.20 on Zid in November alone — more than
#             four times the rest of the book put together. It synced in December: there are zero
#             orders before 5 Dec 2026 and its brand id (234) precedes قارورة's (237, integrated
#             9 Dec). Counting its November would overstate the window roughly five-fold. This is
#             the integration-date rule earning its keep; do not let it in without a real
#             integration date and terms.
#   قارورة   — integrated 9 Dec 2026. Its 17,927.52 of November is backfill.
#   Breath, Weft — flagged managed, no sales yet.
# Revisit each at the December close, when a from-integration figure will be the right one to take.
MANAGED_POST_WINDOW=[
("دخوني","on or after 2026-12-05",24940553.20,78972),
("قارورة","2026-12-09",17927.52,116),
]

# SELF_SERVE_NOV — isNasamManaged=FALSE. App Store stores that joined in November; recorded so the
# unmapped block is not read as the whole of what the platform syncs. Not Nasam's revenue.
SELF_SERVE_NOV=[
("سيف بلص","2026-11-15",89690.12,337),
("ليقنت","2026-11-16",4133.26,29),
("متجر باجبع","2026-11-25",2031.54,18),
("Ebbdaa art","2026-11-27",2002.82,3),
("ماتشا البحر™","2026-11-18",1735.55,14),
("Dasty","2026-11-21",1472.58,16),
("wave","2026-11-16",267.80,2),
]
# retained for build.py compatibility (retail now comes from po_plat.py — platform purchase orders)
PO=[]
