# Builds index.html from template.html (1:1 Althor Webflow markup) with the settlement-engine content.
# Classes, IX2 interactions and assets are untouched; only text, links and sections with fictional people change.
import re
from bs4 import BeautifulSoup, NavigableString
s = BeautifulSoup(open("template.html").read(), "html.parser")

for sid in ["reviews", "pricing", "team", "blog"]:            # fictional clients, prices, staff, posts
    s.find(id=sid).decompose()
for el in s.select("script[src*='validation-worker']"): el.decompose()
for el in s.find_all("script"):
    if el.string and ("__wf_review_snippet" in el.string or "validation-worker" in el.string): el.decompose()
for el in s.find_all("link", href=lambda x: x and x.startswith("https://cdn.prod.website-files.com")): el.decompose()

# hero: drop fake avatars and star rating, keep the layout line
r = s.select_one(".hero-rating")
r.select_one(".reviews-rating-avatars").decompose(); r.select_one(".reviews-rating-stars").decompose()

# footer: newsletter form, legal and social columns, template links
f = s.find("footer")
f.select_one(".footer-wordmark-wrapper").decompose()   # big "Althor" wordmark in the footer, removed on request
nl = f.select_one(".footer-newsletter"); h2 = nl.find("h2"); cls = h2.get("class") if h2 else ["heading-style-h3"]
nl.clear()
h = s.new_tag("h2", attrs={"class": cls}); h.string = "Four desks. One clock."; nl.append(h)
p_ = s.new_tag("p", attrs={"class": ["text-body-m"]}); p_.string = ("Althor is a settlement engine for tokenized stocks, deployed on Robinhood Chain mainnet. It is not audited. "
    "Nothing here is investment advice."); nl.append(p_)
for h in f.find_all("h2"):
    if h.get_text(strip=True) in ("Legal", "Socials"): h.parent.decompose()
for a in f.find_all("a"):
    if a.get_text(strip=True) in ("Style Guide", "Changelog", "Instructions", "Powered by Webflow", "Licenses", "Privacy Policy", "."):
        a.decompose()

