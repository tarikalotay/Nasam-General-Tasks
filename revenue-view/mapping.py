# mapping.py — what the Nasam PLATFORM actually charges each client: which channels carry commission,
# at what rate, and the monthly fee. Nasam fixed this mapping in the platform in Sep 2026, so the
# platform — not the rate card — is the authority on whether a channel is invoiced.
#
# SOURCE, and its one limitation. The per-channel toggle itself (العمولة سارية / بلا عمولة in
# تعديل المنظمة) is NOT exposed in the read layer — mcp_read has no organization or channel-mapping
# view. What IS exposed is the toggle's consequence: the platform's own monthly invoice, whose line
# items name each commissioned channel, its rate and the order count, plus the رسوم شهرية fee line.
# Those invoices are read through the billing tool, and they are the same documents Wafeq holds (the
# NASAM-ORG-<org>-<MM>-<YYYY> numbers appear in both), so this is the billing engine's own output
# rather than a second opinion about it.
#
# So: a channel listed in `on` is one the platform demonstrably billed, at the rate it billed. A
# channel in `off` is one that sells but which the platform deliberately does not bill — that is
# read off the organization dialog by eye, or inferred from a channel with real GMV and no line on
# an invoice that itemises every other channel. `off` is therefore the weaker half of this table:
# when the read layer gains an organization view, replace it and drop this note.
# A channel with commission off still syncs its orders and still counts in sales; only its
# commission leaves the invoice. Never drop its GMV.
#
# HOW TO REFRESH (weekly run): read the newest NASAM-ORG-* invoice per client in full (billing tool,
# document='invoices', pass the id) and copy each commission line's channel and rate plus the
# رسوم شهرية amount into ORGS, then move AS_OF. Keys are build.py client keys.
AS_OF = '2026-12-13'
BILLED_MONTH = '2026-11'     # newest month with ISSUED invoices — what validate() compares against
DRAFT_MONTH  = '2026-11'     # November is now ISSUED; nothing is in draft
SOURCE = 'Nasam platform billing — NASAM-ORG-* invoice line items (November as issued), plus the تعديل المنظمة dialog for switched-off channels'

