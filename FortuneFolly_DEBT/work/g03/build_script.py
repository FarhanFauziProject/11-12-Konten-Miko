# G03 screenplay source. Generates story/SCRIPT_TIMED_EN.json + story/SCREENPLAY_EN.md and validates timing.
# Run: python work/g03/build_script.py
# Film text is English. Times are seconds on the 24 fps timeline (animation on 2s).
import json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FPS = 24
MAX_WPS = 3.0   # spoken words per second ceiling (natural pace ~2.5)

def tc(t):
    m, s = divmod(t, 60); f = round((s - int(s)) * FPS)
    return f"{int(m):02d}:{int(s):02d}:{f:02d}"

# kind: action | dialogue | vo | insert (on-screen text/UI) | sfx
# A = action, D = dialogue, V = voice-over/off-screen voice, I = insert/on-screen text
def A(t0, t1, action, shot=None, audio=None): return dict(kind='action', t0=t0, t1=t1, action=action, shot=shot, audio=audio)
def D(t0, t1, speaker, line, action=None, shot=None): return dict(kind='dialogue', t0=t0, t1=t1, speaker=speaker, line=line, action=action, shot=shot)
def V(t0, t1, speaker, line, action=None, shot=None): return dict(kind='vo', t0=t0, t1=t1, speaker=speaker, line=line, action=action, shot=shot)
def I(t0, t1, text, action=None, shot=None, audio=None): return dict(kind='insert', t0=t0, t1=t1, text=text, action=action, shot=shot, audio=audio)

CHARACTERS = {
    'OLIVER': 'Bank janitor, debt-free by choice. Dry, warm, understated.',
    'VICTORIA': 'Sponsored emergency hero on mandatory debt-service shifts. Polished in public, clipped in private.',
    'LEDGER': 'Senior bank executive. Calm, economical; straightens his cuff when control slips.',
    'JUNE': 'Oliver\'s co-worker, veteran cleaner. Notices everything.',
    'NELL': 'Train conductor.',
    'CHAIR': 'Chair of the fictional independent Resolution Board. Calm, unseen face (abstract).',
    'NARRATOR': 'Opening voice only.',
    'CUSTOMER': 'Lobby customer (OP005, S03, S12).',
    'ASSISTANT': 'Ledger\'s staffer with a tablet (flashback).',
    'BANK SYSTEM': 'Automated phone voice.',
    'CLERK': 'Clerk trapped in the elevator (muffled).',
    'KID': 'Child at the crosswalk.',
    'REPORTER': 'TV voice.',
    'PR AIDE': 'Ledger\'s aide.',
    'ANCHOR': 'News voice.',
}