T = {
 # nav / buttons
 "Home": "Home", "About": "Engine", "Case Studies": "Backtest", "Blog": "FAQ", "Contact": "Stocks",
 "Book a call": "See the desks", "How it works": "How it works",
 # hero
 "New": "Engine", "AI readiness audits are open": "Live on Robinhood Chain mainnet",
 "We put AI to work": "We settle stocks", "where it actually": "while the market", "pays off.": "sleeps.",
 "Strategy, automations, custom agents, and the support to keep them running, all from one team.":
   "Four settlement desks for tokenized US stocks on Robinhood Chain. Trade on the weekend, recall a loan without a buy-in, freeze instead of dumping, borrow without selling.",
 "Trusted by 100+ businesses": "Backtested on 671 weekends",
 "Strategy. Engineering. Adoption.": "Settled on the opening print.",
 "Pilots live in 4 weeks.": "Bad debt in the demo run: $0.",
 "Your data stays yours.": "Your shares never leave the chain.",
 # about
 "001/ About us": "001/ The engine", "We build the boring half.": "We build the after-hours half.",
 "The audit, the plumbing, the handover. Everything that decides whether a pilot turns into a system your team actually runs.":
   "NYSE trades 32.5 hours a week. Tokenized stocks trade all 168. The engine prices the hours in between and settles them against the real opening print.",
 "Since 2019": "Robinhood Chain + Elysium", "We stay past the demo.": "We price the closed hours.",
 "Senior people, start to finish.": "Then settle on the open.",
 "40+": "4", "Systems shipped": "Desks", "12": "25", "Industries served": "Tests passing",
 "What we do": "What it does", "Manual work → systems that run themselves": "Closed market → a price you can settle",
 "Who we build for": "Who it is for", "Ops teams": "Holders", "Revenue teams": "Short sellers", "Fintech": "Lenders",
 "E-commerce": "Borrowers", "SaaS": "Liquidators", "Logistics": "Reporters", "+6": "+1",
 "68%": "1.58%", "Average": "NVDA",
 "Manual workload removed in the first year.": "Average gap between Friday's close and Monday's open, over 111 weekends.",
 "Before": "No margin", "40 hrs / week": "1.58 % uncovered", "After": "Alpha 100 %", "13 hrs / week": "0.04 % uncovered",
 "30+": "6", "Platforms": "Tickers",
 "The models we build on, and the apps and databases we wire them into.":
   "NVDA, TSLA, AAPL, AMZN, META and MSFT, two years of Yahoo Finance daily data.",
 # desks
 "002/ Our Services": "002/ The desks", "Everything you need.": "Four desks, one clock.",
 "Strategy, automation, custom builds, and the team to run them, all in one place.":
   "Each desk handles one thing that breaks when the exchange is closed.",
 "Workflow automations": "Weekend Swap",
 "We map the repetitive work, then build it away — the handoffs, the copy-paste, the chasing.":
   "Sell a share on Saturday at the perp mark. Both sides lock correction margin, and Monday's opening print settles the gap.",
 "Lead capture and routing": "Priced at the perp mark", "Document and data entry": "Correction margin, 8 % collar",
 "Internal handoffs": "Bonded opening-print report", "Reporting and alerts": "30-minute challenge window",
 "Data and integrations": "Recall Relay",
 "We get your data AI-ready and wired into the tools you already use, so nothing is re-typed.":
   "When a lender recalls, an auction moves the loan to a standby lender. The short stays open, nobody is bought in.",
 "Source audit and clean-up": "Recall without a buy-in", "Model and app connections": "Rate auction to the next close",
 "Permissions and access": "Bids capped at 7 %", "Sync monitoring": "Handover in one transaction",
 "Business consulting": "Freeze Lending",
 "We find where AI creates real value and map the plan, including the parts worth skipping.":
   "When health drops while NYSE is closed, the loan freezes and a perp hedge opens. Collateral is sold after the open, not at 2 a.m.",
 "AI readiness audit": "Freeze, not dump", "Opportunity sizing": "Short perp hedge on Elysium",
 "Build, buy, or skip calls": "Dutch auction at open + 15 min", "90-day roadmap": "Floor at mark − 1 %",
 "Custom AI builds": "Lien Margin",
 "When nothing off the shelf fits we build it, and hand it over documented, not as a demo.":
   "Lock shares in LienBox on Robinhood Chain and trade on Elysium against the credit, without selling a share.",
 "Agents and assistants": "Shares never leave", "Internal tools": "Bonded relayer, 1-hour dispute",
 "Model fine-tuning": "25 % haircut", "Evaluation and guardrails": "Seize claims for liquidators",
 # process
 "003/ Our Process": "004/ One weekend", "From call to live.": "From close to open.",
 "A simple, proven path from your first call to a team that runs on AI — in weeks, not quarters.":
   "What happens to a trade between Friday's close and Monday's opening print.",
 "Weeks 1–2": "Friday, 4 p.m.", "Find the friction": "Price on the mark",
 "We map your workflows, find where the time goes, and rank the fixes by what they pay back.":
   "The exchange closes. The perp mark becomes the reference price, and every desk quotes against it.",
 "Weeks 3–6": "The weekend", "Build & integrate": "Lock the margin",
 "We build the automations and wire them into the tools you already use, tested until they run.":
   "Both sides post correction margin sized to the gap the backtest says to expect. Nothing is sold into a thin market.",
 "Ongoing": "Monday, 9:30 a.m.", "Hand over & scale": "Settle on the print",
 "We train your team, document the playbooks, and stay on hand to refine as you grow.":
   "A bonded reporter posts the opening print, anyone can challenge it for 30 minutes, then each desk settles the difference.",
 # backtest
 "004/ Case Studies": "005/ Backtest", "Real business results.": "Two years of weekends.",
 "A look at how we’ve helped companies cut the busywork and ship measurable results in weeks.":
   "Friday close against Monday open for each ticker. The 8 % collar is what one side's correction margin covers.",
 "Cartora": "NVDA", "Tickets reduced": "Mean weekend gap", "60%": "1.58 %", "Inventory accuracy": "95th percentile",
 "99.8%": "4.43 %", "First response time": "Worst gap · Jan 27, 2025", "Under 30s": "−12.49 %", "Cost per ticket": "Past the collar", "−44%": "1 of 111",
 "Brightlane": "TSLA", "Services": "112 weekends", "Weekly Hours Saved": "Mean weekend gap", "20h": "1.89 %",
 "Data Entry Errors": "95th percentile", "−94%": "6.54 %", "Reconciliation": "Worst gap · Dec 7, 2026", "−97%": "−9.70 %",
 "Proposal Turnaround": "Past the collar", "2 Days": "2 of 112",
 "Kitebase": "AMZN", "Hours Saved Weekly": "Mean weekend gap", "14h": "1.10 %", "Faster Deal Closing": "95th percentile",
 "38%": "3.68 %", "Lead response time": "Worst gap · May 12, 2025", "−90%": "+9.14 %", "Leads Auto-Routed": "Past the collar", "100%": "1 of 112",
 # why
 "005/ Why Us": "007/ Why a desk", "AI Partner, Done Right.": "Why not wait for Monday.",
 "The difference between a quick fix and a system that lasts.": "What a closed market does to each way of holding a stock.",
 "Freelance": "Wait for Monday", "One person, limited capacity": "Shares stuck all weekend",
 "Narrow skill set, gaps in others": "News lands, you can't act", "Slows down when they get busy": "The gap hits all at once",
 "Little process or documentation": "A recall forces a buy-in", "Gone the moment it ships": "Liquidated into a thin open",
 "Other Agencies": "Perp only", "Generic, pre-built solutions": "Exposure, not the share",
 "Slow, bloated onboarding": "Funding paid while you hold", "Junior team does the real work": "Nothing delivered at settlement",
 "Locked into their tools": "Separate margin, separate venue", "Handover, then radio silence": "Liquidated at 2 a.m.",
 "Working with Us": "Althor desks", "Senior team across the full AI stack": "The share is delivered on Saturday",
 "Custom-built around your data": "Settled on the real opening print", "2–4 week pilots with clear metrics": "A recall moves the loan, not the short",
 "Fully documented, owned by you": "Freeze and hedge, sell after the open", "Ongoing optimization and support": "Borrow without selling",
 # metrics labels
 "Average first-year ROI": "Weekends tested per ticker", "Hours saved per month": "Collar per side",
 "Less manual work across teams": "Bid cap in a recall auction", "Client retention rate": "Haircut on locked shares",
 # faq
 "009/ FAQs": "008/ FAQ", "Need answers?": "Before you trade.", "Everything you need to know before we talk.": "How the desks behave, in plain words.",
 "01/ What does Althor actually do?": "01/ What does Althor actually do?",
 "We’re a full-service AI agency. We find where AI creates value, build the automations, agents, and tools to capture it, then train your team to run them.":
   "Four smart contracts that settle tokenized US stocks while NYSE is closed: Weekend Swap, Recall Relay, Freeze Lending and Lien Margin.",
 "02/ How do I get started?": "02/ Is it live?",
 "Book a free 30-minute discovery call. We’ll map a first opportunity and outline a clear next step.":
   "Yes, for Tesla. All four desks are deployed on Robinhood Chain mainnet with the official TSLA token and USDG. Hedges and perp positions run in on-chain vaults on Robinhood Chain, priced every 8 minutes from live Hyperliquid marks. A keeper posts prices and the opening print. Not audited.",
 "03/ How long until we see results?": "03/ Where does the price come from on a weekend?",
 "Most pilots are live and measurable within 2–4 weeks. We scope the first quick win before any long-term work.":
   "From the perp mark while the market is closed. At the open, a bonded reporter posts the real opening print and that price settles every desk.",
 "04/ What if a pilot doesn’t work out?": "04/ What if Monday gaps past the margin?",
 "We define success metrics upfront. If a pilot doesn’t hit them, we say so and stop — you’re never paying to keep a dead project alive.":
   "Correction margin covers gaps up to the 8 % collar. In the backtest, 4 of 671 ticker-weekends went past it.",
 "05/ Do we need technical staff on our side?": "05/ Do my shares leave Robinhood Chain?",
 "No. We handle the technical work and train whoever you assign as the internal owner.":
   "No. With Lien Margin they stay locked in LienBox, and only a liquidator's seize claim can move them after the dispute window.",
 "06/ Who owns the systems and data?": "06/ What happens to my short when the lender recalls?",
 "You do. Everything we build, plus the documentation, is yours to keep and run.":
   "Recall Relay auctions the loan to a standby lender until the next session close. The new rate applies and your short stays open.",
 "07/ What tools and models do you work with?": "07/ Who can challenge a reported price?",
 "Whatever fits the job — we’re model- and tool-agnostic and integrate with the stack you already use.":
   "Anyone, by posting the same bond in ChallengeInbox during the window. If the challenge holds, the challenger takes both bonds.",
 # cta / footer
 "Get in touch": "See the desks", "Navigation": "Navigation", "©2026 Althor.": "©2026 Althor. Not audited.",
}
for node in list(s.find_all(string=True)):
    if isinstance(node, NavigableString) and node.parent.name not in ("script", "style"):
        k = node.strip()
        if k in T and T[k] != k: node.replace_with(node.replace(k, T[k]))

