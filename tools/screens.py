"""The example screens on "Who it is for": one for each kind of firm or company, each drawn as that firm's own screen.

Every figure is an example. The flag at the foot of each screen is the same one the home page shows for that kind,
so the two pages never disagree. build.py places a screen wherever a page says <!--screen:KEY-->.
"""


def _bar(title, when, tabs):
    t = ''.join(('<b>%s</b>' if i == 0 else '<span>%s</span>') % x for i, x in enumerate(tabs))
    return ('<div class="sx-bar"><span>%s</span><span>%s</span></div>\n            <div class="sx-tabs">%s</div>' % (title, when, t))


def _kpis(items, cls=''):
    cells = ''.join('<div%s><b>%s</b><span>%s</span></div>' % (' class="w"' if len(i) > 2 else '', i[0], i[1]) for i in items)
    return '<div class="sx-kpis%s">%s</div>' % (' ' + cls if cls else '', cells)


def _rows(cap, grid, head, rows):
    out = ['<div class="sx-sec"><p class="sx-cap">%s</p>' % cap, '<div class="sx-rows %s">' % grid]
    out.append('<div class="sx-h">%s</div>' % ''.join('<span>%s</span>' % h for h in head))
    for r in rows:
        out.append('<div>%s</div>' % ''.join('<span>%s</span>' % c for c in r))
    out.append('</div></div>')
    return '\n            '.join(out)


def _flag(word, what, why):
    return ('<div class="sx-flag"><span><b class="flagged">%s</b> %s</span><span class="src">%s</span></div>' % (word, what, why))


OK, WARN, PLAIN = '<i class="chip ok">%s</i>', '<i class="chip w">%s</i>', '<i class="chip">%s</i>'


def _dots(on, bad=0, total=4):
    return '<span class="dots">%s</span>' % ''.join(
        '<i class="%s"></i>' % ('on' if k < on else 'bad' if k < on + bad else '') for k in range(total))


def _meter(pct, warn=False):
    return '<b class="mini%s"><i class="p-%d"></i></b>' % (' w' if warn else '', pct)