SCENES = [
 dict(id='S01', t0=0, t1=30, location='Viaduct / bank exterior / lobby / back office', time='Day (Tuesday)',
  beat='Rescue invoice; Oliver powerless; transfer cliffhanger',
  want='Audience: understand the world in one breath. Oliver: finish his shift unseen.',
  obstacle='A world where power is billed; Oliver has none.',
  turn='A back-office transfer under Clause 7.4 hands Oliver $999,999,999,999 of debt, and with it gravity.',
  setup=['Usage fees are separate from the balance (OP002)', 'Clause 7.4 emergency transfer, STAFF 0417 (OP006)', 'Viaduct broken section (OP001)', 'Payment chime motif: friendly', 'Heavier objects lag (OP007)', '"Could you move?" (OP005)'],
  payoff=[],
  claim='Fees are charged separately from the debt itself; a loan is the borrower\'s liability.', refs=['C02', 'C05'],
  end_state='Oliver holds the most debt in the city and has never borrowed a cent.',
  events=[
   A(0, 4, 'Wide, slow push. VICTORIA stops a train sliding toward a broken section of viaduct; commuters brace.', shot='OP001', audio='Train rumble, brake squeal, rising score.'),
   V(0.5, 3.8, 'NARRATOR', "In this world, power wasn't earned through training.", shot='OP001'),
   I(4, 7, 'RESCUE USAGE FEE  $48,000 — ADDED TO BALANCE', action="Insert on Victoria's wrist display; her smile falters.", shot='OP002', audio='Cheer cuts under a friendly payment chime.'),
   V(4.8, 6.2, 'NARRATOR', 'It was borrowed.', shot='OP002'),
   A(7, 11, 'Bank exterior. A queue under the ad BORROW YOUR SUPERPOWER; traffic and door cycles.', shot='OP003', audio='City bed, muffled ad.'),
   V(7.5, 10.5, 'NARRATOR', 'The more you owed, the stronger you became.', shot='OP003'),
   A(11, 15, 'Lobby. A customer levitates a briefcase. OLIVER bends to pick up his dropped mop by hand.', shot='OP004', audio='Footsteps, mop clunk.'),
   V(12.5, 14, 'NARRATOR', 'Oliver owed nothing.', shot='OP004'),
   A(15, 19, 'Over the shoulder. The customer barely looks at Oliver, who quietly steps aside.', shot='OP005', audio='Queue murmur, small pause.'),
   D(16, 17.2, 'CUSTOMER', 'Could you move?', shot='OP005'),
   I(19, 23, 'EMERGENCY TRANSFER — CLAUSE 7.4 — TARGET: STAFF 0417 / OLIVER', action='Back office. A transfer log; the operator stays out of frame.', shot='OP006', audio='Keyboard, detuned payment chime.'),
   V(20, 22.5, 'NARRATOR', 'Until one Tuesday morning…', shot='OP006'),
   A(23, 27, 'Lobby. Paper lifts first, then keys, then a bead of coffee. Oliver looks up and freezes. Nearby people react in sequence.', shot='OP007', audio='Room tone drops, paper flutter, low swell.'),
   I(27, 30, 'BALANCE  $999,999,999,999', action="Oliver's mop rises out of reach. Close on the debt display. Cut on his reaction, then black.", shot='OP008', audio='Single chime, brief silence.'),
   V(27.1, 29.8, 'NARRATOR', '…he became the most powerful man alive.', shot='OP008'),
  ]),
 dict(id='S02', t0=30, t1=75, location="Oliver's apartment / bank corridor (flashback)", time='Night, same Tuesday',
  beat='Oliver at home; patched lunchbox; bank corridor flashback shows emergency clause',
  want='Make it stop: dispute the debt.', obstacle='The bank has no dispute path; the clause was buried in a form he tapped.',
  turn='He realizes he was chosen because his record is spotless.',
  setup=['Patched lunchbox', 'Folded FINAL NOTICE with fine print (his mother\'s shop)', 'Staff form page 212 / Clause 7.4 / tapped', 'Power band arrives'],
  payoff=['Clause 7.4 (from OP006)'],
  claim='Replacing a debtor normally requires the parties\' consent (novation); here a fictional clause hides that "consent" in a staff form.', refs=['C39'],
  end_state='Oliver wears the band. Small objects lift when he is anxious.',
  events=[
   A(30, 36, 'Tiny, tidy apartment. Oliver at the table. Each time his phone buzzes, a spoon lifts off the table; he pins it down. By the sink, a lunchbox with a taped hinge and a re-stitched handle. On the fridge, under a magnet: a folded notice, THE LITTLE STITCH — FINAL NOTICE, with dense fine print.', audio='Fridge hum.'),
   V(36, 41, 'BANK SYSTEM', 'Congratulations on your new credit line. For disputes, press nine.', action='Oliver presses nine.'),
   V(41, 43.5, 'BANK SYSTEM', 'Disputes are currently unavailable.'),
   A(43.5, 46, 'Oliver freezes, then looks at his hand: the finger that pressed.'),
   A(46, 46.5, 'FLASHBACK: bank corridor, last week, cool light. Oliver mopping. An ASSISTANT approaches with a tablet.'),
   D(46.5, 49, 'ASSISTANT', 'Staff records update. Just tap acknowledge.'),
   D(49.2, 50.2, 'OLIVER', 'What is it?'),
   D(50.4, 52.4, 'ASSISTANT', "Benefits. Everybody's signing."),
   I(52.4, 56, 'PAGE 212/212 — 7.4 DESIGNATED OBLIGOR (EMERGENCY TRANSFER)', action="Oliver's thumb scrolls endless text; the clause flickers past; he taps ACKNOWLEDGE."),
   I(56, 62, 'CREDIT FILE — OTHER DEBTS: NONE — PAYMENT HISTORY: PERFECT — STAFF ID 0417', action='PRESENT. His laptop screen.'),
   D(62.5, 67, 'OLIVER', 'Of course. The only spotless account in that building.', action='Quietly.'),
   A(67, 75, 'Doorbell. A courier box: HALDEN CROWN — YOUR POWER BAND. He straps it on. A friendly chime. The spoon, his keys and the lunchbox lift an inch; the lunchbox lags behind the rest. He presses it back down with one hand. Hold on his face.', audio='Friendly chime.'),
  ]),
 dict(id='S03', t0=75, t1=120, location='Bank: service corridor, break room, service elevator, restroom, lobby', time='Next morning',
  beat='Oliver discovers gravity: mop, coffee, elevator; tries to hide it',
  want='Keep his job and stay invisible.', obstacle='The power leaks when he is nervous, and every use chimes.',
  turn='He chooses to use it to free trapped clerks, then hides behind his cart.',
  setup=['Every use: USAGE FEE — OVER LIMIT — DUE NOW, then PAID — INTERNAL (unnoticed)', 'June notices'],
  payoff=['Heavier objects lag (OP007)', 'Levitating briefcase (OP004)'],
  claim='Fictional usage fees are billed per use, separate from interest.', refs=['C05'],
  end_state='He can control it, barely. Someone is quietly paying his bills.',
  events=[
   A(75, 82, 'Service corridor. Oliver drops his mop; it stops mid-fall and hovers. He glances around and makes a small gesture; it floats back into his hand. Band: USAGE FEE $2,400 — OVER LIMIT — DUE NOW. As he looks away, a second line blinks: PAID — INTERNAL.', audio='Intrusive chime.'),
   A(82, 88, 'Break room. JUNE pours coffee. Oliver bumps the cup; the spill stops in mid-air, and the droplets crawl back into the cup.'),
   D(88.0, 90.6, 'JUNE', 'Did your coffee just go back in?'),
   D(90.8, 91.8, 'OLIVER', 'Humidity.'),
   D(92, 93.2, 'JUNE', 'Uh-huh.'),
   A(93.5, 101, 'Service elevator stuck between floors, alarm ringing. Oliver lays a palm on the doors and closes his eyes. The car rises smoothly to the floor; the doors open; two puzzled clerks step out.', audio='Elevator alarm.'),
   V(94, 95.5, 'CLERK', "Hello? We're stuck!", action='Muffled through the doors.'),
   A(101, 106, 'Oliver is already behind his cleaning cart, mopping intensely. Band: USAGE FEE $18,900 — OVER LIMIT — DUE NOW / PAID — INTERNAL.', audio='Chime.'),
   D(106.5, 109.5, 'OLIVER', 'Okay. Small things. Only small things.', action='Whispering to the band in the restroom. A paper-towel roll unspools upward in a spiral; he grabs it.'),
   A(113, 120, 'Lobby, under the BORROW YOUR SUPERPOWER poster. A customer\'s levitating briefcase wobbles near Oliver, then drops. He catches it by hand and hands it back. He walks off, hands in pockets.'),
   D(116, 117, 'CUSTOMER', 'Thanks?'),
  ]),
 dict(id='S04', t0=120, t1=165, location='Street on a hill / executive office / bank façade', time='Lunch hour to evening',
  beat='Public rescue attracts cameras; bank advertises him',
  want='Save the kids, then disappear.', obstacle='Phones everywhere; the bank sees a marketing asset.',
  turn='His face replaces the bank billboard.',
  setup=['Ledger introduced: "our largest asset"', 'Ledger\'s cuff habit', 'Power licenses can lapse (truck)'],
  payoff=['BORROW YOUR SUPERPOWER billboard (OP003)', 'Lunchbox'],
  claim='To the bank, Oliver\'s debt is an asset, its largest one.', refs=['C01'],
  end_state='Oliver is famous against his will, and the bank profits from it.',
  events=[
   A(120, 127, 'A delivery truck on a steep street. Its dash reads POWER LICENSE EXPIRED; the truck dies and rolls backward toward a crosswalk, a stroller and schoolkids.', audio='Truck power-down whine.'),
   A(127, 133, 'Oliver drops his lunchbox and raises a hand. The truck slows and stops inches from the stroller. His hand trembles. Phones rise all around.'),
   I(133, 136, 'USAGE FEE $310,000 — OVER LIMIT — DUE NOW / PAID — INTERNAL', audio='Chime.'),
   D(136.2, 137.8, 'KID', 'Are you a hero?'),
   D(138.0, 140.0, 'OLIVER', "I'm on my lunch break.", action='He picks up the lunchbox and walks away fast.'),
   A(140, 147, 'Montage: phone clips multiply across screens.'),
   V(140.5, 145.5, 'REPORTER', 'Who is the mystery man who stopped a runaway truck with one hand?'),
   A(147, 148, 'Executive office, glass wall. LEDGER, in a restrained low angle, watches the clip.'),
   D(148, 150.2, 'PR AIDE', "Sir, he's one of our janitors."),
   D(150.8, 153.2, 'LEDGER', "He's our largest asset. Polish him.", action='He straightens his cuff.'),
   A(153, 160, 'Bank façade. The BORROW YOUR SUPERPOWER billboard flips to Oliver\'s blurry phone photo: THE TRILLION-DOLLAR JANITOR. DREAM BIGGER. BORROW BIGGER. A ticker: HALDEN CROWN +6%.'),
   A(160, 165, 'Oliver on the sidewalk in front of the bank, beneath the billboard, pulls his cap lower. Hold.'),
  ]),
 dict(id='S05', t0=165, t1=215, location='Bank rooftop', time='Dusk',
  beat='Victoria shows contract and usage fee ledger; Oliver sees fees rising',
  want='Victoria: do the onboarding and go home. Oliver: understand the bill.',
  obstacle='The contract is built so a borrower at the cap cannot absorb any charge.',
  turn='The $1T safety covenant: every new charge is due immediately. Interest capitalizes on the 1st, in eleven days.',
  setup=['$1T cap, immediate due (owner decision)', 'Interest daily, capitalizes monthly on the 1st: eleven-day clock', '"Who pays the fees?"'],
  payoff=['PAID — INTERNAL lines (S03, S04)'],
  claim='Principal, interest and fees are distinct; interest accrues daily, and unpaid interest added to the balance makes debt grow.', refs=['C03', 'C05', 'C06', 'C07'],
  end_state='Oliver knows the trap and the date it springs.',
  events=[
   A(165, 171, 'VICTORIA lands beside Oliver, who is eating from his patched lunchbox. Exhausted, she reflexively starts her public smile, then drops it.'),
   D(171.5, 175, 'VICTORIA', "They sent me to onboard you. I'm supposed to smile."),
   D(175.3, 176.8, 'OLIVER', "You don't have to."),
   D(177, 178, 'VICTORIA', 'Thank you.', action='She projects his ledger from her band.'),
   I(178, 186, 'PRINCIPAL $999,999,999,999.00 | INTEREST (DAILY, CAPITALIZES MONTHLY ON THE 1ST) $412,876,301.37 ↑ | USAGE FEES — DUE NOW $331,300.00 | PAID — INTERNAL $331,300.00', action='Four separate lines; the interest figure ticks upward.'),
   D(186.5, 191.5, 'VICTORIA', 'Principal. Interest. Fees. Three separate lines, three separate ways to drown.'),
   D(192, 194, 'OLIVER', 'Who pays the fees?'),
   D(194.5, 197.5, 'VICTORIA', "Strange. Nobody's ever paid mine.", action='She scrolls; a clause enlarges.'),
   I(197.5, 201, 'SAFETY COVENANT: BALANCE CAP $1,000,000,000,000. ANY CHARGE THAT WOULD REACH THE CAP IS DUE IMMEDIATELY.'),
   D(201, 207, 'VICTORIA', "You're one dollar under the cap. Every charge skips the loan and lands on you. Today."),
   D(207.2, 209.0, 'OLIVER', "And if I can't pay?"),
   D(209.1, 213.5, 'VICTORIA', 'Default. They freeze you, repossess the contract, and somebody eats the loss.'),
   D(213.6, 214.8, 'OLIVER', 'Eleven days.', action='Looking at CAPITALIZES ON THE 1ST and the calendar on his band.'),
  ]),
 dict(id='S06', t0=215, t1=265, location='Ribbon cutting / bridge photo-op / locker room / gala entrance', time='Days pass',
  beat='Mandatory hero shifts; Victoria misses family event; Oliver tries to refuse',
  want='Victoria: get to her niece\'s show. Oliver: say no.', obstacle='Refusal is a breach; the penalty is due now and unpaid amounts trigger default.',
  turn='Oliver takes Victoria\'s gala shift to see who pays his bills.',
  setup=["Pip's show / crayon drawing", 'Payments go to fees and interest first'],
  payoff=['$1T cap (S05)', 'PAID — INTERNAL'],
  claim='Payments are usually applied to fees and interest before principal.', refs=['C04'],
  end_state='Victoria goes to the show. Oliver starts hunting the payer.',
  events=[
   A(215, 222, "Montage: Oliver's band, ASSIGNED SHIFT 06:00 RIBBON CUTTING, then 14:00 BRIDGE PHOTO-OP. He lifts a ceremonial ribbon with gravity while executives grin. Chime, PAID — INTERNAL, every time.", audio='Chime, increasingly intrusive.'),
   I(222, 229, 'PAYMENT $9,000 → FEES $6,100 → INTEREST $2,900 → PRINCIPAL $0.00', action="Victoria's band as she makes a payment."),
   D(229.3, 234, 'VICTORIA', 'Six years of payments. Fees first, then interest. The principal never moves.'),
   A(234, 239, "Locker room. Victoria's phone: a message from PIP with a crayon drawing of Victoria flying: SHOW STARTS AT 7!! Her band: ASSIGNED 19:00 — SPONSOR GALA SECURITY."),
   I(239, 243, 'DECLINING IS A BREACH. PENALTY $50,000. OVER LIMIT — DUE NOW. UNPAID AMOUNTS DUE TRIGGER DEFAULT.', action='Oliver taps DECLINE SHIFT on his own band (same gala). He hovers over CONFIRM, then cancels.'),
   D(243.2, 246.1, 'OLIVER', 'So saying no costs more than saying yes.'),
   D(246.3, 249.8, 'VICTORIA', "That's the design. Can't refuse. Can't pay it off."),
   D(250, 252.5, 'OLIVER', 'Then nobody escapes.'),
   D(252.7, 255, 'VICTORIA', 'Not by paying.'),
   D(255.5, 258.5, 'OLIVER', "Go to the show. I'll cover the gala.", action="He looks at Pip's drawing."),
   D(259, 261.5, 'VICTORIA', "They'll bill you."),
   D(261.7, 265, 'OLIVER', "Someone keeps paying my bills. Let's see who.", action='She hesitates, then goes.'),
  ]),
 dict(id='S07', t0=265, t1=310, location='Bank archive basement', time='Night',
  beat='Bank archives reveal failing hero portfolio and transfer clause',
  want='Find out who moved the debt and who pays it.', obstacle='Security, and his own chime.',
  turn='Proof: 41 non-performing hero loans reclassified, moved to STAFF 0417, kept current to stay pledgeable. Signed "L." The 41 original borrowers were marked settled, their powers lapsed, and nobody told them why.',
  setup=['Archive access logged to Ledger', 'Photos of the evidence', '41 original borrowers: MARKED SETTLED — NOT INFORMED'],
  payoff=['Page 212 tapped 08:14 (S02)', 'Clause 7.4 (OP006)', 'PAID — INTERNAL (S03–S06)', 'Janitor keys / invisibility', 'Chime motif gives him away'],
  claim='Banks pledge loans as collateral to borrow; a loan has to look performing to be eligible.', refs=['C24', 'C09'],
  end_state='Oliver has the evidence; Ledger knows he has it.',
  events=[
   A(265, 272, 'Oliver pushes his cleaning cart into the basement, a ring of forty keys at his belt. JUNE holds the stairwell door.'),
   D(266, 269, 'JUNE', 'Ten minutes. Then I start singing loudly.'),
   A(272, 280, 'Archive aisles. Drawer PORTFOLIO H-9. Folder: 41 HERO LOANS — NON-PERFORMING in red, crossed out; a green stamp: RECLASSIFIED: PERFORMING.'),
   I(280, 284, 'ORIGINAL BORROWERS (41): MARKED SETTLED — BALANCE $0 — POWERS LAPSED — BORROWER NOT INFORMED', action='A clipped list of 41 hero names and faded license photos. Oliver recognizes a few from old posters.'),
   I(284, 287, 'CONSOLIDATED → TRANSFERRED UNDER CLAUSE 7.4 → DESIGNATED OBLIGOR: STAFF 0417 | STAFF RECORDS ACKNOWLEDGMENT — PAGE 212 — TAPPED 08:14', action="Oliver's jaw tightens."),
   I(287, 293, 'ELIGIBLE AS COLLATERAL FOR CENTRAL FUNDING. KEEP CURRENT VIA INTERNAL SERVICING ACCOUNT. — L.', action='He photographs every page with his phone.'),
   D(293.5, 296, 'OLIVER', "I wasn't unlucky. I was chosen.", action='Whispering.'),
   A(296, 300, 'Footsteps. To reshelve fast he lifts the whole stack with gravity, and the band CHIMES, echoing through the silent archive.', audio='Chime, loud in silence.'),
   A(300, 304, 'A flashlight beam swings toward the sound. The papers slot into the drawer; Oliver ducks behind his cart.'),
   A(304, 308, "Upstairs, June bursts into loud, off-key singing. Security turns toward her; Oliver slips out.", audio='June singing (wordless, off-key).'),
   I(308, 310, 'ACCESS — ARCHIVE B — STAFF 0417', action="Ledger's office screen pings. Ledger sees it."),
  ]),
 dict(id='S08', t0=310, t1=365, location='Executive office / lobby', time='Morning',
  beat='Ledger reveals funding dependence; default would freeze critical city services',
  want='Oliver: make Ledger admit it. Ledger: keep Oliver smiling for eleven days.',
  obstacle='A disorderly default would hurt the city, not just Ledger.',
  turn='Oliver learns he is the bank\'s pledged collateral, and a rumor starts a social-media run.',
  setup=['Funding stops by noon if it defaults', 'Transit authority deposits far above protected limit; 9,000 paychecks', '#IsHaldenCrownBroke run', 'Run drains the internal servicing account'],
  payoff=['Eleven days / "the first" (S05)', 'Cuff habit', 'Archive alarm (S07)'],
  claim='Concentrated exposure magnifies loss; liquidity can vanish fast, and social media accelerates runs. Small insured accounts are protected; large business deposits above the limit are at risk.', refs=['C11', 'C16', 'C22', 'C23', 'C42'],
  end_state='Oliver is the bridge holding up the city, and the bridge is starting to shake.',
  events=[
   A(310, 316, 'Vast glass office, city vista. Ledger in a restrained low angle. Oliver small in a big chair; his mop cart parked outside the door.'),
   D(316.5, 320, 'LEDGER', 'Sit. You found the file. Good. Saves time.'),
   D(320.5, 324, 'OLIVER', "Forty-one heroes' bad loans. With my name on them."),
   D(324.5, 331, 'LEDGER', "On paper, you're my best borrower. Never late. Your loan is pledged to the people who lend to us."),
   D(331.5, 335, 'LEDGER', "Every morning they check it. Every morning, it's current."),
   D(335.3, 336.8, 'OLIVER', 'Because you pay it.'),
   D(337, 342.5, 'LEDGER', 'Because I keep it alive. If it defaults, our funding stops by noon.'),
   D(342.5, 352, 'LEDGER', 'The transit authority banks here. Far above any protected limit. Nine thousand paychecks. Small savers would be fine. The city would not.', action='At the window: trains, lights, the viaduct.'),
   D(352.3, 355, 'OLIVER', 'And on the first, when the interest lands?'),
   A(355, 356, 'Ledger straightens his cuff.'),
   D(356, 360.5, 'LEDGER', "Then you'll be grateful someone pays it. Keep smiling for the cameras."),
   A(360.5, 365, 'Oliver walks out through the lobby. Phones buzz around him. Screens: #IsHaldenCrownBroke trending, a shaky clip of the archive alarm captioned TRILLION-DOLLAR JANITOR SNEAKS INTO VAULT?. A few people start queuing at the ATMs. Through the glass wall behind him, a dashboard in Ledger\'s office: WITHDRAWALS TODAY ↑ and INTERNAL SERVICING ACCOUNT ↓.', audio='Phones buzzing in overlap.'),
  ]),
 dict(id='S09', t0=365, t1=410, location='Rail viaduct (the OP001 location)', time='Afternoon',
  beat='Another transit emergency; Oliver and ordinary workers coordinate evacuation',
  want='Get every passenger off without triggering default.', obstacle='Funding review suspends train power; the rear car slides toward the broken section with two people still inside.',
  turn='He confirms a charge too big for anyone to hide. The internal payment is declined; the default clock starts.',
  setup=['DEFAULT IN 72:00:00', 'PAID — INTERNAL: DECLINED'],
  payoff=['Viaduct broken section (OP001)', 'Heavier objects lag', 'June counting', 'Funding stops (S08)', 'Run drains the internal servicing account (S08)', 'Ordinary effort vs power (OP004)'],
  claim='Without funding, contracts the bank finances stop: liquidity risk reaching the real economy (fictional mechanism: power licenses).', refs=['C22', 'C23'],
  end_state='Everyone is safe. The problem is now public and can no longer be hidden.',
  events=[
   A(365, 371, 'The viaduct. A train display: POWER LICENSE SUSPENDED — FUNDING REVIEW. The train stalls; its lights die. The rear car, on a slope, begins creeping toward the broken section, still taped off since the opening.', audio='Power-down, creaking couplings.'),
   D(371.5, 374, 'NELL', "Power's cut. Brakes are on reserve!", action='On the walkway with Oliver, June and track crew in vests.'),
   D(375.3, 380, 'OLIVER', 'Manual doors. Everyone walks. Nobody runs. June, count them.'),
   A(380, 387, 'Workers crank the doors open. Passengers file along the walkway; June counts with a clicker.'),
   D(383, 385, 'JUNE', 'Thirty-nine… forty…'),
   I(387, 391, 'ESTIMATED USAGE FEE $2,100,000,000 — OVER LIMIT — DUE NOW. CONFIRM?', action="The rear car slides; the coupling groans. A kid with a backpack and an old man are still inside. Oliver raises his hand."),
   D(391.3, 392.8, 'OLIVER', 'Confirm.'),
   A(392.8, 399, "Oliver holds the car with gravity, arm shaking. The heavy car lags, then stops. The kid and the old man step out. Nell drops the manual chock."),
   D(396, 398.5, 'JUNE', "Forty-three. That's everyone."),
   I(399, 402, 'PAID — INTERNAL: DECLINED — INTERNAL SERVICING ACCOUNT: INSUFFICIENT FUNDS | DUE NOW $2,100,000,000 — DEFAULT IN 72:00:00', action='Oliver releases; the car settles on the chock. The timer starts.', audio='Chime, then a flat error tone.'),
   A(402, 406, "Ledger's office: the same alert. Beside it, his dashboard: INTERNAL SERVICING ACCOUNT $0.00, drained by the run (WITHDRAWALS TODAY ↑). His hand stops halfway to his cuff."),
   A(406, 406.6, 'Viaduct. VICTORIA lands beside an exhausted Oliver, late from across town.'),
   D(406.6, 407.6, 'VICTORIA', 'You confirmed.'),
   D(407.8, 410, 'OLIVER', "Now it's out in the open."),
  ]),
 dict(id='S10', t0=410, t1=465, location='Fictional independent Resolution Board (abstract room) / city intercuts', time='Next day',
  beat='Oliver brings evidence to independent overseer; bank negotiations while city stabilizes',
  want='An orderly unwind before the clock hits zero.', obstacle='Ledger, and the owners\' resistance to taking losses.',
  turn='The Board accepts the evidence. Owners will be heard but get no veto. Victoria asks to be written down too.',
  setup=['Write-down removes his power', 'Victoria requests restructure'],
  payoff=['Page 212 / memo / PAID — INTERNAL evidence (S07)', 'Fine print (S02 notice)', 'Cuff habit stops'],
  claim='Oliver\'s leverage is evidence before a (fictional) overseer, not a debtor\'s legal right. Owners\' equity absorbs losses first.', refs=['C21', 'C25', 'C45'],
  end_state='A supervised restructuring is set; the city is calming down.',
  events=[
   A(410, 416, "Plain white room, long table. Three Board members as calm silhouettes behind frosted glass. Oliver and Victoria on one side, Ledger on the other. On the table, printed from Oliver's phone: page 212, the memo, the PAID — INTERNAL log. Oliver's band: 70:12:08."),
   V(416.5, 422, 'CHAIR', 'You moved forty-one failed loans onto a janitor through a staff benefits form.'),
   D(422.3, 424.5, 'LEDGER', 'I kept a bank alive.'),
   V(424.8, 427, 'CHAIR', 'You kept a number alive.'),
   D(427, 438, 'OLIVER', "I'm not asking you to cancel it. If it just vanishes, the city goes with it. Unwind it in daylight. Owners take the first loss. Paychecks and trains stay protected."),
   D(438, 442, 'OLIVER', 'And every contract gets printed in a font people can read.'),
   A(442, 446, 'Intercut, city: transit screens read SUPERVISED OPERATIONS; trains move slowly again. The ATM queue thins under a screen: SMALL ACCOUNTS PROTECTED.'),
   V(446.3, 451, 'CHAIR', 'A write-down takes your balance with it. And your power.'),
   D(451.3, 452.5, 'OLIVER', 'I know.'),
   D(452.8, 455.5, 'VICTORIA', 'Write mine down too.', action='She taps REQUEST RESTRUCTURE on her band.'),
   D(455.8, 460, 'LEDGER', 'The owners will never accept those losses.'),
   V(460.2, 464, 'CHAIR', "The owners will be heard. They don't get a veto."),
   A(464, 465, 'Ledger reaches for his cuff and stops. His hands go still.'),
  ]),
 dict(id='S11', t0=465, t1=510, location='Bank boardroom / Oliver\'s apartment / school auditorium / city', time='Following weeks',
  beat='Restructuring approved in fictional setting; debt and power unwind, public safeguards shown',
  want='Let it go, all the way down.', obstacle='Losing the only power he has ever had; a mark on his record.',
  turn='At $0 he has no powers, and he is fine.',
  setup=['Band goes in the drawer beside the old notice'],
  payoff=['41 original borrowers (S07)', 'Power thresholds (WORLD_RULES)', "Pip's show (S06)", "Victoria's real wave vs polished wave", 'Plain-word contracts (S10)', 'Viaduct repaired', 'Elevator (S03): he takes the stairs'],
  claim='Restructuring has costs for everyone: owners\' equity written down first, the borrower\'s credit record noted.', refs=['C21', 'C25', 'C26', 'C28'],
  end_state='Oliver is an ordinary man again, by choice.',
  events=[
   A(465, 472, 'Screens: RESTRUCTURING PLAN — APPROVED UNDER SUPERVISION; SHAREHOLDER EQUITY: WRITTEN DOWN — FIRST LOSS; PORTFOLIO H-9: TRANSFER REVERSED — 41 BORROWERS NOTIFIED — LOANS RESTRUCTURED UNDER SUPERVISION. Across the city, a few former heroes from the S07 list open the same letter. Ledger hands his badge to two calm Board officers. His cuff stays crooked.'),
   A(472, 482, "Oliver's kitchen. His band counts the balance down. Below $1,000,000,000: GRAVITY OFF; the floating coffee cup drops and he catches it with both hands, surprised by its weight. Below $1,000,000: MAJOR STRENGTH OFF. Passing $100,000: FLIGHT, and for the first and only time he drifts up two centimetres, eyes wide, then settles. $10,000: SPEED OFF. $100: STRENGTH OFF. $0.00: NO ACTIVE POWERS.", audio='A soft descending tone per threshold; the chime gets quieter each time.'),
   I(482, 486, 'ACCOUNT: RESTRUCTURED — NOTED ON CREDIT FILE', action='Oliver nods, peels off the band and puts it in a drawer beside the folded FINAL NOTICE.'),
   A(486, 492, 'School auditorium. Victoria in ordinary clothes; her band reads MANDATORY SHIFTS: ENDED. On stage, Pip waves. Victoria waves back: not the polished public wave, a real one.'),
   A(492, 499, 'City: posters, YOUR CONTRACT, IN PLAIN WORDS, in a huge font. The viaduct section is repaired; trains run.'),
   V(492.5, 499, 'ANCHOR', "Halden Crown's owners take the first losses under supervision. Trains run. Small savers were never at risk."),
   D(499.5, 501, 'VICTORIA', 'How does it feel?', action='On the phone, split screen.'),
   D(501.5, 502.5, 'OLIVER', 'Heavy.', action='Carrying groceries up the stairs, sweating, smiling.'),
   A(502.5, 510, 'He climbs the stairs of his building. No elevator. Hold.'),
  ]),
 dict(id='S12', t0=510, t1=540, location='Bank lobby (OP004 framing)', time='Morning',
  beat='Oliver picks up fallen mop; Victoria holds door; quiet callback',
  want='An ordinary morning.', obstacle='None. That is the point.', turn='He picks up the mop by hand and smiles.',
  setup=[], payoff=['Mop drop (OP004/OP008)', '"Could you move?" (OP005)', 'Chime motif: absent', 'Victoria without flying', 'Cash'],
  claim='None on screen. End card disclaimer.', refs=[],
  end_state='Emotional and comedic closure.',
  events=[
   A(510, 516, 'Same framing as OP004. The same customer now carries the briefcase by hand. Oliver mops. No payment chime anywhere.', audio='Room tone only. The chime is absent.'),
   A(516, 522, 'His mop slips and falls with a clunk. He glances at it; nothing happens. He bends and picks it up by hand. A small smile.', audio='Mop clunk.'),
   A(522, 526, 'Victoria at the door in ordinary clothes, two coffees in hand. She holds the door open with her foot, walking, not flying.'),
   D(526.5, 528, 'VICTORIA', 'Coffee?'),
   D(528.3, 529.5, 'OLIVER', "I'll pay."),
   D(529.8, 531, 'VICTORIA', 'Cash?'),
   D(531.3, 532.5, 'OLIVER', 'Always.'),
   A(532.5, 537, 'He leans the mop on the bucket and walks out through the door she holds. The customer steps aside for him this time.'),
   I(537, 540, 'A fictional world inspired by real financial ideas. Not financial advice.', action='Cut to black. End card.'),
  ]),
]