# metric wheels: (final value, symbol)
for card, (n, sym) in zip(s.select("#metrics .metric-card"), [(112, ""), (8, "%"), (7, "%"), (25, "%")]):
    w = card.select_one(".metric-wheel"); w.clear()
    vals = [round(n * i / 9) for i in range(10)]
    for i, v in enumerate(vals):
        w.append(str(v))
        if i < 9: w.append(s.new_tag("br"))
    card.select_one(".metric-symbol").string = sym

# logo strip: tickers as type instead of fictional brands
tick = ["NVDA", "TSLA", "AAPL", "AMZN", "META", "MSFT", "USDG", "HYPE"]
for item, t in zip(s.select("#logos .logo-item"), tick):
    for img in item.select("img.logo-item-image"):
        d = s.new_tag("div", attrs={"class": "logo-ticker"}); d.string = t; img.replace_with(d)

# backtest card tags (template tags collide with the chip strings above)
for card, tag in zip(s.select("#case-studies .case-card-info"), ["111 weekends", "112 weekends", "112 weekends"]):
    card.select_one(".text-label-s").string = tag



import json, copy
import json, copy
# ---- demo videos, one per desk (rendered by demo-src/film.mjs from engine/data/demo.json)
sv = s.find(id="services")
dsec = s.new_tag("section", attrs={"id": "demos", "class": "section"})
dc = s.new_tag("div", attrs={"class": "container"}); dsec.append(dc)
dh = copy.copy(s.find(id="case-studies").select_one(".section-head")); dc.append(dh)
dh.select_one(".section-badge").string = "003/ Demos"
dh.select_one(".section-head-title").string = "Watch each desk run."
for el in dh.select(".section-head-text-under, .section-head-aside"):
    el.string = "Every step of a full cycle, from the closed market to settlement, with the numbers from the engine's demo run."
