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
AS_OF = '2026-12-06'
BILLED_MONTH = '2026-10'     # newest month with ISSUED invoices — what validate() compares against
DRAFT_MONTH  = '2026-11'     # five November drafts created 3 Dec, none released yet
SOURCE = 'Nasam platform billing — NASAM-ORG-* invoice line items (October as issued, November as drafted), plus the تعديل المنظمة dialog for switched-off channels'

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
    'Dar Sonbol':    dict(on={'Trendyol': 2.0, 'Noon': 2.0, 'Namshi': 2.0}, off=['Salla'],
                          fee=4166.0, fee_from='2026-10',
                          src='fee 4,166.00/mo CONFIRMED by Tarik 10 Nov 2026 — that is the agreed figure, not '
                              'the 8,000 the organization dialog showed in September nor the 5,000 on the rate '
                              'card, and it is not to be changed. It runs from October, the first month billed: '
                              'September\'s 8,000 invoice was deleted rather than released. NASAM-ORG-86-10-2026 '
                              'was ISSUED on 15 Nov at 4,582.80 — fee plus 2% commission, the first commission ever '
                              'charged to this client'),
}
# Channels that started selling too recently for the platform to have billed them yet. Each needs a
# decision before its first full month closes, which is what validate() reports.
PENDING = {
    ('Al Safa', 'Salla'): 'signed Oct 2026 — two invoices (5,499 setup, 2,990 Salla subscription) and a store '
                          'connected 20 Oct that sold 9,429 since, but no commercial terms recorded: no rate '
                          'per channel and no monthly fee, so nothing to check its first commission month against. '
                          'No October invoice was drafted for it either',
    ('Najd', '—'):        'signed Oct 2026 (INV-000194, 3,500 setup) with no platform brand connected and no '
                          'commercial terms recorded',
    ('Nasam — 5 new brands', '—'): 'Lana Pets, عنوان القهوة, محاسن, The Beauty Secrets and '
                          'ناتشورال تاتش are isNasamManaged, connected 2-7 Nov, and sold 3,748,346.05 SAR in November from their own integration dates. '
                          'The platform drafted NOTHING for any of them. The onboarding tracker says why and '
                          'it is not an oversight: they are mid-onboarding — two at "6. Operations", two at '
                          '"5. Prices and go-live", Lana Pets still at "2. Kickoff prep" after 46 days — so no '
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
                          'way, and so has November\'s draft — a FOURTH closed month billed without it. Cumulatively '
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
DRAFTED = {
    'Dar Sonbol':   dict(total=9337.00, fee=5000.0,
        note="NASAM-ORG-86-11-2026. THE FEE HAS MOVED: 5,000 drafted, against the 4,166 Tarik "
             "confirmed on 10 Nov and said was not to be changed. ORGS still carries 4,166 and this "
             "run has NOT changed it — a draft is not an agreement, and the instruction was explicit. "
             "Tarik to confirm which figure is right before release. The rest ties: 2% on Trendyol "
             "(663 orders, 3,104.72), Namshi (288, 1,204.40), Noon (2, 8.14), Amazon (4, 19.74), and "
             "no Salla line, correct for بلا عمولة. Namshi's commission is posted to the نون revenue "
             "account, which mis-states the by-channel split but not the total"),
    'Inivita':      dict(total=5382.26, fee=1500.0,
        note="NASAM-ORG-3-11-2026. Fee and the three 7% lines all tie exactly to the platform's own "
             "GMV (Trendyol 7,966.34, Amazon 30,061.73, Noon 17,432.86). STILL NO SALLA LINE — a "
             "fourth closed month billed without it (Q9)"),
    'Alfaris Group':dict(total=3436.30, fee=2500.0,
        note="NASAM-ORG-6-11-2026. Fee 2,500 plus ten Amazon Retail PO lines at 6% (413.02) and 6% "
             "on Noon and Trendyol. No Salla line, correct — SONDOS's 376,993 on Salla earns nothing "
             "by agreement"),
    'Wadi Halfa':   dict(total=771.00, fee=0.0,
        note="NASAM-ORG-70-11-2026. Twelve retail PO lines at 4% and still no monthly fee (Q14). "
             "Every PO on it was delivered 7-28 Sep: 19,275.28 x 4% = 771.01, which pins the retail "
             "lag at exactly two months (Q11)"),
    'Nokush':       dict(total=98.52, fee=0.0,
        note="NASAM-ORG-4-11-2026. Three channels at 7%, no fee"),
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