def words(s): return len([w for w in re.split(r'\s+', s.replace('…', ' ').strip()) if re.search(r'[A-Za-z0-9]', w)])

# ---------------- validate ----------------
errors, warns = [], []
prev = 0
for sc in SCENES:
    if sc['t0'] != prev: errors.append(f"{sc['id']} starts {sc['t0']} != {prev}")
    prev = sc['t1']
    spoken = [e for e in sc['events'] if e['kind'] in ('dialogue', 'vo')]
    for e in sc['events']:
        if not (sc['t0'] <= e['t0'] < e['t1'] <= sc['t1']): errors.append(f"{sc['id']} event out of bounds {e['t0']}-{e['t1']}")
        if e.get('speaker') and e['speaker'] not in CHARACTERS: errors.append(f"unknown speaker {e['speaker']}")
    for a, b in zip(spoken, spoken[1:]):
        if b['t0'] < a['t1']: errors.append(f"{sc['id']} overlapping lines at {b['t0']}")
    for e in spoken:
        w = words(e['line']); r = w / (e['t1'] - e['t0'])
        if r > MAX_WPS: errors.append(f"{sc['id']} {e['speaker']} {r:.2f} w/s: {e['line']}")
if prev != 540: errors.append(f'total {prev} != 540')
total_words = sum(words(e['line']) for sc in SCENES for e in sc['events'] if e['kind'] in ('dialogue', 'vo'))
if errors:
    raise SystemExit('VALIDATION FAILED:\n' + '\n'.join(errors))