for a_ in dh.select("a"): a_.decompose()
panel = s.new_tag("div", attrs={"class": "about-bento demo-bento"}); dc.append(panel)
tabs = s.new_tag("div", attrs={"class": "demo-tabs", "role": "tablist", "aria-label": "Desk demos"}); panel.append(tabs)
DEMOS = [("weekend", "Weekend Swap", "Sell on Saturday, settle on Monday's open"), ("recall", "Recall Relay", "A recall moves the loan, not the short"),
         ("freeze", "Freeze Lending", "Freeze and hedge at 2 a.m., sell after the open"), ("lien", "Lien Margin", "Borrow against shares without selling")]
for i, (k, name, line) in enumerate(DEMOS):
    b = s.new_tag("button", attrs={"type": "button", "role": "tab", "class": "demo-tab", "data-demo": k, "aria-selected": "true" if i == 0 else "false"})
    n = s.new_tag("span", attrs={"class": "demo-tab-n"}); n.string = f"/0{i+1}"; b.append(n)
    t = s.new_tag("span", attrs={"class": "heading-style-h5"}); t.string = name; b.append(t)
    l = s.new_tag("span", attrs={"class": "text-label-s"}); l.string = line; b.append(l)
    tabs.append(b)
vw = s.new_tag("div", attrs={"class": "demo-video"}); panel.append(vw)
vid = s.new_tag("video", attrs={"id": "demoVideo", "src": "/assets/demo/weekend.mp4", "poster": "/assets/demo/weekend.jpg", "muted": "", "autoplay": "", "loop": "", "playsinline": "", "preload": "metadata", "width": "1280", "height": "720", "aria-label": "Weekend Swap demo"})
vw.append(vid)
js = s.new_tag("script"); js.string = """
(function(){var v=document.getElementById('demoVideo'),t=document.querySelectorAll('.demo-tab');
t.forEach(function(b){b.addEventListener('click',function(){t.forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false')});
var k=b.getAttribute('data-demo');v.poster='/assets/demo/'+k+'.jpg';v.src='/assets/demo/'+k+'.mp4';v.setAttribute('aria-label',b.querySelector('.heading-style-h5').textContent+' demo');v.play().catch(function(){});});});
if('IntersectionObserver' in window){new IntersectionObserver(function(e){e.forEach(function(x){if(x.isIntersecting)v.play().catch(function(){});else v.pause();});},{threshold:.25}).observe(v);}
if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){v.removeAttribute('autoplay');v.pause();v.controls=true;}})();"""
dc.append(js)
sv.insert_after(dsec)

# ---- stocks + mainnet section (inserted after the backtest)
import json, copy
M = json.load(open("../engine/data/mainnet.json"))
EXP = "https://robinhoodchain.blockscout.com"
rows = [l.rstrip("\n").split("\t") for l in open("assets/stocks/list.tsv")]
cs = s.find(id="case-studies")
sec = s.new_tag("section", attrs={"id": "stocks", "class": "section"})
cont = s.new_tag("div", attrs={"class": "container"}); sec.append(cont)
head = copy.copy(cs.select_one(".section-head")); cont.append(head)
head.select_one(".section-badge").string = "006/ Stocks"
head.select_one(".section-head-title").string = "Which stocks it covers."
for el in head.select(".section-head-text-under, .section-head-aside"):
    el.string = "US stocks and ETFs only. Any official Robinhood stock token qualifies, and Robinhood Chain mainnet carries more than 100 of them. Tesla runs on mainnet first."