SCREENS = {
    'finance': ('a finance team: the month-end close, with each reconciliation, its difference and its sign-offs', [
        _bar('March close', 'Day 4 of 6', ['Close board', 'Reconciliations', 'Flux review', 'Reports']),
        _kpis([('31 of 52', 'tasks done'), ('5', 'waiting on others'), ('2', 'overdue', 1)]),
        _rows('Reconciliations', 'g-recon', ['Account', 'Difference', 'Prepared', 'Reviewed'], [
            ['Operating bank', '<b class="warn">$1,240</b>', 'JM Apr 4', WARN % 'Open'],
            ['Payroll clearing', '$0', 'JM Apr 3', OK % 'AK Apr 4'],
            ['Accounts payable', '$0', 'RS Apr 3', OK % 'AK Apr 4'],
            ['Intercompany', '$0', 'RS Apr 4', PLAIN % 'In review'],
        ]),
        _flag('Flag.', 'Operating account: the bank balance is $1,240 below the general ledger.',
              'Why: the bank cleared two payments to one vendor on March 3, and the ledger has one. Source: bank statement, March 3.'),
    ]),
    'pe': ('a private equity fund: quarterly reporting packages from twelve portfolio companies, each tied to its books', [
        _bar('Q3 reporting packages', 'Day 12 of 30', ['Packages', 'Tie-out', 'Investor reports', 'Capital calls']),
        '<div class="sx-sec"><p class="sx-cap">Twelve portfolio companies</p><div class="cogrid">'
        + ''.join('<span class="co-%s">%d</span>' % (c, n) for n, c in
                  [(1, 'tied'), (2, 'tied'), (3, 'q'), (4, 'tied'), (5, 'rec'), (6, 'tied'), (7, 'q'), (8, 'tied'),
                   (9, 'late'), (10, 'tied'), (11, 'rec'), (12, 'tied')])
        + '</div><p class="legend"><span><i class="co-tied"></i>Tied to the books, 7</span><span><i class="co-q"></i>Questions open, 2</span>'
          '<span><i class="co-rec"></i>Received, not checked, 2</span><span><i class="co-late"></i>Late, 1</span></p></div>',
        _rows('Tie-out, company 7', 'g-tie', ['Line', 'Package', 'Trial balance', ''], [
            ['Revenue, Q3', '$736,000', '$552,000', WARN % '$184,000'],
            ['EBITDA, Q3', '$118,300', '$118,300', OK % 'Tied'],
            ['Debt', '$1,250,000', '$1,250,000', OK % 'Tied'],
        ]),
        _flag('Flag.', 'Company 7’s Q3 revenue is $184,000 above its trial balance.',
              'Why: September is counted twice. Source: ledger export, row 316.'),
    ]),
    'quant': ('a quantitative firm: each strategy against its daily loss limit, the kill switch, and positions checked against the broker', [
        _bar('Strategies', 'Today', ['Risk', 'Positions', 'Data checks', 'Audit log']),
        _kpis([('6', 'trading'), ('1', 'halted at risk limit', 1), ('3', 'paper trading')]),
        _rows('Daily loss limits', 'g-risk', ['Strategy', 'Loss limit used', '', 'State'], [
            ['Strategy 1', _meter(48), '48%', OK % 'Trading'],
            ['Strategy 2', _meter(62), '62%', OK % 'Trading'],
            ['Strategy 4', _meter(100, True), '100%', WARN % 'Halted'],
            ['Strategy 7', _meter(15), '15%', PLAIN % 'Paper'],
        ]),
        '<div class="sx-line"><span>Kill switch</span>' + OK % 'Armed' + '<span>Start-of-day positions against the broker, 06:30</span>' + WARN % '1 break' + '</div>',
        _flag('Break.', 'Strategy 2 shows 200 shares more than the broker.',
              'Why: one 200-share fill is recorded twice. Source: execution log entry 1198, and the broker’s fill report, line 41.'),
    ]),
    'fintech': ('a fintech company: the ledger reconciled to the processor’s settlement, payout by payout', [
        _bar('Ledger reconciliation', 'Today', ['Reconciliation', 'Settlement', 'Exceptions', 'Audit trail']),
        _kpis([('12,406', 'auto-matched'), ('38', 'matched by rule'), ('4', 'open exceptions', 1)]),
        _rows('Settlement', 'g-settle', ['Payout', 'Ledger', 'Processor', ''], [
            ['0410', '$482,100', '$482,100', OK % 'Tied'],
            ['0411', '$519,750', '$519,750', OK % 'Tied'],
            ['0412', '$466,090', '$466,400', WARN % '$310'],
        ]),
        '<div class="sx-line"><span>Oldest open exception</span><b>2 days</b><span>Payouts received at the bank</span><b>3 of 3</b><span>Matching-rule changes this month</span><b>3, each approved and logged</b></div>',
        _flag('Flag.', 'Payout 0412: the ledger is $310 below the processor’s settlement report.',
              'Why: one refund is posted twice in the ledger. Source: settlement file, line 88.'),
    ]),
    'accounting': ('an accounting and tax firm: returns by stage before the deadline, and the documents each client still owes', [
        _bar('Returns', '9 days to April 15', ['Returns', 'Documents', 'Signatures', 'Month-end']),
        _kpis([('64', 'waiting on documents', 1), ('118', 'in preparation'), ('41', 'in review'), ('27', 'awaiting Form 8879'), ('19', 'on extension')], 'five'),
        _rows('Waiting on documents', 'g-docs', ['Client', 'Still owed', 'Reminder'], [
            ['Client 0142', 'Form 1098', WARN % 'Due today'],
            ['Client 0207', 'Schedule K-1', PLAIN % 'Sent Friday'],
            ['Client 0311', 'Form 1099-B, W-2', PLAIN % 'Sent March 2'],
        ]),
        _flag('Flag.', 'Client 0142: interest on the return is $860 below the Forms 1099-INT received.',
              'Why: one 1099-INT is not entered. Source: document 31, page 2.'),
    ]),
    'wealth': ('a wealth and advisory firm: each new account from paperwork to funded, and the quarter’s review packets', [
        _bar('New accounts', 'This month', ['Onboarding', 'Transfers', 'Review packets', 'Records']),
        _rows('Sent, signed, at custodian, funded', 'g-steps', ['Account', 'Steps', 'Stage'], [
            ['011 · Trust', _dots(4), OK % 'Funded'],
            ['012 · Rollover IRA', _dots(3), PLAIN % 'At custodian'],
            ['014 · Joint', _dots(2, 1), WARN % 'Not in good order'],
            ['017 · Roth IRA', _dots(1), PLAIN % 'Awaiting signature'],
        ]),
        '<div class="sx-sec"><p class="sx-cap">Quarterly review packets</p><div class="sx-prog">' + _meter(75)
        + '<span><b>45 of 60</b> assembled from custodian and planning data</span></div></div>',
        _flag('Flag.', 'Household 014’s transfer came back from the custodian not in good order.',
              'Why: a signature is missing on the transfer form. Source: the custodian’s rejection notice, Friday.'),
    ]),
    'law': ('a law firm: matters by deadline, with intake, the conflicts check and the engagement letter beside each', [
        _bar('Matters', 'Next 14 days', ['Deadlines', 'Intake', 'Conflicts', 'Engagement letters']),
        _kpis([('5', 'deadlines this week', 1), ('8', 'awaiting client'), ('4', 'ready for attorney review')]),
        _rows('Deadlines', 'g-law', ['Due in', 'Matter', 'What is due', 'Intake'], [
            ['3 days', '2231 · KT', 'Answer', WARN % 'Letter unsigned'],
            ['4 days', '2198 · MR', 'Discovery responses', OK % 'Cleared'],
            ['6 days', '2240 · KT', 'Opposition brief', OK % 'Cleared'],
            ['9 days', '2215 · DL', 'Motion hearing', OK % 'Cleared'],
        ]),
        _flag('Flag.', 'Matter 2231 has a filing due in three days.',
              'Why: its engagement letter is unsigned and its conflicts check is not cleared. Source: matter record, intake checklist.'),
    ]),
    'ops': ('a distributor: today’s orders by stage, and each backorder against its promised date and purchase order', [
        _bar('Orders', 'Today', ['Orders', 'Backorders', 'Purchase orders', 'Invoices']),
        _kpis([('42', 'shipped'), ('17', 'picking'), ('9', 'backordered'), ('3', 'past promised date', 1)], 'four'),
        _rows('Backorders', 'g-back', ['Order', 'Promised', 'Purchase order', ''], [
            ['5490', 'March 3', 'PO 881, due March 6', WARN % '2 days late'],
            ['5497', 'March 4', 'PO 881, due March 6', WARN % '1 day late'],
            ['5502', 'March 9', 'PO 884, due March 7', OK % 'On time'],
            ['5511', 'March 10', 'Not on a PO', WARN % 'No PO'],
        ]),
        _flag('Flag.', 'Order 5518 is invoiced twice.',
              'Why: it was re-sent after an address change. Source: order system, order 5518, and two invoices in the accounting system.'),
    ]),
}


def inner(key):
    """The screen alone, for the home page's rotating examples: the same screen "Who it is for" shows, from one source."""
    label, parts = SCREENS[key]
    return ('<div class="sx" role="img" aria-label="Example screen for %s. Example figures, not client data.">\n            %s\n          </div>'
            % (label, '\n            '.join(parts)))


def figure(key):
    label, parts = SCREENS[key]
    body = '\n            '.join(parts)
    return ('<figure class="screen seg-screen deep">\n'
            '          <div class="sx" role="img" aria-label="Example screen for %s. Example figures, not client data.">\n            %s\n          </div>\n'
            '          <figcaption>An illustration of a screen Alra builds. Example figures, not client data.</figcaption>\n'
            '        </figure>' % (label, body))