# ---------------- emit JSON ----------------
def ev_out(e):
    o = {'kind': e['kind'], 'start_s': e['t0'], 'end_s': e['t1'], 'tc_start': tc(e['t0']), 'tc_end': tc(e['t1']),
         'frame_start': math.floor(e['t0'] * FPS) + 1, 'frame_end': round(e['t1'] * FPS)}
    for k in ('speaker', 'line', 'text', 'action', 'audio', 'shot'):
        if e.get(k): o[k] = e[k]
    if e['kind'] in ('dialogue', 'vo'): o['words'] = words(e['line'])
    return o

out = {
    'title': 'DEBT — "The Trillion-Dollar Janitor"', 'gate': 'G03', 'status': 'DRAFT — awaiting owner approval',
    'version': 'v001', 'language': 'en', 'fps': FPS, 'animation': 'on 2s', 'duration_s': 540, 'total_frames': 540 * FPS,
    'spoken_words': total_words, 'spoken_word_budget': '900–1200 ceiling (SCREENPLAY_GUIDE)',
    'timing_note': 'Timings are pre-recording estimates. Verify with a recorded scratch read and adjust before animation lock.',
    'sources': ['story/BEAT_TIMELINE.json', 'story/STORY_BIBLE.md (+ owner revision 2026-12-13)', 'story/WORLD_RULES.md (+ owner revision)', 'opening/SHOT_LIST.json (S01 = OP001–OP008, 720 frames)', 'work/G01_FINANCE_RESEARCH.md (claim IDs)', 'work/DECISIONS_2026-12-13.md'],
    'characters': CHARACTERS,
    'scenes': [{
        'id': sc['id'], 'start_s': sc['t0'], 'end_s': sc['t1'], 'tc_start': tc(sc['t0']), 'tc_end': tc(sc['t1']),
        'frame_start': sc['t0'] * FPS + 1, 'frame_end': sc['t1'] * FPS, 'location': sc['location'], 'time_of_day': sc['time'],
        'beat': sc['beat'], 'want': sc['want'], 'obstacle': sc['obstacle'], 'turn': sc['turn'],
        'setup': sc['setup'], 'payoff': sc['payoff'],
        'financial_claim': {'text': sc['claim'], 'g01_refs': sc['refs']}, 'end_state': sc['end_state'],
        'spoken_words': sum(words(e['line']) for e in sc['events'] if e['kind'] in ('dialogue', 'vo')),
        'events': [ev_out(e) for e in sorted(sc['events'], key=lambda e: (e['t0'], e['kind'] != 'action'))],
    } for sc in SCENES],
}
(ROOT / 'story/SCRIPT_TIMED_EN.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')