bento = s.new_tag("div", attrs={"class": "about-bento stocks-bento"}); cont.append(bento)
grid = s.new_tag("div", attrs={"class": "stock-grid"}); bento.append(grid)
for t, n, a in rows:
    tile = s.new_tag("a", attrs={"class": "stock-tile" + (" is-live" if t == "TSLA" else ""), "href": f"{EXP}/token/{a}", "target": "_blank", "rel": "noopener", "title": f"{n} on Robinhood Chain"})
    ic = s.new_tag("span", attrs={"class": "stock-logo" + (" is-dark" if t in ("QQQ",) else "")}); im = s.new_tag("img", attrs={"src": f"/assets/stocks/{t}.png", "alt": "", "width": "40", "height": "40", "loading": "lazy"}); ic.append(im); tile.append(ic)
    b = s.new_tag("div", attrs={"class": "heading-style-h5"}); b.string = t; tile.append(b)
    sm = s.new_tag("div", attrs={"class": "text-label-s"}); sm.string = "Desks live" if t == "TSLA" else n; tile.append(sm)
    grid.append(tile)
more = s.new_tag("a", attrs={"class": "stock-tile is-more", "href": f"{EXP}/address/0x4783C67b63dE2B358Ac5951a7D41F47A38F3C046", "target": "_blank", "rel": "noopener"})
ic = s.new_tag("span", attrs={"class": "stock-logo"}); ic.string = "100+"; more.append(ic)
b = s.new_tag("div", attrs={"class": "heading-style-h5"}); b.string = "And more"; more.append(b)
sm = s.new_tag("div", attrs={"class": "text-label-s"}); sm.string = "Every official token"; more.append(sm)
grid.append(more)
side = s.new_tag("div", attrs={"class": "stock-side"}); bento.append(side)
def card(title, items=None, paras=None):
    c = s.new_tag("div", attrs={"class": "about-card"}); g = s.new_tag("div", attrs={"class": "about-card-group"}); c.append(g)
    l = s.new_tag("div", attrs={"class": "text-label-s"}); l.string = title; g.append(l)
    for p_ in paras or []:
        e = s.new_tag("p", attrs={"class": "text-body-m"}); e.string = p_; g.append(e)
    if items:
        ul = s.new_tag("div", attrs={"class": "stock-links"}); g.append(ul)
        for label, addr in items:
            a_ = s.new_tag("a", attrs={"href": f"{EXP}/address/{addr}", "target": "_blank", "rel": "noopener"})
            x = s.new_tag("span"); x.string = label; a_.append(x)
            y = s.new_tag("span", attrs={"class": "stock-addr"}); y.string = addr[:6] + "…" + addr[-4:]; a_.append(y)
            ul.append(a_)
    side.append(c)
A = M["addr"]
card("Live on mainnet · TSLA", [("Weekend Swap", A["WeekendSwap"]), ("Recall Relay", A["RecallRelay"]), ("Freeze Lending", A["FreezeLending"]),
     ("Lien Margin", A["MarginEngine"]), ("LienBox", A["LienBox"]), ("Opening print oracle", A["OpeningPrintOracle"]), ("NYSE calendar", A["NyseCalendar"]), ("Deployer", M["deployer"])],
     ["14 contracts on Robinhood Chain (4663), wired to the official TSLA token and USDG. Perp legs are on-chain vaults priced by live Hyperliquid marks (xyz:TSLA, HYPE); a keeper posts marks every 8 minutes and the opening print each session. Not audited."])
card("What about crypto?", paras=["Not as the asset. Crypto trades every hour of every day, so there is no closed market and no Monday gap to settle.",
     "It still has a role: loans and margin are paid in USDG, and Lien Margin trades crypto perps against locked shares."])
cs.insert_after(sec)


# ---- CA chip in the top bar ("Coming soon" until the owner saves the CA in /studio) + burns section, both filled by /assets/ca.js
acts = s.select_one(".navbar-actions")
chip = BeautifulSoup('<div class="ca soon" id="caChip" title="Contract address"><span class="ca-k">CA</span><span class="ca-addr">Coming soon</span>'
  '<button type="button" class="ca-copy" hidden aria-label="Copy the contract address"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>'
  '<a class="ca-buy" hidden target="_blank" rel="noopener">Buy</a></div>', "html.parser")
acts.insert(0, chip)
# socials: GitHub live; X stays a dimmed "soon" mark until X_URL is set
X_URL = ""   # e.g. "https://x.com/althorhq"
GH = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.05-.71.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.39-5.25 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5Z"/></svg>'
XI = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M18.24 2.25h3.31l-7.23 8.26 8.5 11.24h-6.66l-5.21-6.82-5.97 6.82H1.67l7.73-8.84L1.25 2.25h6.83l4.71 6.23 5.45-6.23Zm-1.16 17.52h1.83L7.08 4.13H5.12l11.96 15.64Z"/></svg>'
xpart = (f'<a class="soc-a" href="{X_URL}" target="_blank" rel="noopener" aria-label="Althor on X">{XI}</a>' if X_URL
         else f'<span class="soc-a soon" title="X coming soon" aria-label="X coming soon">{XI}</span>')