ORGS = {
    'Alfaris Group': dict(on={'Trendyol': 6.0, 'Noon': 6.0, 'Amazon Retail': 6.0}, off=['Salla'],
                          fee=2500.0, src='NASAM-ORG-6-10-2026, issued unchanged from its draft'),
    'Inivita':       dict(on={'Amazon': 7.0, 'Noon': 7.0, 'Trendyol': 7.0}, off=[], fee=1500.0,
                          src='NASAM-ORG-3-10-2026, issued unchanged from its draft'),
    'Nokush':        dict(on={'Amazon': 7.0, 'Noon': 7.0, 'Salla': 7.0, 'Quick-commerce': 7.0}, off=[], fee=0.0,
                          src='NASAM-ORG-4-10-2026 — no fee line, by agreement; quick-commerce added Oct'),
    'Wadi Halfa':    dict(on={'Trendyol': 4.5, 'Amazon Retail': 4.0, 'Ninja Retail': 4.0}, off=[], fee=0.0,
                          src='NASAM-ORG-70-10-2026 — Ninja Retail itemised from Oct; no fee line was even drafted '
                              'in Oct, after being dropped on release in Aug and Sep, so 0 is what this client pays'),
    # Dar Sonbol has never been invoiced a fee or any commission: its only document is INV-000159
    # (4,000 setup, Jun 2026). The organization record carries 8,000/mo, which no invoice has used.
    'Al Safa':       dict(on={'Noon': 4.0, 'Trendyol': 4.0}, off=['Salla'], fee=2500.0, fee_from='2026-11',
                          src='NASAM-ORG-114-11-2026, its FIRST commission invoice (2,646.73) — answers Q16. '
                              'Fee 2,500 plus 4% on Noon (131.41 on 3,285.29) and Trendyol (15.32 on 382.95), '
                              'both tying exactly to the platform. No Salla line, so its own store is '
                              'بلا عمولة: 62,966.21 of November Salla sales earn nothing beyond the fee'),
    'Lana Pets':     dict(on={'Amazon': 2.0, 'Noon': 2.0, 'Trendyol': 2.0}, off=['Salla'], fee=933.33,
                          fee_from='2026-11',
                          src='NASAM-ORG-123-11-2026, its first invoice (1,312.11). 2% on Amazon (26.87 on '
                              '1,343.48), Noon (56.51 on 2,825.48) and Trendyol (295.40 on 14,770.14), each '
                              'exact. CAUTION: the 933.33 fee is a PART MONTH — the store was connected 2 Nov '
                              'and the standing monthly fee is not stated on the invoice, so this figure is '
                              'right for November and probably wrong from December. No Salla line, so the '
                              '1,058,527.70 its own store sold in November earns nothing: Nasam billed 1,312.11 '
                              'on 1,085,468.84 of GMV, which is 0.12%'),
    'Alwaal':        dict(on={}, off=['Salla'], fee=1500.0, fee_from='2026-11',
                          src='NASAM-ORG-147-11-2026 (1,500.00), a monthly fee and nothing else — no commission '
                              'line on any channel. Integrated 25 Nov; 32,072.89 of Salla sales since'),
    'Dar Sonbol':    dict(on={'Trendyol': 2.0, 'Noon': 2.0, 'Namshi': 2.0}, off=['Salla'],
                          fee=4166.0, fee_from='2026-10',
                          src='CONFLICT, UNRESOLVED: the ISSUED November invoice (NASAM-ORG-86-11-2026, SENT) bills a '
                              'رسوم شهرية line of 5,000.00, not 4,166. The draft said 5,000 too and it was '
                              'released unchanged — the 481.59 the total fell on release came entirely '
                              'from commission recalculation (Trendyol 663->610 orders, Namshi 288->269). '
                              'This dict is deliberately LEFT at 4,166 because that is what Tarik '
                              'confirmed and told us not to change; the check therefore reports the '
                              'mismatch every run until he settles it. Original note follows. '
                              'fee 4,166.00/mo CONFIRMED by Tarik 10 Nov 2026 — that is the agreed figure, not '
                              'the 8,000 the organization dialog showed in September nor the 5,000 on the rate '
                              'card, and it is not to be changed. It runs from October, the first month billed: '
                              'September\'s 8,000 invoice was deleted rather than released. NASAM-ORG-86-10-2026 '
                              'was ISSUED on 15 Nov at 4,582.80 — fee plus 2% commission, the first commission ever '
                              'charged to this client'),
}
# Channels that started selling too recently for the platform to have billed them yet. Each needs a
# decision before its first full month closes, which is what validate() reports.
PENDING = {
    ('Najd', '—'):        'signed Oct 2026 (INV-000194, 3,500 setup) with no platform brand connected and no '
                          'commercial terms recorded',
    ('Nasam — 4 new brands', '—'): 'Lana Pets now has terms and an invoice, which leaves عنوان القهوة, محاسن, The Beauty Secrets and '
                          'ناتشورال تاتش. All four are isNasamManaged, connected 5-7 Nov, and sold 2,662,877.21 SAR in November between them from their own integration dates (3,748,346.05 before Lana Pets was contracted). '
                          'The platform has billed NOTHING for any of them. The onboarding tracker says why and '
                          'it is not an oversight: they are mid-onboarding — two at "6. Operations", two at '
                          '"5. Prices and go-live". Lana Pets shows the gap can close fast — it went from '
                          '"2. Kickoff prep" to contracted and invoiced inside a week — but for these four '
                          'there is still no '
                          'contract, no Wafeq contact and no rate exist yet. The exposure is that the stores '
                          'are already trading at full volume while the terms are not agreed, and every month '
                          'that passes is a month harder to charge for retrospectively',
    ('Nasam — Mahally / Mazeed', '—'): 'two channels appear in November that no mapping covers: Mahally '
                          '(Invita, Lana Pets, Sonbol, SONDOS — 9,733.11) and Mazeed (عنوان القهوة, '
                          'ناتشورال تاتش — 2,626.86). Small, but no rate is set either way and none was billed',
    ('Bimkook', 'Noon'):  'isNasamManaged on the platform, connected 26 Oct 2026, 429 sold since. Carried in '
                          'the unmapped block until 29 Nov, which was wrong. No Wafeq contact and no terms',
    ('Inivita', 'Salla'): 'connected 10 Sep 2026 and sold 215,870 in September. The September invoice has now '
                          'been ISSUED itemising Amazon, Noon and Trendyol with no Salla line, so the month is '
                          'billed and closed without it — is it 7% like Invita\'s other channels, or '
                          'no-commission like the other Salla stores? October has now been issued the same '
                          'way, and so has November\'s ISSUED invoice — a FOURTH closed month billed without it. Cumulatively '
                          'Sep 215,869.85 + Oct 76,334.99 + Nov 33,286.75 = 325,491.59 of Salla sales have been '
                          'billed with no commission line; at Invita\'s own 7% that is 22,784.41 never charged.',
}