# ---------------- emit readable screenplay ----------------
L = [f"# {out['title']}", '', f"**G03 screenplay, {out['status']}.** 9:00 at 24 fps (12,960 frames, animation on 2s). Spoken words: {total_words} (ceiling 900–1200). Timecodes MM:SS:FF.", '',
     '> Timings are estimates until a scratch read is recorded. Source of truth: `story/SCRIPT_TIMED_EN.json` (generated by `work/g03/build_script.py`).', '']
for sc, so in zip(SCENES, out['scenes']):
    L += [f"## {sc['id']} · {so['tc_start']}–{so['tc_end']} · {sc['location'].upper()} — {sc['time'].upper()}", '',
          f"*{sc['beat']}*", '',
          f"**Want:** {sc['want']}  ", f"**Obstacle:** {sc['obstacle']}  ", f"**Turn:** {sc['turn']}  ",
          f"**Financial idea:** {sc['claim']} {'(G01: ' + ', '.join(sc['refs']) + ')' if sc['refs'] else ''}  ",
          f"**End state:** {sc['end_state']}", '']
    for e in so['events']:
        t = f"`{e['tc_start']}`"
        sh = f" [{e['shot']}]" if e.get('shot') else ''
        if e['kind'] == 'action':
            L.append(f"{t}{sh} {e['action']}" + (f" *SFX: {e['audio']}*" if e.get('audio') else ''))
        elif e['kind'] == 'insert':
            L.append(f"{t}{sh} **ON SCREEN:** `{e['text']}`" + (f" {e['action']}" if e.get('action') else '') + (f" *SFX: {e['audio']}*" if e.get('audio') else ''))
        else:
            vo = ' (V.O.)' if e['kind'] == 'vo' else ''
            par = f" *({e['action']})*" if e.get('action') else ''
            L.append(f"{t}{sh} **{e['speaker']}{vo}:** {e['line']}{par}")
        L.append('')
    L += [f"*Setup:* {'; '.join(sc['setup']) or '-'}  ", f"*Payoff:* {'; '.join(sc['payoff']) or '-'}", '', '---', '']
(ROOT / 'story/SCREENPLAY_EN.md').write_text('\n'.join(L), encoding='utf-8', newline='\n')

print('OK scenes', len(SCENES), 'duration', prev, 's, spoken words', total_words)
for so in out['scenes']:
    sp = [e for e in so['events'] if 'words' in e]
    secs = sum(e['end_s'] - e['start_s'] for e in sp)
    print(f"  {so['id']} {so['tc_start']}-{so['tc_end']} words {so['spoken_words']:4d} speech {secs:5.1f}s / {so['end_s'] - so['start_s']}s")