soc = BeautifulSoup(f'<div class="soc"><a class="soc-a" href="https://github.com/althorhq" target="_blank" rel="noopener" aria-label="Althor on GitHub">{GH}</a>{xpart}</div>', "html.parser")
acts.insert(0, soc)
burn = BeautifulSoup('<section class="section" id="burns" hidden><div class="container"><div class="burns-head"><div><div class="section-badge">Burned</div><h2 class="heading-style-h2" style="margin-top:1rem">Burned, on chain.</h2></div>'
  '<div class="burns-stats"><div><div class="heading-style-h2" id="bnTotal">0</div><div class="text-label-s">tokens burned</div></div>'
  '<div><div class="heading-style-h2" id="bnPct">0%</div><div class="text-label-s">of supply</div></div></div></div><ul class="bn-list" id="bnList"></ul></div></section>', "html.parser")
s.find(id="stocks").insert_after(burn)
cajs = s.new_tag("script", attrs={"src": "/assets/ca.js", "defer": ""}); s.body.append(cajs)

# (see the end of the file for the header menu and in-page link fixes)
# links: pages that do not exist -> anchors
M = {"/": "#header", "/#header": "#header", "/about": "#about", "/case-studies": "#case-studies", "/blog": "#faqs", "/contact": "#services"}
for a in s.find_all("a", href=True):
    h = a["href"]
    if h in M: a["href"] = M[h]
    elif h.startswith("/case-study/"): a["href"] = "#case-studies"
    elif h.startswith("/"): a["href"] = "#header"
for a in s.select("a.hero-badge"): a["href"] = "#stocks"
for a in s.find_all("a"):
    if a.get_text(" ", strip=True) == "Stocks": a["href"] = "#stocks"
for a in s.find_all("a"):
    if a.get_text(" ", strip=True).startswith("How it works"): a["href"] = "#process"

# person portrait in the about card -> a scene from the same art set (no fictional staff)
pi = s.select_one(".about-portrait-image"); led = s.find("img", src=lambda x: x and "case-ledgera" in x)
src_led = led["src"] if led else None
if src_led is None:
    import glob; src_led = "/" + glob.glob("_cdn/**/*case-ledgera.avif", recursive=True)[0]
pi["src"] = src_led; pi.attrs.pop("srcset", None); pi.attrs.pop("sizes", None); pi["alt"] = "Marble statues on a terrace above the clouds"
ALT = {"Cartora": "NVDA backtest", "Brightlane": "TSLA backtest", "Kitebase": "AMZN backtest"}
for i in s.find_all("img", alt=True):
    if i["alt"] in ALT: i["alt"] = ALT[i["alt"]]


# own renders replace the template's pictures (brand/site-renders -> assets/img, see brand/site-renders/render.sh)
IMG = {"hero-athena": "hero", "service-workflow-automations": "svc-weekend", "service-data-integrations": "svc-recall",
       "service-business-consulting": "svc-freeze", "service-custom-ai-builds": "svc-lien",
       "case-cartora": "case-nvda", "case-brightlane": "case-tsla", "case-kitebase": "case-amzn", "case-ledgera": "about"}
import os
for img in s.find_all("img", src=True):
    for k, v in IMG.items():
        if k in img["src"] and os.path.exists(f"assets/img/{v}.webp"):
            img["src"] = f"/assets/img/{v}.webp"; img.attrs.pop("srcset", None); img.attrs.pop("sizes", None)

# brand: rendered gold Athena coin replaces the template logo and icons
for img in s.find_all("img", src=lambda x: x and "althor-logo" in x):
    img["src"] = "/assets/brand/althor-coin-128.png"; img.attrs.pop("srcset", None); img["alt"] = "Althor coin"
for ln in s.find_all("link", href=lambda x: x and "althor-webclip" in x):
    sz = ln.get("sizes", "")
    ln["href"] = "/assets/brand/" + ("althor-coin-32.png" if sz == "32x32" else "althor-coin-64.png" if sz == "48x48" else "althor-coin-512.png")

# ---- header menu: Engine, Demos, Stocks, FAQ (footer keeps Home/Engine/Backtest/FAQ/Stocks)
hm = s.select("#navbar-menu a.nav-link")
for a_, (txt, href) in zip(hm, [("Engine", "#about"), ("Demos", "#demos"), ("Stocks", "#stocks"), ("FAQ", "#faqs")]):
    for d in a_.find_all(string=True):
        if d.strip(): d.replace_with(txt)
    a_["href"] = href
    if "w--current" in a_.get("class", []): a_["class"].remove("w--current")