# Channels Nasam bills BY HAND in Wafeq that the platform's own invoices never produce. This is not
# a commission switch — the money is charged, it just does not come out of the billing engine, so it
# depends on someone remembering to raise it.
PLATFORM_GAP = {}   # Ninja Retail was the only entry; the platform billed it on the October draft

# What the platform DRAFTED for September (created 3 Oct, status DRAFT — not billed until released).
# Recorded here because a draft states the platform's intent for the closing month before the ledger
# does, and two of these change standing answers. Totals are the drafted invoice totals.
DRAFTED = {}   # November was RELEASED between 6 and 13 Dec; nothing is in draft (bar three stale
               # Cloud Shelf pass-through drafts, Q25)

# What changed when November was released. The trigger asks for this every close, and this month it
# mattered: three invoices appeared that were never drafted at all, and two came down on release.
RELEASED = {
  'month': '2026-11', 'drafted_total': 19025.08, 'issued_total': 23753.99,
  'rows': [
    # client, drafted, issued, note
    ('Dar Sonbol',    9337.00, 8855.41, 'fee released UNCHANGED at 5,000 — the 481.59 fall is all commission '
                                        'recalculation as returns settled (Trendyol 663->610 orders, '
                                        '3,104.72->2,733.01; Namshi 288->269, 1,204.40->1,097.10; Amazon '
                                        '19.74->17.16). So the 4,166/5,000 question is NOT resolved by the '
                                        'release: the ledger now says 5,000'),
    ('Inivita',       5382.26, 5107.75, 'fee unchanged at 1,500; Amazon recalculated 2,104.32->1,829.81. '
                                        'Still no Salla line (Q9), now on an ISSUED invoice'),
    ('Alfaris Group', 3436.30, 3436.30, 'released unchanged'),
    ('Wadi Halfa',     771.00,  771.00, 'released unchanged'),
    ('Nokush',          98.52,  124.69, 'rose 26.17 and consolidated from three channel lines to two'),
    ('Al Safa',          0.00, 2646.73, 'NOT DRAFTED — appeared straight as an issued invoice. Its first '
                                        'commission invoice ever, and it sets its terms (Q16 answered)'),
    ('Alwaal',           0.00, 1500.00, 'NOT DRAFTED — a brand that was classed self-serve last week, now '
                                        'isNasamManaged and billed a 1,500 fee'),
    ('Lana Pets',        0.00, 1312.11, 'NOT DRAFTED — first invoice, terms now known, fee is a part month'),
  ],
}


def rate(client, channel):
    o = ORGS.get(client)
    return None if not o else o['on'].get(channel)


def commission_on(client, channel):
    """True = billed, False = deliberately not billed, None = the platform has not been read for it."""
    o = ORGS.get(client)
    if not o: return None
    if channel in o['on']: return True
    if channel in o['off']: return False
    return None


def fee(client):
    o = ORGS.get(client)
    return None if not o else o.get('fee')