# ---- backtest cards open the real data instead of linking to themselves
for a_ in s.select("#case-studies a[href]"):
    a_["href"] = "https://github.com/althorhq/althor/blob/main/engine/data/backtest.json"; a_["target"] = "_blank"; a_["rel"] = "noopener"
# ---- in-page links close the mobile menu and scroll (the template's interaction expects page links and swallows anchors)
fix = s.new_tag("script"); fix.string = """
(function(){var menu=document.getElementById('navbar-menu'),btn=document.querySelector('.navbar-menu-button');
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var id=a.getAttribute('href').slice(1),t=id&&document.getElementById(id);if(!t)return;
e.preventDefault();e.stopImmediatePropagation();if(menu&&menu.classList.contains('is-open')&&btn)btn.click();
setTimeout(function(){var y=t.getBoundingClientRect().top+window.pageYOffset-(id==='header'?0:70);window.scrollTo({top:y,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});history.replaceState(null,'','#'+id);},menu&&menu.classList.contains('is-open')?250:0);},true);
var kill=function(){document.querySelectorAll('.w-webflow-badge').forEach(function(b){b.remove();});};kill();setTimeout(kill,1500);setTimeout(kill,4000);})();"""
s.body.append(fix)

# head
s.title.string = "Althor — settlement desks for tokenized stocks"
for m in s.find_all("meta"):
    if m.get("name") == "description" or m.get("property") in ("og:description", "twitter:description"):
        m["content"] = "Four settlement desks for tokenized US stocks on Robinhood Chain: weekend trades, loan recalls, frozen liquidations and lien margin, settled on the opening print."
    if m.get("property") in ("og:title", "twitter:title") or m.get("name") in ("twitter:title",): m["content"] = "Althor — settlement desks for tokenized stocks"
    if m.get("name") == "twitter:description": m["content"] = "Four settlement desks for tokenized US stocks on Robinhood Chain, settled on the opening print."