def confirmed():
    return set(ORGS)


def validate(known, gmv_cc, comm_cc, fee_c, rate_obs, months, closed_month):
    """Hold the platform's mapping against what the workbook bills.

    known        {(client, channel)} the workbook has any figure for
    gmv_cc       (client, channel, month) -> sales
    comm_cc      (client, channel, month) -> commission billed
    fee_c        client -> {month: monthly fee billed}
    rate_obs     (client, channel) -> set of rates seen on the invoices
    Returns [(severity, who, channel, finding)] — 'x' needs a decision, 'i' is informational.
    """
    out = []
    for ck, o in sorted(ORGS.items()):
        for ch, r in sorted(o['on'].items()):
            g = gmv_cc.get((ck, ch, closed_month), 0.0)
            c = comm_cc.get((ck, ch, closed_month), 0.0)
            if abs(c) < 0.005 and g > 0.005:
                out.append(('x', ck, ch, f'platform bills this channel at {r:g}% and it sold {g:,.0f} '
                                         f'in {closed_month}, but no commission is booked that month'))
            seen = {x for x in rate_obs.get((ck, ch), set())}
            if seen and r not in seen:
                out.append(('x', ck, ch, f'platform billed {r:g}%, the ledger shows '
                                         + ' / '.join(f'{x:g}%' for x in sorted(seen))))
        for ch in sorted(o['off']):
            c = sum(comm_cc.get((ck, ch, m), 0.0) for m in months)
            g = gmv_cc.get((ck, ch, closed_month), 0.0)
            if abs(c) > 0.005:
                out.append(('x', ck, ch, f'commission is switched off, yet {c:,.2f} is booked in the window'))
            elif g > 0.005:
                out.append(('i', ck, ch, f'commission off by agreement — {g:,.0f} of sales in {closed_month} '
                                         f'earns nothing and is shown for visibility only'))
        f, got = o.get('fee'), fee_c.get(ck, {}).get(closed_month, 0.0)
        if f and o.get('fee_from') and closed_month < o['fee_from']:
            f = None          # the fee had not started yet in the month being checked
        if f and abs(got - f) > 0.005:
            out.append(('x', ck, '—', f'platform fee {f:,.0f}/mo, ledger shows {got:,.2f} in {closed_month}'))
        if not f and abs(got) > 0.005:
            out.append(('x', ck, '—', f'no fee line on the platform invoice, yet {got:,.2f} is booked in {closed_month}'))
        if o.get('fee_from') and closed_month < o['fee_from']:
            out.append(('i', ck, '—', f"monthly fee of {o['fee']:,.0f} agreed and running from "
                                      f"{o['fee_from']}, so nothing is expected in {closed_month}"))
        mapped = set(o['on']) | set(o['off'])
        for (kk, ch) in sorted(known):
            if kk == ck and ch not in mapped and ch != 'Amazon Retail' \
               and not is_pending(ck, ch) \
               and gmv_cc.get((ck, ch, closed_month), 0.0) > 0.005:
                out.append(('i', ck, ch, 'sells but appears on no platform invoice — not mapped either way'))
    for (ck, ch), why in sorted(PENDING.items()):
        out.append(('x', ck, ch, why))
    for (ck, ch), why in sorted(PLATFORM_GAP.items()):
        c = sum(comm_cc.get((ck, ch, m), 0.0) for m in months)
        out.append(('x', ck, ch, why + f' — {c:,.2f} booked in the window by hand'))
    for ck, d in sorted(DRAFTED.items()):
        out.append(('d', ck, '—', f"drafted {d['total']:,.2f} for {DRAFT_MONTH}"
                                  + (f" (fee {d['fee']:,.0f})" if d['fee'] else ' (no fee)')
                                  + ' — ' + d['note']))
    unconf = sorted({k for k, c in known} - confirmed())
    if unconf:
        out.append(('i', ', '.join(unconf), '—', 'no platform invoice to read — still on rate-card terms'))
    return out


def is_pending(client, channel):
    return (client, channel) in PENDING