style = s.new_tag("style"); style.string = (
  ".logo-ticker{font-family:inherit;font-weight:600;font-size:1.35rem;letter-spacing:.04em;color:#8a8a8a;line-height:1;"
  "display:flex;align-items:center;justify-content:center;height:100%;width:100%}"
  ".w-webflow-badge{display:none!important}"
  ".soc{display:flex;gap:.35rem}"
  ".soc-a{display:grid;place-items:center;width:2.6rem;height:2.6rem;border-radius:50%;border:1px dashed var(--_theme-colors---border--default);background:var(--_theme-colors---surface--base);color:#0a0a0a;transition:color .2s,border-color .2s}"
  "a.soc-a:hover{color:#ff3700;border-color:#ff3700}"
  "a.soc-a:focus-visible{outline:2px solid #ff3700;outline-offset:2px}"
  ".soc-a.soon{opacity:.35;cursor:default}"
  "@media (max-width:991px){.soc{display:none}}"
  ".navbar-actions{display:flex;align-items:center;gap:.6rem}"
  ".ca{display:inline-flex;align-items:center;gap:.5rem;height:2.6rem;padding:0 .45rem 0 .9rem;border:1px dashed var(--_theme-colors---border--default);border-radius:999px;background:var(--_theme-colors---surface--base);font-size:.85rem;white-space:nowrap}"
  ".ca.soon{padding-right:.9rem}"
  ".ca [hidden]{display:none!important}"
  ".ca-k{font-weight:600;color:#ff3700}"
  ".ca-addr{font-variant-numeric:tabular-nums;color:var(--_theme-colors---text--secondary)}"
  ".ca:not(.soon) .ca-addr{color:var(--_theme-colors---text--primary)}"
  ".ca-copy{display:grid;place-items:center;width:1.9rem;height:1.9rem;border-radius:50%;border:0;background:#fff;color:inherit;cursor:pointer}"
  ".ca-copy.ok{background:#ff3700;color:#fff}"
  ".ca-copy:focus-visible,.ca-buy:focus-visible{outline:2px solid #ff3700;outline-offset:2px}"
  ".ca-buy{height:1.9rem;display:inline-flex;align-items:center;padding:0 .8rem;border-radius:999px;background:#151619;color:#fff;text-decoration:none;font-weight:500}"
  ".ca-buy:hover{background:#ff3700}"
  "@media (max-width:767px){.ca{display:none}}"
  ".burns-head{display:flex;justify-content:space-between;align-items:end;gap:2rem;flex-wrap:wrap;margin-bottom:1.5rem}"
  ".burns-stats{display:flex;gap:3rem}"
  ".bn-list{list-style:none;margin:0;padding:0;display:grid;gap:.4rem}"
  ".bn-list a{display:grid;grid-template-columns:1fr auto auto;gap:1.5rem;padding:1rem 1.2rem;border-radius:var(--_radius---radius--medium);background:#f7f7f7;border:1px solid rgba(0,0,0,.08);text-decoration:none;color:inherit}"
  "@media (max-width:767px){.bn-list a{grid-template-columns:1fr;gap:.3rem}.burns-stats{gap:1.5rem}}"
  ".bn-list a:hover{color:#ff3700}"
  ".bn-when{color:var(--_theme-colors---text--secondary);font-size:.85rem}"
  ".demo-bento{display:grid;grid-template-columns:320px 1fr;gap:var(--_spacing---layout-gap--2x-small)}"
  ".demo-tabs{display:flex;flex-direction:column;gap:var(--_spacing---layout-gap--2x-small)}"
  ".demo-tab{display:grid;gap:.3rem;text-align:left;padding:1.1rem 1.2rem;border-radius:var(--_radius---radius--medium);background:var(--_theme-colors---surface--base);border:0;cursor:pointer;font:inherit;color:inherit;transition:background .2s,color .2s}"
  ".demo-tab:hover{background:#fff}"
  ".demo-tab:focus-visible{outline:2px solid #ff3700;outline-offset:2px}"
  ".demo-tab[aria-selected=true]{background:#151619;color:#fff}"
  ".demo-tab[aria-selected=true] .text-label-s{color:#a5a5a5}"
  ".demo-tab[aria-selected=true] .heading-style-h5{color:#fff}"
  ".demo-tab-n{font-size:.8rem;color:#ff3700}"
  ".demo-tab .text-label-s{color:var(--_theme-colors---text--secondary)}"
  ".demo-video{border-radius:var(--_radius---radius--medium);overflow:hidden;background:#efefef;min-width:0}"
  ".demo-video video{display:block;width:100%;height:auto;aspect-ratio:16/9}"
  "@media (max-width:991px){.demo-bento{grid-template-columns:1fr}.demo-tabs{display:grid;grid-template-columns:1fr 1fr}}"
  ".stocks-bento{display:grid;grid-template-columns:1.6fr 1fr;gap:var(--_spacing---layout-gap--2x-small)}"
  ".stock-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:var(--_spacing---layout-gap--2x-small)}"
  ".stock-tile{display:flex;flex-direction:column;align-items:center;gap:.4rem;padding:1.1rem .5rem 1rem;border-radius:var(--_radius---radius--medium);background:var(--_theme-colors---surface--base);text-decoration:none;color:inherit;text-align:center;transition:transform .2s,box-shadow .2s}"
  ".stock-tile:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(0,0,0,.06)}"
  ".stock-tile:focus-visible{outline:2px solid #ff3700;outline-offset:2px}"
  ".stock-logo{width:52px;height:52px;border-radius:50%;background:#fff;border:1px dashed var(--_theme-colors---border--default);display:grid;place-items:center;overflow:hidden;font-family:var(--_typography---font--heading);font-size:1.05rem}"
  ".stock-logo img{width:34px;height:34px;object-fit:contain}"
  ".stock-tile .text-label-s{color:var(--_theme-colors---text--secondary);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}"
  ".stock-tile.is-live .text-label-s{color:#ff3700}"
  ".stock-tile.is-live{box-shadow:inset 0 0 0 1px #ff3700}"
  ".stock-side{display:flex;flex-direction:column;gap:var(--_spacing---layout-gap--2x-small)}"
  ".stock-side .about-card{flex:0 0 auto}"
  ".stock-links{display:grid;gap:.15rem;margin-top:.4rem;width:100%}"
  ".stocks-bento>*,.stock-tile{min-width:0}"
  ".stock-side .about-card-group{align-items:stretch;width:100%}"
  ".stock-logo.is-dark{background:#151619}"
  ".stock-links a{display:flex;justify-content:space-between;gap:1rem;padding:.45rem 0;border-top:1px dashed var(--_theme-colors---border--default);text-decoration:none;color:inherit;font-size:.92rem}"
  ".stock-links a:hover{color:#ff3700}"
  ".stock-addr{color:var(--_theme-colors---text--secondary);font-variant-numeric:tabular-nums}"
  "@media (max-width:991px){.stocks-bento{grid-template-columns:1fr}.stock-grid{grid-template-columns:repeat(4,1fr)}}"
  "@media (max-width:479px){.stock-grid{grid-template-columns:repeat(3,1fr)}}"
  )
s.head.append(style)
out = str(s)
out = re.sub(r'\s*data-wf-domain="[^"]*"', "", out)
open("index.html", "w").write(out)
print("ok", len(out))
