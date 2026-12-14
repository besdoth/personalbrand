#!/usr/bin/env python3
"""Builds every page of the site, plus sitemap.xml, robots.txt and llms.txt.

Plain HTML: the home page, the short pages it links to (what I automate, how it
works, about, contact), one landing page per search worth winning and one page
per case study. Edit the content below, then run:

    python3 scripts/build_pages.py

and commit the generated files. No dependencies.

Set SITE_EMAIL to show a contact email on the pages (the enquiry form works
without it):

    SITE_EMAIL=you@example.com python3 scripts/build_pages.py
"""
import json
import os
import re
from datetime import date
from html import escape, unescape

ORIGIN = "https://besiserver.co.uk"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = date.today().isoformat()
EMAIL = os.environ.get("SITE_EMAIL", "").strip()
GTM_ID = "GTM-T3QVFWTX"  # same container the middleware adds to the home page

# --------------------------------------------------------------------- shared

BUSINESS = {
    "@type": "ProfessionalService",
    "@id": f"{ORIGIN}/#business",
    "name": "Bes",
    "alternateName": "Bes — automation for small businesses",
    "url": f"{ORIGIN}/",
    "image": f"{ORIGIN}/assets/og.jpg",
    "description": "Automation for UK small businesses: AI customer-email inboxes, order and booking "
                   "pipelines, follow-ups, reporting dashboards and websites wired into them.",
    "founder": {"@type": "Person", "@id": f"{ORIGIN}/#besfort", "name": "Besfort Hyseni",
                "jobTitle": "Automation developer", "url": f"{ORIGIN}/"},
    "areaServed": [{"@type": "Country", "name": "United Kingdom"}, {"@type": "City", "name": "Leeds"}],
    "knowsAbout": ["Business process automation", "AI automation", "n8n", "Workflow automation",
                   "AI agents", "Email automation", "Web development"],
}
if EMAIL:
    BUSINESS["email"] = EMAIL

SERVICES = [
    ("Orders &amp; bookings", "Website orders, DMs and phone bookings land in one queue and get confirmed "
     "automatically. Nothing lost on a busy night."),
    ("Customer follow-ups", "Enquiries answered in minutes, reminders sent, reviews requested and regulars "
     "invited back — without you typing a thing."),
    ("Reports &amp; dashboards", "Sales, stock and bookings in one live view, instead of rebuilding "
     "spreadsheets at the end of every week."),
    ("Email &amp; customer support", "Customer emails read, sorted and answered for you — with anything "
     "important, like a refund, sent to your phone for a yes or no."),
    ("Admin &amp; data entry", "Invoices, sheets and CRMs kept in sync automatically. No more copying the "
     "same details into three places."),
    ("Websites that do the work", "A site wired into your systems, so orders, bookings and enquiries flow "
     "straight to where they're handled."),
]

STEPS = [
    ("A free 15-minute call", "Tell me what eats your week. No jargon, no obligation."),
    ("A clear plan", "What I'd automate, what it saves you, and the price — agreed before any work starts."),
    ("Built around you", "Set up on the tools you already use and tested on your real orders, emails and data."),
    ("Running and supported", "I keep an eye on it and adjust it as your business grows."),
]

CASES = [
    {
        "slug": "birria-birria", "title": "Birria Birria", "category": "Hospitality · ordering &amp; ops",
        "place": "Leeds", "image": "birriabirria.jpg", "w": 1800, "h": 963,
        "alt": "Birria Birria's online ordering page",
        "meta_title": "Birria Birria: Restaurant Ordering Automation in Leeds | Bes",
        "short": "Website orders, Instagram DMs and walk-ups funnelled into one live prep queue.",
        "summary": "An order-to-kitchen system for a birria restaurant in Leeds that turns scattered DMs and "
                   "online orders into a single live prep queue.",
        "role": "Design, front end, automation", "stack": "Ordering site, n8n, webhook and messaging APIs, Google Sheets",
        "live": "https://www.birriabirria.co.uk/",
        "problem": "Orders arrived from three directions at once — the website, Instagram DMs and the counter — "
                   "and were reconciled by hand on a busy service. Tickets went missing, prep order was "
                   "guesswork, and the end-of-day totals were rebuilt from memory and a calculator.",
        "steps": [
            "A responsive ordering front end takes online orders and normalises every incoming ticket into "
            "the same shape, whatever channel it arrived from.",
            "An n8n pipeline listens on webhooks, merges the channels, and sorts the queue by prep time "
            "rather than arrival order.",
            "The kitchen reads one live prep list; customers receive automatic status messages; sales and "
            "stock roll into a sheet at close with no manual entry.",
        ],
        "impact": "Order handling per ticket fell sharply, and the lost-DM problem on busy nights disappeared.",
    },
    {
        "slug": "abode-email-support", "title": "Abode Email Support", "category": "Customer service · email",
        "place": "Leeds", "image": "abode.jpg", "w": 1800, "h": 932,
        "alt": "The n8n workflow behind Abode's AI support inbox, shown in its Gmail version",
        "caption": "The workflow, shown in its Gmail version. Abode's runs on Outlook: the inbox step is swapped for whatever a business already uses.",
        "meta_title": "Abode: AI Customer Email Support Automation | Bes",
        "short": "An AI inbox on their existing Outlook that sorts, answers and refunds customer emails, with a yes/no from the owner on Telegram.",
        "summary": "An AI support inbox for Abode in Leeds, built on the Outlook they already used: every customer "
                   "email is read, sorted and answered automatically, and refunds wait for a yes on Telegram before they go out.",
        "role": "Automation design, build", "stack": "n8n, Outlook, OpenAI agents, payments API, Telegram",
        "live": None,
        "problem": "Every customer email landed in one inbox and was answered by hand — general questions, "
                   "account and payment queries, and refund requests all in the same queue. Busy days meant "
                   "slow replies, and every refund meant checking the payment by hand first.",
        "steps": [
            "An Outlook trigger picks up each new email with its full conversation, and an AI classifier sorts it: "
            "general support, an account or payment question, or a refund.",
            "Each type goes to its own AI agent. General questions are answered straight away; account "
            "questions look up the customer and their payments before replying.",
            "Refund requests go to the owner on Telegram first. Approved refunds are processed and confirmed "
            "by email; declined ones get a polite reply. Every reply is sent from Outlook, marked read and "
            "logged to Telegram.",
        ],
        "impact": "The inbox now runs itself: routine emails are answered without anyone opening Outlook, and "
                  "the owner only steps in to approve a refund from their phone.",
        "fit": "Abode already ran on Outlook, so the system was built around it. Nobody switched email, "
               "learned new software or moved their data. The same build connects to Gmail, Microsoft 365 or Google "
               "Workspace, Excel or Google Sheets, WhatsApp or Telegram: whatever is already in the business.",
    },
    {
        "slug": "blood-testing-panel", "title": "Blood Testing Panel", "category": "Health · data &amp; reporting",
        "place": None, "image": "blood-panel.jpg", "w": 2000, "h": 1250,
        "alt": "Blood test dashboard showing biomarkers against reference ranges (demo data)",
        "meta_title": "Blood Testing Panel: Health Data Dashboard | Bes",
        "short": "Raw lab exports turned into a colour-coded, trend-aware health panel.",
        "summary": "A blood-panel dashboard that ingests lab results and turns rows of numbers into a "
                   "readable, colour-coded health story.",
        "role": "Design, front end, data layer", "stack": "Parsing layer, interactive charting, reference-range engine, PDF reports",
        "live": None,
        "problem": "Lab results arrive as dense PDFs. Reading them meant scanning a table of markers against "
                   "reference ranges by eye, highlighting anything unusual, and having no view at all of how a "
                   "value had moved since the last test.",
        "steps": [
            "A parsing layer reads raw panel exports and maps every marker onto its healthy reference range.",
            "Each marker is plotted, flagged green, amber or red, and tracked across previous tests so the "
            "direction of travel is visible.",
            "A report generator produces a shareable PDF of the same view for a clinician or for personal records.",
        ],
        "impact": "A manual, error-prone reading exercise became a single upload that anyone can understand at a glance.",
    },
    {
        "slug": "trading-tool", "title": "Trading Tool", "category": "Fintech · data &amp; signals",
        "place": None, "image": "trading.jpg", "w": 2000, "h": 1250,
        "alt": "ICTEdge Pro trading dashboard with live signals",
        "meta_title": "Trading Tool: Market Signals &amp; Alerts Dashboard | Bes",
        "short": "Live market data, configurable rules, and one screen of clean signals.",
        "summary": "A trading tool that pulls live market data, runs a configurable rule set, and surfaces "
                   "clean signals on a single screen.",
        "role": "Design, front end, alerting layer", "stack": "Market-data APIs, real-time charting, alerting layer, configurable rules",
        "live": None,
        "problem": "Watching for setups meant keeping ten browser tabs open and reading charts manually. "
                   "Decisions were made on a fragmented view, and anything that happened away from the "
                   "screen was simply missed.",
        "steps": [
            "Live market data is ingested continuously from provider APIs into one normalised feed.",
            "A configurable set of indicators and rules is evaluated against the feed in real time.",
            "Matches surface as alerts and a focused watchlist, so the screen shows conclusions rather than raw charts.",
        ],
        "impact": "Scattered manual chart-watching consolidated into one automated, alert-driven cockpit.",
    },
]
CASE = {c["slug"]: c for c in CASES}

LANDINGS = [
    {
        "path": "/ai-automation-agency/", "nav": "AI automation",
        "title": "AI Automation Agency for UK Small Businesses | Bes",
        "description": "AI automations that answer customer emails, sort enquiries and handle admin for UK small "
                       "businesses — built on your own tools, with you in control.",
        "service": "AI automation", "eyebrow": "AI automation · UK small businesses",
        "h1": "An AI automation agency for <em>small businesses.</em>",
        "lede": "I build AI automations that do the repetitive work in your business — reading and answering "
                "customer emails, sorting enquiries, chasing follow-ups, pulling numbers into reports — and hand "
                "anything that matters back to you for a yes or no.",
        "sections": [
            ("What AI automation actually does for a small business",
             "<p>Not a chatbot bolted onto your website. AI automation connects the tools you already use — your "
             "inbox, your forms, your spreadsheets, your payments — and lets AI do the reading, sorting and "
             "writing in between.</p>",
             [("Answers customer emails", "Every new email is read, sorted by what the customer needs, and "
               "answered using your own policies and their account details."),
              ("Sorts enquiries and leads", "Website forms, DMs and emails are read, classified and routed, so the "
               "ones that matter reach you first."),
              ("Keeps you in control", "Anything involving money or judgement — a refund, a quote, an exception — "
               "is sent to your phone for a yes or no before it happens."),
              ("Writes the boring bits", "Follow-ups, reminders and summaries drafted in your tone and sent at the "
               "right time.")]),
        ],
        "feature": "abode-email-support",
        "feature_title": "Real example: an inbox that answers itself",
        "why": ("Why a small, hands-on agency",
                "<p>You deal with the person who builds it. No account managers and no handovers — I design the "
                "automation, build it and look after it.</p><p>Everything is built around tools you already use "
                "— Outlook or Gmail, Excel or Google Sheets, your website, WhatsApp or Telegram — in n8n, so your workflows stay visible and "
                "you're not locked into a platform you can't see inside.</p>"),
        "faq": [
            ("How much does AI automation cost?", "It depends on what's involved, so every project gets a fixed "
             "price after a free 15-minute call. You agree the price before any work starts."),
            ("Will AI reply to my customers without me checking?", "Only where you're comfortable with it. Routine "
             "questions can be answered automatically; anything involving money or a judgement call — like a "
             "refund — can wait for your approval on your phone first."),
            ("What tools does it work with?", "Most things with an inbox or an API: Gmail and Outlook, Google Sheets, "
             "website forms, payment providers, Telegram and more. I build in n8n, which connects to hundreds of apps."),
            ("What can the automation see and do?", "Only what you connect it to. Before anything is built we go "
             "through what data is involved, so you know exactly what each automation can see and do."),
            ("Do you only work with businesses in Leeds?", "No — I work with businesses across the UK, remotely. "
             "Some of my clients are in Leeds."),
        ],
        "related": ["/business-automation/", "/n8n-automation/", "/work/"],
    },
    {
        "path": "/business-automation/", "nav": "Business automation",
        "title": "Business Automation Consultant for Small Businesses | Bes",
        "description": "Automate orders, bookings, follow-ups, reports and admin. A UK automation consultant who "
                       "builds it and looks after it, with the price agreed upfront.",
        "service": "Business process automation", "eyebrow": "Business automation · consultant",
        "h1": "Business automation for <em>small businesses.</em>",
        "lede": "Most of what slows a small business down is repetitive: copying orders into a spreadsheet, chasing "
                "replies, rebuilding the same report every week. I find that work and replace it with systems that "
                "run themselves.",
        "sections": [
            ("Signs your business is ready for automation",
             "<ul class=\"ticks\"><li>You copy the same details into more than one place.</li>"
             "<li>Orders or enquiries arrive in several places — website, DMs, email, phone.</li>"
             "<li>Customers wait for replies on busy days.</li>"
             "<li>End-of-week reports take hours to put together.</li>"
             "<li>You can't take on more work without hiring.</li></ul>", None),
        ],
        "services": True,
        "feature": "birria-birria",
        "feature_title": "Real example: one queue instead of three",
        "why": ("A consultant who builds it",
                "<p>A business automation consultant looks at how work moves through your business today, finds "
                "the repetitive steps and replaces them with automations. I do the building myself, rather than "
                "handing you a report — and I keep the automations running afterwards.</p>"),
        "faq": [
            ("What does a business automation consultant do?", "Maps how work moves through your business, finds "
             "the repetitive steps, and replaces them with automations that run on their own — then keeps them running."),
            ("How long does it take?", "It depends on the size of the job. You'll get a clear plan with timings "
             "before any work starts."),
            ("How much does it cost?", "Every project gets a fixed price after a free 15-minute call, agreed before "
             "any work starts."),
            ("What if my process changes later?", "Automations are adjusted as your business grows — that's part "
             "of the support after launch."),
            ("Do I need to be technical?", "No. You explain what happens today; I handle the rest and show you how it works."),
        ],
        "related": ["/ai-automation-agency/", "/n8n-automation/", "/leeds/"],
    },
    {
        "path": "/n8n-automation/", "nav": "n8n",
        "title": "n8n Automation Agency &amp; Developer (UK) | Bes",
        "description": "n8n workflows designed, built and looked after for UK businesses — AI agents, Gmail, Sheets, "
                       "webhooks and payment APIs. See a real n8n build.",
        "service": "n8n workflow automation", "eyebrow": "n8n automation · UK",
        "h1": "n8n automation, <em>built and looked after.</em>",
        "lede": "n8n is a workflow automation tool that connects your apps and runs the steps between them — "
                "including AI agents. I design, build and maintain n8n workflows for businesses that want the "
                "result without having to learn the tool.",
        "sections": [
            ("Why n8n",
             "<p>Most automation tools are fine for two-step jobs. n8n is built for the real ones — with logic, "
             "AI and a human in the loop.</p>",
             [("Connects almost anything", "Hundreds of built-in integrations, plus anything with an API or a webhook."),
              ("AI agents built in", "Agent nodes that read, classify and reply, with tools to look things up "
               "before they answer."),
              ("Can be self-hosted", "Your workflows and data can stay on infrastructure you control."),
              ("Visible, not a black box", "Every workflow is a diagram you can open and follow step by step.")]),
            ("What I build with n8n",
             "<ul class=\"ticks\"><li>AI support inboxes: Outlook or Gmail trigger → AI classifier → agents that reply → "
             "Telegram approvals.</li><li>Order pipelines: webhooks from your site and DMs → one queue → Google Sheets.</li>"
             "<li>Lead and enquiry routing, with instant alerts to your phone.</li>"
             "<li>Scheduled reports and dashboards fed from your own tools.</li>"
             "<li>Fixes and extensions to n8n workflows you already have.</li></ul>", None),
        ],
        "feature": "abode-email-support",
        "feature_title": "A real n8n workflow",
        "why": ("Hosting and support",
                "<p>Workflows can run on your own n8n account, on n8n Cloud, or be set up and hosted for you — "
                "we'll pick what suits you on the first call. After launch I keep an eye on them and update them "
                "when your tools or process change.</p>"),
        "faq": [
            ("What is n8n?", "A workflow automation tool. You connect apps — like Gmail, Google Sheets or your "
             "payment provider — and n8n runs the steps between them on a trigger or a schedule, including AI steps."),
            ("Should I use n8n or Zapier?", "Zapier is quick for simple, two-step jobs. n8n suits longer workflows "
             "with logic, AI agents and approvals, and it can be self-hosted. I'll recommend whichever fits your job."),
            ("Can you fix or extend an existing n8n workflow?", "Yes — send me what you have and what you'd like it to do."),
            ("Do I need my own n8n account?", "Not necessarily. It can run on your account or be set up and hosted "
             "for you."),
            ("How much does an n8n build cost?", "Every project gets a fixed price after a free 15-minute call, "
             "agreed before any work starts."),
        ],
        "related": ["/ai-automation-agency/", "/business-automation/", "/work/abode-email-support/"],
    },
    {
        "path": "/leeds/", "nav": "Leeds",
        "title": "Automation &amp; Web Development in Leeds | Bes",
        "description": "Automation and web development for Leeds businesses — ordering systems, AI email inboxes "
                       "and dashboards, for clients like Birria Birria and Abode.",
        "service": "Automation and web development", "eyebrow": "Leeds · automation &amp; web",
        "h1": "Automation and web development for <em>Leeds businesses.</em>",
        "lede": "From a Leeds restaurant's online ordering to an AI inbox that answers a Leeds company's customer "
                "emails, I build the systems that take admin off small businesses — and the websites in front of them.",
        "sections": [],
        "leeds_cases": True,
        "services": True,
        "why": ("Websites that do the work",
                "<p>If you need a website, it's built by hand, fast on phones, and wired into your systems — so "
                "orders, bookings and enquiries go straight to where they're handled, not just into an inbox.</p>"),
        "faq": [
            ("Do you work with businesses outside Leeds?", "Yes — across the UK, remotely."),
            ("Can you build my website too?", "Yes. Websites are built by hand, quick on phones, and connected to "
             "your automations, so the site does real work."),
            ("How much does it cost?", "Every project gets a fixed price after a free 15-minute call, agreed before "
             "any work starts."),
            ("What kinds of Leeds businesses do you work with?", "So far a restaurant and a company handling its "
             "customer support by email — the work suits any small business with repetitive admin."),
        ],
        "related": ["/business-automation/", "/ai-automation-agency/", "/work/"],
    },
]

PAGES_NAV = [("/what-i-automate/", "What I automate"), ("/work/", "Work"), ("/how-it-works/", "How it works"),
             ("/about/", "About")]
FOOTER_NAV = [("/", "Home"), ("/what-i-automate/", "What I automate"), ("/work/", "Case studies"),
              ("/how-it-works/", "How it works"), ("/about/", "About"), ("/contact/", "Contact"),
              ("/ai-automation-agency/", "AI automation"), ("/business-automation/", "Business automation"),
              ("/n8n-automation/", "n8n"), ("/leeds/", "Leeds")]

# ------------------------------------------------------------------- template

CSS = """
@font-face{font-family:Archivo;src:url(/assets/fonts/Archivo.woff2) format('woff2');font-weight:100 900;font-display:swap}
@font-face{font-family:Serif;src:url(/assets/fonts/InstrumentSerif-Regular.woff2) format('woff2');font-display:swap}
@font-face{font-family:Serif;font-style:italic;src:url(/assets/fonts/InstrumentSerif-Italic.woff2) format('woff2');font-display:swap}
@font-face{font-family:Mono;src:url(/assets/fonts/JetBrainsMono.woff2) format('woff2');font-weight:100 900;font-display:swap}
:root{--paper:#f4f2ea;--ink:#16170f;--rust:#7a3b1f;--mute:rgba(22,23,15,.6);--line:rgba(22,23,15,.16);--card:#ece9de}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 Archivo,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit}
img{max-width:100%;height:auto;display:block}
.wrap{max-width:1200px;margin:0 auto;padding:0 24px}
.eyebrow,.crumbs,.nav,.label{font-family:Mono,ui-monospace,monospace}
header{position:sticky;top:0;z-index:10;background:rgba(244,242,234,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header .wrap{display:flex;flex-wrap:wrap;gap:8px 24px;align-items:center;justify-content:space-between;min-height:62px;padding-top:8px;padding-bottom:8px}
.brand{font-family:Serif,Georgia,serif;font-size:26px;text-decoration:none;letter-spacing:-.01em}
.brand span{font-family:Mono,monospace;font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:var(--mute);margin-left:10px}
.nav{display:flex;flex-wrap:wrap;gap:6px 20px;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase}
.nav a{text-decoration:none;color:var(--mute)}
.nav a:hover,.nav a[aria-current]{color:var(--ink)}
.nav .book{color:var(--rust)}
.crumbs{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:40px 0 0}
.crumbs a{text-decoration:none}
.eyebrow{font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--rust);margin:28px 0 0}
h1,h2,h3{font-family:Serif,Georgia,serif;font-weight:400;letter-spacing:-.015em;margin:0}
h1{font-size:clamp(42px,7.4vw,88px);line-height:.98;margin-top:18px;max-width:16ch}
h1 em,h2 em{color:var(--rust)}
h2{font-size:clamp(32px,4.6vw,50px);line-height:1.05}
h3{font-size:27px;line-height:1.12}
.lede{font-size:clamp(18px,2.2vw,21px);line-height:1.6;color:rgba(22,23,15,.76);max-width:60ch;margin:26px 0 0}
.ctas{display:flex;flex-wrap:wrap;gap:12px 28px;margin-top:30px}
.cta{font-family:Mono,monospace;font-size:12px;letter-spacing:.1em;text-transform:uppercase;text-decoration:none;color:var(--rust);border-bottom:1px solid var(--rust);padding-bottom:6px}
.cta.alt{color:var(--mute);border-color:var(--line)}
section{padding:72px 0 0}
.label{display:flex;justify-content:space-between;gap:12px;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--mute);padding-bottom:14px;border-bottom:1px solid var(--ink);margin-bottom:8px}
.prose{max-width:66ch;color:rgba(22,23,15,.78)}
.prose p{margin:18px 0 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr));gap:0 36px}
.card{padding:26px 0 28px;border-bottom:1px solid var(--line)}
.card .n{font-family:Mono,monospace;font-size:11px;color:var(--rust)}
.card h3{margin-top:12px}
.card p{margin:10px 0 0;font-size:15.5px;color:rgba(22,23,15,.68)}
.ticks{list-style:none;padding:0;margin:18px 0 0;max-width:66ch}
.ticks li{padding:12px 0 12px 30px;border-bottom:1px solid var(--line);position:relative;color:rgba(22,23,15,.8)}
.ticks li::before{content:"";position:absolute;left:4px;top:21px;width:12px;height:7px;border:solid var(--rust);border-width:0 0 2px 2px;transform:rotate(-45deg)}
.feature{display:grid;grid-template-columns:1.15fr .85fr;gap:36px;align-items:center;margin-top:26px}
.shot{border:1px solid var(--line);background:var(--card);padding:10px}
.cases{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:28px;margin-top:26px}
.case{text-decoration:none;display:block}
.case .shot{aspect-ratio:16/10;overflow:hidden;padding:0}
.case .shot img{width:100%;height:100%;object-fit:cover;object-position:top center}
.case h3{margin-top:16px}
.case p{margin:6px 0 0;font-size:15.5px;color:rgba(22,23,15,.66)}
.case .label{border:0;padding:0;margin:10px 0 0;color:var(--rust)}
.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr));gap:18px 32px;padding:22px 0;margin-top:40px;border-top:1px solid var(--ink);border-bottom:1px solid var(--line);font-family:Mono,monospace;font-size:13px}
.meta b{display:block;font-weight:400;font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--mute);margin-bottom:6px}
.figure{margin:36px 0 0}
.figure figcaption{font-family:Mono,monospace;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin-top:12px}
.steps{counter-reset:s;list-style:none;padding:0;margin:18px 0 0;max-width:66ch}
.steps li{counter-increment:s;display:grid;grid-template-columns:46px 1fr;gap:12px;padding:18px 0;border-bottom:1px solid var(--line);color:rgba(22,23,15,.8)}
.steps li::before{content:counter(s,decimal-leading-zero);font-family:Mono,monospace;font-size:12px;color:var(--rust);padding-top:4px}
.impact{font-family:Serif,Georgia,serif;font-size:clamp(26px,3.4vw,36px);line-height:1.22;max-width:30ch;margin-top:20px}
details{border-bottom:1px solid var(--line);padding:18px 0;max-width:72ch}
summary{cursor:pointer;font-family:Serif,Georgia,serif;font-size:24px;line-height:1.25;list-style:none}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";float:right;font-family:Mono,monospace;color:var(--rust)}
details[open] summary::after{content:"–"}
details p{margin:12px 0 0;color:rgba(22,23,15,.76)}
.book-wrap{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start;margin-top:26px}
form{background:var(--ink);color:var(--paper);padding:28px 28px 24px}
form .t{font-family:Serif,Georgia,serif;font-size:30px;line-height:1.1}
form .s{font-family:Mono,monospace;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:#d9c3b4;margin-top:8px}
form label{display:block;margin-top:18px;font-family:Mono,monospace;font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:rgba(244,242,234,.62)}
form input,form textarea{display:block;width:100%;margin-top:8px;padding:12px 14px;background:rgba(244,242,234,.06);border:1px solid rgba(244,242,234,.24);border-radius:0;color:var(--paper);font:16px Archivo,system-ui,sans-serif}
form textarea{resize:vertical}
form button{margin-top:22px;width:100%;display:flex;justify-content:space-between;padding:16px 18px;background:var(--paper);color:var(--ink);border:0;font-family:Mono,monospace;font-size:12px;letter-spacing:.14em;text-transform:uppercase;cursor:pointer}
form .hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
[data-enquiry-status]{margin:14px 0 0;min-height:1.5em;font-size:14px}
.related{display:flex;flex-wrap:wrap;gap:10px 26px;margin-top:22px}
footer{margin-top:90px;border-top:1px solid var(--line);padding:26px 0 48px;font-family:Mono,monospace;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}
footer .wrap{display:flex;flex-wrap:wrap;gap:14px 28px;justify-content:space-between}
footer nav{display:flex;flex-wrap:wrap;gap:10px 22px}
footer a{text-decoration:none}
@media (max-width:760px){.feature,.book-wrap{grid-template-columns:1fr}.brand span{display:none}section{padding-top:56px}}
/* bold pages: home, what I automate, how it works, about, contact */
:root{--hot:#d8452a}
body{overflow-x:clip}
.hero{padding:clamp(48px,8vw,96px) 0 0}
.big{font-family:Archivo,system-ui,sans-serif;font-weight:800;font-size:clamp(46px,9vw,118px);line-height:.94;letter-spacing:-.045em;margin:18px 0 0;max-width:none}
.big2{font-family:Archivo,system-ui,sans-serif;font-weight:800;font-size:clamp(34px,5.6vw,68px);line-height:.98;letter-spacing:-.04em;max-width:18ch}
.big em,.big2 em{font-family:Serif,Georgia,serif;font-weight:400;font-style:italic;letter-spacing:-.01em;color:var(--hot)}
.hl{background:var(--hot);color:#fff;padding:0 .14em .04em;border-radius:.12em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.sub{font-size:clamp(19px,2.3vw,24px);line-height:1.45;max-width:38ch;margin:28px 0 0;color:rgba(22,23,15,.8)}
.btns{display:flex;flex-wrap:wrap;align-items:center;gap:14px 28px;margin-top:34px}
.btn{display:inline-flex;gap:14px;align-items:center;background:var(--ink);color:var(--paper);text-decoration:none;font:700 18px/1 Archivo,sans-serif;padding:20px 26px;border-radius:12px}
.btn:hover{background:var(--hot)}
.facts{display:flex;flex-wrap:wrap;gap:10px;margin-top:40px}
.facts span{font-family:Mono,monospace;font-size:11.5px;letter-spacing:.1em;text-transform:uppercase;border:1px solid var(--line);border-radius:99px;padding:9px 14px;color:rgba(22,23,15,.72)}
.tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:34px}
.tile{display:flex;flex-direction:column;justify-content:space-between;gap:28px;min-height:210px;padding:24px;background:var(--card);border-radius:18px;text-decoration:none;border:2px solid transparent}
.tile:hover{border-color:var(--ink)}
.tile b{font:800 clamp(25px,2.6vw,31px)/1.06 Archivo,sans-serif;letter-spacing:-.03em}
.tile span{display:flex;justify-content:space-between;gap:12px;font-weight:700;color:var(--hot)}
.more{margin-top:22px;font-weight:700}
.more a{color:var(--hot)}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px 34px;margin-top:34px}
.three div{border-top:3px solid var(--ink);padding-top:18px}
.three i{display:block;font:800 64px/1 Archivo,sans-serif;font-style:normal;color:var(--hot);letter-spacing:-.04em}
.three b{display:block;font:800 26px/1.1 Archivo,sans-serif;letter-spacing:-.02em;margin-top:12px}
.three p{margin:8px 0 0;color:rgba(22,23,15,.7)}
.bleed{margin-left:calc(50% - 50vw);margin-right:calc(50% - 50vw);padding-left:max(24px,calc(50vw - 576px));padding-right:max(24px,calc(50vw - 576px))}
.dark{background:var(--ink);color:var(--paper);margin-top:96px;padding-top:clamp(56px,8vw,96px);padding-bottom:clamp(56px,8vw,96px)}
.dark .big2{color:var(--paper)}
main:has(>.dark:last-child)+footer{margin-top:0}
.closer{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start}
.closer p{color:rgba(244,242,234,.75);font-size:19px;max-width:34ch;margin:22px 0 0}
.dark form{background:rgba(244,242,234,.06);border:1px solid rgba(244,242,234,.18);border-radius:18px}
.rows{margin-top:30px;border-top:3px solid var(--ink)}
.prow{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr);gap:16px 32px;padding:30px 0;border-bottom:1px solid var(--line);scroll-margin-top:90px}
.prow h3{font:800 clamp(26px,3vw,34px)/1.05 Archivo,sans-serif;letter-spacing:-.03em}
.prow small{display:block;font-family:Mono,monospace;font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--mute);margin-bottom:6px}
.prow p{margin:0;color:rgba(22,23,15,.78)}
.prow .now{color:var(--ink);font-weight:600}
.prow a{color:var(--hot);font-weight:700;text-decoration:none;display:inline-block;margin-top:10px}
.types{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:30px}
.types div{background:var(--card);border-radius:18px;padding:22px}
.types b{font:800 22px/1.15 Archivo,sans-serif;letter-spacing:-.02em}
.types p{margin:8px 0 0;font-size:15.5px;color:rgba(22,23,15,.7)}
.tools{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}
.tools span{font:700 clamp(17px,2vw,21px)/1 Archivo,sans-serif;letter-spacing:-.01em;background:var(--ink);color:var(--paper);padding:14px 20px;border-radius:99px}
.tools span:last-child{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 2px var(--ink)}
.me{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:40px;align-items:center;margin-top:34px}
.me img{border-radius:22px;aspect-ratio:1;object-fit:cover;width:100%}
.me p{font-size:20px;line-height:1.55;margin:0 0 16px;color:rgba(22,23,15,.82)}
@media (max-width:900px){.tiles,.types{grid-template-columns:repeat(2,minmax(0,1fr))}.prow{grid-template-columns:1fr 1fr}.prow h3{grid-column:1/-1}}
@media (max-width:640px){.tiles,.types,.three,.closer,.me,.prow{grid-template-columns:1fr}.tile{min-height:0}}
/* site frame: dark top bar with one pill button, dark footer with a big wordmark */
header{background:var(--ink);color:var(--paper);border-bottom:0;backdrop-filter:none}
header .wrap{flex-wrap:nowrap;gap:24px;min-height:72px}
header .brand{color:var(--paper)}
header .brand span{color:rgba(244,242,234,.55)}
header .nav{margin-left:auto;font-family:Archivo,sans-serif;font-size:15px;letter-spacing:0;text-transform:none;gap:6px 26px}
header .nav a{color:rgba(244,242,234,.72)}
header .nav a:hover,header .nav a[aria-current]{color:var(--paper)}
.pill{display:inline-flex;align-items:center;gap:10px;white-space:nowrap;background:var(--hot);color:#fff;text-decoration:none;font:700 15px/1 Archivo,sans-serif;padding:13px 18px;border-radius:999px}
.pill:hover{background:#b9361f}
.pill.lg{font-size:17px;padding:18px 24px}
.pill.ink{background:var(--ink)}
.pill.ink:hover{background:var(--hot)}
.pill.white{background:#fff;color:var(--ink)}
.menu{display:none;position:relative;margin-left:auto}
.menu summary{list-style:none;cursor:pointer;border:1px solid rgba(244,242,234,.35);border-radius:999px;padding:10px 16px;font:600 15px/1 Archivo,sans-serif}
.menu summary::-webkit-details-marker{display:none}
.menu summary::after{content:" +"}
.menu[open] summary::after{content:" –"}
.menu nav{position:absolute;right:0;top:calc(100% + 10px);width:min(280px,calc(100vw - 32px));background:var(--ink);border:1px solid rgba(244,242,234,.16);border-radius:16px;padding:10px;display:grid}
.menu nav a{padding:12px 12px;text-decoration:none;font:600 17px/1.2 Archivo,sans-serif;border-radius:10px}
.menu nav a:hover{background:rgba(244,242,234,.08)}
.menu nav a:last-child{background:var(--hot);color:#fff;margin-top:6px}
@media (max-width:860px){header .nav,header>.wrap>.pill{display:none}.menu{display:block}}
footer{background:var(--ink);color:var(--paper);border-top:1px solid rgba(244,242,234,.1);padding:64px 0 0;font:15px/1.6 Archivo,system-ui,sans-serif;letter-spacing:0;text-transform:none;overflow:hidden}
footer .wrap{display:block}
.fcols{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) minmax(0,1fr);gap:32px}
.fabout b{font:400 34px/1 Serif,Georgia,serif}
.fabout p{color:rgba(244,242,234,.65);max-width:34ch;margin:12px 0 20px}
footer nav{display:grid;gap:8px;align-content:start}
footer nav a{color:rgba(244,242,234,.72)}
footer nav a:hover{color:var(--paper)}
.fbase{display:flex;flex-wrap:wrap;gap:10px 28px;justify-content:space-between;margin-top:48px;padding-top:20px;border-top:1px solid rgba(244,242,234,.12);font-family:Mono,monospace;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:rgba(244,242,234,.5)}
.fbase a{color:inherit}
.fword{font:400 clamp(150px,30vw,400px)/.78 Serif,Georgia,serif;letter-spacing:-.04em;color:rgba(244,242,234,.07);margin-top:20px;white-space:nowrap}
main:has(>.bleed:last-child)+footer{margin-top:0}
@media (max-width:640px){.fcols{grid-template-columns:1fr 1fr}.fabout{grid-column:1/-1}}
/* home: split hero, showcase, alternating bands */
.hh{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,1fr);gap:52px;align-items:center;padding:clamp(40px,6vw,72px) 0 0}
.hh h1{font:800 clamp(38px,4vw,58px)/1.02 Archivo,system-ui,sans-serif;letter-spacing:-.045em;margin:0;max-width:none}
.hh h1 span{color:var(--hot)}
.lines{margin-top:24px;font:500 clamp(19px,1.9vw,23px)/1.4 Archivo,sans-serif;letter-spacing:-.01em}
.lines p{margin:0}
.small{margin:18px 0 0;color:rgba(22,23,15,.7);max-width:44ch}
.hbtns{display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;margin-top:28px}
.go{font-weight:700;text-decoration:none;display:inline-flex;gap:10px;align-items:center}
.go:hover{color:var(--hot)}
.note{margin:22px 0 0;font-size:14px;color:rgba(22,23,15,.6)}
.tabs{display:flex;gap:6px}
.tabs button{font:600 15px/1 Archivo,sans-serif;padding:13px 18px;border:0;background:#e3dfd2;color:var(--ink);border-radius:12px 12px 0 0;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--ink);color:var(--paper)}
.frame{background:var(--ink);padding:8px;border-radius:0 16px 16px 16px}
.screen{position:relative;aspect-ratio:16/10;overflow:hidden;border-radius:10px;background:#2a2b24}
.screen img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top left;opacity:0;transition:opacity .6s}
.screen img.on{opacity:1}
.sbar{display:flex;justify-content:space-between;align-items:center;gap:12px;background:#fff;border-radius:10px;margin-top:8px;padding:12px 14px}
.sbar b{display:block;font-size:15px;line-height:1.3}
.sbar small{display:block;color:var(--mute);font-size:12.5px}
.ctrl{display:flex;gap:8px;flex:none}
.ctrl button{border:1px solid var(--line);background:#fff;border-radius:10px;padding:9px 12px;font:600 14px/1 Archivo,sans-serif;cursor:pointer;color:var(--ink)}
.sfoot{display:flex;justify-content:space-between;font-size:12.5px;color:rgba(244,242,234,.6);padding:8px 6px 2px}
.sfoot a{color:var(--paper);text-decoration:none;font-weight:600}
.under{display:flex;justify-content:space-between;gap:16px;margin-top:12px;font-size:14px;color:rgba(22,23,15,.65)}
.under a{color:var(--hot);font-weight:700;text-decoration:none;white-space:nowrap}
.strip{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px 20px;margin-top:44px;padding:24px 0 28px;border-top:1px solid var(--line)}
.strip a{font-weight:600;font-size:15px;text-decoration:none}
.strip a:hover{color:var(--hot)}
.bd,.bl,.br{padding-top:clamp(64px,8vw,104px);padding-bottom:clamp(64px,8vw,104px)}
.bd{background:var(--ink);color:var(--paper)}
.bd+.bd{padding-top:0}
.bl{background:#ebe8dd}
.br{background:var(--hot);color:#fff}
.h2b{font:800 clamp(34px,4.4vw,56px)/1.02 Archivo,system-ui,sans-serif;letter-spacing:-.04em;margin:0;max-width:20ch}
.pair{display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr);gap:52px;align-items:center}
.pair p{margin:18px 0 0;max-width:46ch}
.bd .pair p,.bd .sub2{color:rgba(244,242,234,.72)}
.lines2{margin-top:20px;font:500 clamp(19px,1.9vw,23px)/1.4 Archivo,sans-serif}
.lines2 p{margin:0!important;color:inherit!important}
.chips{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:20px;font-size:14px;color:rgba(244,242,234,.6)}
.shot2{border-radius:14px;overflow:hidden;border:1px solid rgba(244,242,234,.14)}
.cap2{font-size:13px;color:rgba(244,242,234,.55);margin-top:10px}
.head2{display:flex;justify-content:space-between;align-items:end;gap:20px 40px;flex-wrap:wrap;margin-bottom:34px}
.head2 p{max-width:40ch;margin:0;color:rgba(244,242,234,.7)}
.bl .head2 p{color:rgba(22,23,15,.7)}
.svcs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.svc{position:relative;display:flex;flex-direction:column;justify-content:space-between;gap:26px;min-height:170px;padding:26px 60px 22px 26px;background:#25261e;border-radius:16px;text-decoration:none;color:var(--paper)}
.svc:hover{background:#2f3027}
.svc h3{font:700 clamp(22px,2.2vw,28px)/1.1 Archivo,sans-serif;letter-spacing:-.02em}
.svc p{margin:8px 0 0;color:rgba(244,242,234,.7)}
.svc small{font-size:13px;color:rgba(244,242,234,.5)}
.svc i{position:absolute;right:22px;top:20px;font-style:normal;font-size:22px}
.svc.hot{grid-column:1/-1;background:var(--hot)}
.svc.hot p,.svc.hot small{color:rgba(255,255,255,.85)}
.svc.pale{grid-column:1/-1;background:#ece9de;color:var(--ink)}
.svc.pale p,.svc.pale small{color:rgba(22,23,15,.65)}
.br .pair p{color:rgba(255,255,255,.88)}
.tchips{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}
.tchips span{border:1px solid rgba(255,255,255,.5);border-radius:999px;padding:8px 13px;font-size:14px;font-weight:600}
.br .go{color:#fff;margin-top:24px}
.flow{background:#fff;color:var(--ink);border-radius:16px;padding:20px;box-shadow:0 30px 60px rgba(60,10,0,.25)}
.flow>small{display:block;font-size:13px;color:var(--mute);margin-bottom:12px}
.flow div{background:#f3f1ea;border-radius:10px;padding:14px 16px;margin-top:8px}
.flow b{display:block;font-size:16px}
.flow span{font-size:14px;color:rgba(22,23,15,.65)}
.flow>p{font-size:12.5px;color:var(--mute);margin:14px 0 0}
.steps4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px;margin-top:40px}
.steps4 h3{font:700 22px/1.15 Archivo,sans-serif;color:#ff7a5c;letter-spacing:-.01em}
.steps4 p{margin:10px 0 0;color:rgba(244,242,234,.7);font-size:15.5px}
.who{display:flex;gap:14px;align-items:center;margin-top:24px}
.who img{width:56px;height:56px;border-radius:50%;object-fit:cover}
.who b{display:block}
.who span{font-size:14px;color:rgba(22,23,15,.65)}
.card2{background:#fff;border-radius:18px;padding:28px;box-shadow:0 24px 60px rgba(22,23,15,.08)}
.card2 h3{font:800 clamp(24px,2.6vw,32px)/1.08 Archivo,sans-serif;letter-spacing:-.03em}
.card2 ol{list-style:none;padding:0;margin:20px 0 0}
.card2 li{padding:16px 0;border-top:1px solid var(--line)}
.card2 li b{display:block}
.card2 li span{font-size:15px;color:rgba(22,23,15,.68)}
.faq2 details{border:0;background:#25261e;border-radius:12px;padding:18px 20px;margin-top:10px;max-width:none}
.faq2 summary{font:600 17px/1.35 Archivo,sans-serif;color:var(--paper)}
.faq2 summary::after{color:#ff7a5c}
.faq2 details p{color:rgba(244,242,234,.72)}
.talk ol{list-style:none;padding:0;margin:26px 0 0;max-width:40ch}
.talk li{display:grid;grid-template-columns:38px 1fr;gap:10px;padding:12px 0;border-top:1px solid var(--line)}
.talk li em{font-style:normal;font-family:Mono,monospace;font-size:12px;color:var(--hot);padding-top:4px}
.lform form{background:#fff;color:var(--ink);border-radius:18px;box-shadow:0 24px 60px rgba(22,23,15,.08);padding:28px}
.lform form .s{color:var(--hot)}
.lform form label{color:var(--mute)}
.lform form input,.lform form textarea{background:#f6f4ee;border:1px solid var(--line);color:var(--ink);border-radius:10px}
.lform form button{background:var(--ink);color:var(--paper);border-radius:12px}
@media (max-width:900px){.hh,.pair{grid-template-columns:1fr;gap:36px}.strip{grid-template-columns:repeat(3,minmax(0,1fr))}.steps4{grid-template-columns:1fr 1fr}}
@media (max-width:640px){.strip{grid-template-columns:1fr 1fr}.svcs,.steps4{grid-template-columns:1fr}.svc.hot,.svc.pale{grid-column:auto}.tabs button{padding:11px 13px;font-size:14px}.sbar{flex-wrap:wrap}}
"""

GOOGLE_TAG = (
    "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
    "gtag('js',new Date());(function(){try{var o=new URLSearchParams(location.search).get(\"optout\");"
    "if(o===\"1\"||(o!==\"0\"&&localStorage.getItem(\"bes.optout\")===\"1\"))return;}catch(e){}"
    "var s=document.createElement(\"script\");s.async=true;"
    f"s.src=\"https://www.googletagmanager.com/gtm.js?id={GTM_ID}\";document.head.appendChild(s);}})();</script>"
)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def text(html):
    """Plain text for meta tags and JSON-LD."""
    return unescape(re.sub(r"<[^>]+>", "", html))


def breadcrumbs(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": text(n), "item": f"{ORIGIN}{p}"}
        for i, (p, n) in enumerate(trail)]}


def mail_link():
    return f'<a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL else ""


def page(path, title, description, body, graph, current=None, image="/assets/og.jpg"):
    url = f"{ORIGIN}{path}"
    nav = "".join(
        f'<a href="{p}"' + (' aria-current="page"' if p == current else "") + f">{n}</a>" for p, n in PAGES_NAV)
    col1 = "".join(f'<a href="{p}">{n}</a>' for p, n in FOOTER_NAV[:6])
    col2 = "".join(f'<a href="{p}">{n}</a>' for p, n in FOOTER_NAV[6:])
    t, d = text(title), text(description)
    book_cur = ' aria-current="page"' if current == "/contact/" else ""
    return f"""<!doctype html>
<html lang="en-GB">
<head>
{GOOGLE_TAG}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(t)}</title>
<meta name="description" content="{escape(d)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{escape(t)}">
<meta property="og:description" content="{escape(d)}">
<meta property="og:image" content="{ORIGIN}{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/InstrumentSerif-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/Archivo.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
{ld({"@context": "https://schema.org", "@graph": [BUSINESS] + graph})}
<script defer src="/assets/js/track.js"></script>
<script defer src="/assets/js/enquiry.js"></script>
</head>
<body>
<header><div class="wrap">
<a class="brand" href="/">Bes<span>automation for small businesses</span></a>
<nav class="nav">{nav}</nav>
<a class="pill" href="/contact/"{book_cur}>Book a free call <span aria-hidden="true">↗</span></a>
<details class="menu"><summary>Menu</summary><nav>{nav}<a href="/contact/">Book a free call ↗</a></nav></details>
</div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<div class="fcols">
<div class="fabout"><b>Bes</b><p>Automation for small businesses. Based in Leeds, working across the UK.</p>
<a class="pill" href="/contact/">Book a free call <span aria-hidden="true">↗</span></a></div>
<nav>{col1}</nav><nav>{col2}</nav>
</div>
<div class="fbase"><span>Built by hand · © {date.today().year} Besfort Hyseni</span>{mail_link()}</div>
<div class="fword" aria-hidden="true">Bes</div>
</div></footer>
</body>
</html>
"""


def crumbs(trail):
    parts = [f'<a href="{p}">{n}</a>' for p, n in trail[:-1]] + [trail[-1][1]]
    return f'<p class="crumbs">{" / ".join(parts)}</p>'


def cards(items):
    return '<div class="cards">' + "".join(
        f'<div class="card"><div class="n">{i:02d}</div><h3>{h}</h3><p>{p}</p></div>'
        for i, (h, p) in enumerate(items, 1)) + "</div>"


def case_cards(slugs):
    out = []
    for s in slugs:
        c = CASE[s]
        out.append(
            f'<a class="case" href="/work/{s}/"><div class="shot"><img src="/assets/screenshots/{c["image"]}" '
            f'alt="{escape(c["alt"])}" width="{c["w"]}" height="{c["h"]}" loading="lazy"></div>'
            f'<h3>{c["title"]}</h3><p>{c["short"]}</p><div class="label">{c["category"]} →</div></a>')
    return '<div class="cases">' + "".join(out) + "</div>"


def steps_block():
    return ('<section><div class="label"><span>How it works</span><span>04 steps</span></div>'
            + cards(STEPS) + "</section>")


def book_block(heading="Book a free 15-minute call"):
    email = f"<p>Prefer email? {mail_link()}</p>" if EMAIL else ""
    return f"""<section id="book">
<div class="label"><span>Get in touch</span><span>Reply within two working days</span></div>
<div class="book-wrap">
<div class="prose"><h2>Tell me which part is <em>eating your time.</em></h2>
<p>Orders, bookings, follow-ups, spreadsheets — whatever you're doing by hand every week, tell me about it. I'll reply within two working days to set up a free 15-minute call.</p>
{email}</div>
<form data-enquiry>
<div class="t">{heading}</div>
<div class="s">Tell me a little and I'll reply with times</div>
<label>Your name<input name="name" type="text" autocomplete="name"></label>
<label>Business<input name="business" type="text" autocomplete="organization"></label>
<label>Email or phone *<input name="contact" type="text" required autocomplete="email"></label>
<label>What's taking up your time? *<textarea name="message" rows="4" required></textarea></label>
<input class="hp" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
<button type="submit">Send <span>→</span></button>
<p data-enquiry-status></p>
</form>
</div>
</section>"""


def faq_block(faq):
    return ('<section><div class="label"><span>Questions</span><span>' + f"{len(faq):02d}" + "</span></div>"
            + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq) + "</section>")


def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": text(q), "acceptedAnswer": {"@type": "Answer", "text": text(a)}}
        for q, a in faq]}


NAMES = {l["path"]: l["nav"] for l in LANDINGS}
NAMES.update({"/work/": "Case studies"})
NAMES.update({f"/work/{c['slug']}/": c["title"] for c in CASES})


def landing(l):
    trail = [("/", "Home"), (l["path"], l["nav"])]
    body = [crumbs(trail), f'<p class="eyebrow">{l["eyebrow"]}</p>', f'<h1>{l["h1"]}</h1>',
            f'<p class="lede">{l["lede"]}</p>',
            '<div class="ctas"><a class="cta" href="#book">Book a free 15-min call →</a>'
            '<a class="cta alt" href="/work/">See what I\'ve automated →</a></div>']
    for h, html, items in l["sections"]:
        body.append(f'<section><h2>{h}</h2><div class="prose">{html}</div>{cards(items) if items else ""}</section>')
    if l.get("services"):
        body.append('<section><div class="label"><span>What I automate</span><span>06 areas</span></div>'
                    + cards(SERVICES) + "</section>")
    if l.get("leeds_cases"):
        body.append('<section><div class="label"><span>Built for Leeds businesses</span><span>02</span></div>'
                    + case_cards(["birria-birria", "abode-email-support"]) + "</section>")
    if l.get("feature"):
        c = CASE[l["feature"]]
        body.append(
            f'<section><div class="label"><span>{l["feature_title"]}</span><span>Case study</span></div>'
            f'<div class="feature"><div class="shot"><img src="/assets/screenshots/{c["image"]}" alt="{escape(c["alt"])}" '
            f'width="{c["w"]}" height="{c["h"]}" loading="lazy"></div><div class="prose"><h3>{c["title"]}</h3>'
            f'<p>{c["summary"]}</p><p>{c["impact"]}</p><p><a class="cta" href="/work/{c["slug"]}/">Read the case study →</a></p>'
            f"</div></div></section>")
    body.append(steps_block())
    h, html = l["why"]
    body.append(f'<section><h2>{h}</h2><div class="prose">{html}</div></section>')
    if not l.get("leeds_cases"):
        body.append('<section><div class="label"><span>Proof — running for clients</span><span>04 systems</span></div>'
                    + case_cards([c["slug"] for c in CASES]) + "</section>")
    body.append(faq_block(l["faq"]))
    body.append('<section><div class="label"><span>Related</span><span></span></div><div class="related">'
                + "".join(f'<a class="cta alt" href="{p}">{NAMES[p]} →</a>' for p in l["related"]) + "</div></section>")
    body.append(book_block())
    graph = [
        {"@type": "Service", "@id": f"{ORIGIN}{l['path']}#service", "name": text(l["h1"]),
         "serviceType": l["service"], "description": text(l["description"]), "provider": {"@id": f"{ORIGIN}/#business"},
         "areaServed": BUSINESS["areaServed"], "url": f"{ORIGIN}{l['path']}"},
        faq_ld(l["faq"]), breadcrumbs(trail)]
    return page(l["path"], l["title"], l["description"], "\n".join(body), graph, current=l["path"])


def case_page(c, nxt):
    path = f"/work/{c['slug']}/"
    trail = [("/", "Home"), ("/work/", "Case studies"), (path, c["title"])]
    live = (f'<div><b>Live</b><a href="{c["live"]}" rel="noopener">{c["live"].split("//")[1].strip("/")} ↗</a></div>'
            if c["live"] else "<div><b>Live</b>Private</div>")
    steps = "".join(f"<li><span>{s}</span></li>" for s in c["steps"])
    fit = (f'<section><div class="label"><span>Built on what they already used</span><span></span></div>'
           f'<div class="prose"><p>{c["fit"]}</p></div></section>' if c.get("fit") else "")
    body = f"""{crumbs(trail)}
<p class="eyebrow">Case study · {c["category"]}{" · " + c["place"] if c["place"] else ""}</p>
<h1>{c["title"]}</h1>
<p class="lede">{c["summary"]}</p>
<div class="meta"><div><b>Role</b>{c["role"]}</div><div><b>Stack</b>{c["stack"]}</div><div><b>Status</b>Running</div>{live}</div>
<figure class="figure"><div class="shot"><img src="/assets/screenshots/{c["image"]}" alt="{escape(c["alt"])}" width="{c["w"]}" height="{c["h"]}"></div>
<figcaption>{escape(c.get("caption", c["alt"]))}</figcaption></figure>
<section><div class="label"><span>01 — The problem</span><span></span></div><div class="prose"><p>{c["problem"]}</p></div></section>
<section><div class="label"><span>02 — The system</span><span></span></div><ol class="steps">{steps}</ol></section>
<section><div class="label"><span>03 — The impact</span><span></span></div><p class="impact">{c["impact"]}</p></section>
{fit}
<section><div class="label"><span>Next case study</span><span></span></div>
<p><a class="cta" href="/work/{nxt["slug"]}/">{nxt["title"]} →</a></p>
<div class="related"><a class="cta alt" href="/business-automation/">Business automation →</a><a class="cta alt" href="/ai-automation-agency/">AI automation →</a><a class="cta alt" href="/n8n-automation/">n8n automation →</a></div></section>
{book_block("Want something like this?")}"""
    graph = [
        {"@type": "Article", "@id": f"{ORIGIN}{path}#article", "headline": text(f'{c["title"]}: {c["short"]}'),
         "description": text(c["summary"]), "image": f'{ORIGIN}/assets/screenshots/{c["image"]}',
         "datePublished": "2026-11-25", "dateModified": TODAY,
         "author": {"@id": f"{ORIGIN}/#besfort"}, "publisher": {"@id": f"{ORIGIN}/#business"},
         "mainEntityOfPage": f"{ORIGIN}{path}"},
        breadcrumbs(trail)]
    return page(path, c["meta_title"], c["summary"], body, graph, current="/work/",
                image=f'/assets/screenshots/{c["image"]}')


def work_index():
    trail = [("/", "Home"), ("/work/", "Case studies")]
    body = (crumbs(trail) + '<p class="eyebrow">Case studies</p><h1>Four builds, all <em>running for clients.</em></h1>'
            '<p class="lede">A restaurant ordering queue, an AI customer-support inbox, a blood-test dashboard and a '
            'trading signals tool — each one replacing a manual job with a system that runs itself.</p>'
            '<section>' + case_cards([c["slug"] for c in CASES]) + "</section>" + steps_block() + book_block())
    graph = [{"@type": "CollectionPage", "@id": f"{ORIGIN}/work/#page", "name": "Automation case studies",
              "hasPart": [{"@id": f"{ORIGIN}/work/{c['slug']}/#article"} for c in CASES]}, breadcrumbs(trail)]
    return page("/work/", "Automation Case Studies | Bes",
                "Four automation systems running for clients: a restaurant ordering queue, an AI customer-support "
                "inbox, a blood-test dashboard and a trading signals tool.", body, graph, current="/work/")


# ------------------------------------------------------------ the bold pages

PROCESSES = [
    {"id": "emails", "job": "Answering the same emails", "after": "Sorted and answered for you",
     "slow": "Every email read and answered by hand. Busy days mean slow replies.",
     "auto": "Each email is read, sorted and answered from your own policies. Anything involving money or "
             "judgement waits for your yes.", "case": "abode-email-support"},
    {"id": "orders", "job": "Orders and bookings", "after": "One queue, confirmed automatically",
     "slow": "Orders arrive by website, DMs and phone, and get pieced together on a busy night.",
     "auto": "Every channel lands in one live queue, and customers get confirmations on their own.",
     "case": "birria-birria"},
    {"id": "chasing", "job": "Chasing payments and replies", "after": "Reminders go out on their own",
     "slow": "Remembering who hasn't paid or replied, and chasing them one by one.",
     "auto": "Reminders and follow-ups go out on schedule, in your tone, and stop the moment they reply.",
     "case": None},
    {"id": "data", "job": "Copying data between apps", "after": "Type it once, it's everywhere",
     "slow": "The same details typed into a spreadsheet, a CRM and an invoice.",
     "auto": "Enter it once and your tools stay in sync.", "case": None},
    {"id": "reports", "job": "End-of-week reports", "after": "Live numbers, any time",
     "slow": "Rebuilding the same spreadsheet every Friday.",
     "auto": "A live dashboard fed straight from the tools you already use.", "case": "blood-testing-panel"},
    {"id": "after-hours", "job": "Messages after hours", "after": "Handled at 3am, urgent ones to your phone",
     "slow": "Messages wait until morning, even the urgent ones.",
     "auto": "Routine questions answered at any hour. Anything urgent goes straight to your phone.",
     "case": None},
]

BUSINESS_TYPES = [
    ("Restaurants and takeaways", "Orders from every channel, bookings, review requests."),
    ("Letting and estate agents", "Tenant emails, maintenance jobs, viewings, landlord updates."),
    ("Nurseries and childcare", "Parent emails, absences, enquiries and the waiting list."),
    ("Salons and clinics", "Bookings, reminders, no-shows and rebooking."),
    ("Trades", "Quotes, job scheduling, invoices and chasing payment."),
    ("Online shops", "Order updates, returns, stock alerts and customer questions."),
]

TOOLS = ["Outlook", "Gmail", "Microsoft 365", "Google Workspace", "Excel", "Google Sheets", "WhatsApp", "Telegram",
         "Your website", "Card payments", "Booking systems", "Most tools with an API"]

THREE = [("Free 15-min call", "Tell me what's slowing you down."),
         ("Fixed price", "A clear plan and price, agreed before any work starts."),
         ("Built and running", "Set up on your tools, then looked after as you grow.")]


def closer(heading="What's eating <em>your week?</em>", line="One line is enough. I'll reply within two "
           "working days to set up a free 15-minute call."):
    email = f"<p>Or email {mail_link()}</p>" if EMAIL else ""
    return f"""<section class="bleed dark" id="book"><div class="closer">
<div><h2 class="big2">{heading}</h2><p>{line}</p>{email}</div>
<form data-enquiry>
<div class="t">Book a free 15-minute call</div>
<div class="s">Tell me a little and I'll reply with times</div>
<label>Your name<input name="name" type="text" autocomplete="name"></label>
<label>Business<input name="business" type="text" autocomplete="organization"></label>
<label>Email or phone *<input name="contact" type="text" required autocomplete="email"></label>
<label>What's taking too long? *<textarea name="message" rows="3" required></textarea></label>
<input class="hp" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
<button type="submit">Send <span>→</span></button>
<p data-enquiry-status></p>
</form></div></section>"""


def three_block(heading="Three steps. <em>No jargon.</em>", link=True):
    items = "".join(f"<div><i>{i}</i><b>{h}</b><p>{p}</p></div>" for i, (h, p) in enumerate(THREE, 1))
    more = '<p class="more"><a href="/how-it-works/">How it works →</a></p>' if link else ""
    return f'<section><h2 class="big2">{heading}</h2><div class="three">{items}</div>{more}</section>'


TAGS = {"emails": "Outlook · Gmail · AI replies", "orders": "Website · Instagram DMs · Phone",
        "chasing": "Invoices · Reminders · Follow-ups", "data": "Spreadsheets · CRMs · Invoices",
        "reports": "Dashboards · Weekly summaries", "after-hours": "Auto-replies · Urgent alerts"}

SHOWCASE = [
    ("Inbox", "abode-email-support", "Abode · AI email inbox", "Customer emails sorted and answered, on Outlook"),
    ("Orders", "birria-birria", "Birria Birria · order queue", "Website, DMs and walk-ups in one live list"),
    ("Dashboards", "blood-testing-panel", "Blood test panel · dashboard", "Lab exports turned into a readable view (demo data)"),
]

HOME_FAQ = [
    ("Can it work with the tools I already use?", "Yes, that's the default. Outlook or Gmail, Excel or Google Sheets, "
     "your website and your phone. Nothing to switch, nothing new to learn."),
    ("Will it reply to customers without me checking?", "Only where you're comfortable. Anything involving money or "
     "a judgement call waits for your yes, on your phone."),
]


def home():
    tabs = "".join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}">{t}</button>'
                   for i, (t, *_rest) in enumerate(SHOWCASE))
    imgs = "".join(f'<img src="/assets/screenshots/{CASE[slug]["image"]}" alt="{escape(CASE[slug]["alt"])}" '
                   f'width="{CASE[slug]["w"]}" height="{CASE[slug]["h"]}"{" class=\"on\"" if i == 0 else " loading=\"lazy\""}>'
                   for i, (_t, slug, *_r) in enumerate(SHOWCASE))
    data = json.dumps([{"t": title, "s": sub, "u": f"/work/{slug}/"} for _t, slug, title, sub in SHOWCASE])
    strip = "".join(f'<a href="/what-i-automate/#{p["id"]}">{p["job"]}</a>' for p in PROCESSES)
    svcs = []
    for i, p in enumerate(PROCESSES):
        cls = " hot" if i == 0 else (" pale" if i == len(PROCESSES) - 1 else "")
        svcs.append(f'<a class="svc{cls}" href="/what-i-automate/#{p["id"]}"><div><h3>{p["job"]}</h3><p>{p["after"]}.</p></div>'
                    f'<small>{TAGS[p["id"]]}</small><i aria-hidden="true">↗</i></a>')
    steps4 = "".join(f"<div><h3>{h}</h3><p>{t}</p></div>" for h, t in STEPS)
    faqs = HOME_FAQ + HOW_FAQ[:3]
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faqs)
    b = CASE["birria-birria"]
    body = f"""<div class="hh">
<div>
<h1>Scale the business.<br><span>Let tech run the operations.</span></h1>
<div class="lines"><p>Built around your business.</p><p>Running on the tools you already use.</p></div>
<p class="small">Emails, bookings, orders, invoices and reports, automated. So you can grow without hiring.</p>
<div class="hbtns"><a class="pill lg" href="/contact/">Book a free 15-min call <span aria-hidden="true">↗</span></a>
<a class="go" href="/work/abode-email-support/">See the latest build <span aria-hidden="true">↗</span></a></div>
<p class="note">Work directly with Bes. Based in Leeds, working with businesses across the UK.</p>
</div>
<div data-show>
<div class="tabs" role="tablist">{tabs}</div>
<div class="frame"><div class="screen">{imgs}</div>
<div class="sbar"><div><b data-t></b><small data-s></small></div><div class="ctrl"><button type="button" data-pause>Pause</button><button type="button" data-next>Next ↗</button></div></div>
<div class="sfoot"><span data-n>1 / {len(SHOWCASE)}</span><a data-u href="/work/">Open case study ↗</a></div></div>
<div class="under"><span>Simple on the surface. Serious systems underneath.</span><a href="/work/">All case studies</a></div>
</div>
</div>
<nav class="strip" aria-label="What I automate">{strip}</nav>

<section class="bleed bd"><div class="pair">
<div><h2 class="h2b">Birria Birria.</h2>
<div class="lines2"><p>A Leeds restaurant.</p><p>One live order queue.</p></div>
<p>Website orders, Instagram DMs and walk-ups used to arrive in three places at once. Now they land in one prep queue the kitchen can trust on a busy night.</p>
<div class="chips"><span>Online ordering</span><span>Instagram DMs</span><span>Live prep queue</span><span>End-of-day totals</span></div>
<div class="hbtns"><a class="pill" href="/work/birria-birria/">Read the case study <span aria-hidden="true">↗</span></a>
<a class="go" href="{b["live"]}" rel="noopener">Visit the live site <span aria-hidden="true">↗</span></a></div></div>
<div><div class="shot2"><img src="/assets/screenshots/{b["image"]}" alt="{escape(b["alt"])}" width="{b["w"]}" height="{b["h"]}" loading="lazy"></div>
<p class="cap2">Real client work · Leeds</p></div>
</div></section>

<section class="bleed bd">
<div class="head2"><h2 class="h2b">One job.<br>Or the whole operation.</h2>
<div><p>You don't need everything at once. Start with the job that eats your week, then connect more when it makes sense.</p>
<p style="margin-top:14px"><a class="go" href="/what-i-automate/">Find your starting point <span aria-hidden="true">↗</span></a></p></div></div>
<div class="svcs">{"".join(svcs)}</div>
</section>

<section class="bleed br"><div class="pair">
<div><h2 class="h2b">Your tools.<br>Working together.</h2>
<p>Your inbox, spreadsheets, website and phone already hold everything. I connect them, so work moves on its own instead of waiting for you.</p>
<div class="tchips">{"".join(f"<span>{t}</span>" for t in TOOLS[:8])}</div>
<a class="go" href="/how-it-works/">How it works <span aria-hidden="true">↗</span></a></div>
<div class="flow"><small>An example of a connected job</small>
<div><b>Enquiry arrives</b><span>From your website, email or Instagram.</span></div>
<div><b>Details saved</b><span>The customer goes straight into your sheet or CRM.</span></div>
<div><b>Reply sent</b><span>An instant, personal reply in your tone.</span></div>
<div><b>Follow-up booked</b><span>A reminder goes out if they don't reply.</span></div>
<p>Illustrative. Every build is shaped around your own tools.</p></div>
</div></section>

<section class="bleed bl">
<div class="head2"><h2 class="h2b">Real systems.<br>Already running.</h2>
<p>Each one replaced a job someone used to do by hand.</p></div>
{case_cards(["birria-birria", "abode-email-support", "blood-testing-panel"])}
<p class="more"><a href="/work/">All case studies →</a></p>
</section>

<section class="bleed bd">
<h2 class="h2b">From first call<br>to a system that runs.</h2>
<div class="steps4">{steps4}</div>
</section>

<section class="bleed bl"><div class="pair">
<div><h2 class="h2b">Work directly<br>with Bes.</h2>
<p>No account managers and no hand-offs. I find the repetitive work in your business, build the system that replaces it, and put a clean screen on the front so you can see it working.</p>
<div class="who"><img src="/assets/screenshots/portrait.jpg" alt="Besfort Hyseni" width="900" height="900" loading="lazy"><div><b>Besfort Hyseni</b><span>Designs, builds and looks after every system</span></div></div>
<p><a class="go" href="/about/">More about me <span aria-hidden="true">↗</span></a></p></div>
<div class="card2"><h3>Your project,<br>clearly set out.</h3><ol>
<li><b>A written plan and a fixed price</b><span>What gets automated and what it costs, agreed before work starts.</span></li>
<li><b>A test on your real data</b><span>You see it handle your own emails, orders or sheets before it goes live.</span></li>
<li><b>A handover you can follow</b><span>How it works, what to watch, and support as you grow.</span></li></ol></div>
</div></section>

<section class="bleed bd faq2">
<h2 class="h2b">A few useful answers.</h2>
<div style="margin-top:30px">{faq}</div>
</section>

<section class="bleed bl lform" id="book"><div class="pair" style="align-items:start">
<div class="talk"><h2 class="h2b">Tell me what's<br>taking too long.</h2>
<ol><li><em>01</em><span>Tell me about the job, in a line or two.</span></li>
<li><em>02</em><span>We talk it through on a free 15-minute call.</span></li>
<li><em>03</em><span>You get a plan and a fixed price. No obligation.</span></li></ol>
<p class="note">I reply within two working days.{(" Or email " + mail_link() + ".") if EMAIL else ""}</p></div>
<form data-enquiry>
<div class="t">Book a free 15-minute call</div>
<div class="s">Tell me a little and I'll reply with times</div>
<label>Your name<input name="name" type="text" autocomplete="name"></label>
<label>Business<input name="business" type="text" autocomplete="organization"></label>
<label>Email or phone *<input name="contact" type="text" required autocomplete="email"></label>
<label>What's taking too long? *<textarea name="message" rows="3" required></textarea></label>
<input class="hp" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
<button type="submit">Send <span>→</span></button>
<p data-enquiry-status></p>
</form>
</div></section>
<script>
{{
const box = document.querySelector('[data-show]'), slides = {data};
const tabs = [...box.querySelectorAll('[role=tab]')], imgs = [...box.querySelectorAll('.screen img')];
const q = (s) => box.querySelector(s), pauseBtn = q('[data-pause]');
let i = 0, timer = null;
const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function show(n) {{
  i = (n + slides.length) % slides.length;
  imgs.forEach((im, k) => im.classList.toggle('on', k === i));
  tabs.forEach((t, k) => t.setAttribute('aria-selected', k === i ? 'true' : 'false'));
  q('[data-t]').textContent = slides[i].t; q('[data-s]').textContent = slides[i].s;
  q('[data-n]').textContent = (i + 1) + ' / ' + slides.length; q('[data-u]').href = slides[i].u;
}}
function play() {{ stop(); timer = setInterval(() => show(i + 1), 5000); pauseBtn.textContent = 'Pause'; }}
function stop() {{ clearInterval(timer); timer = null; pauseBtn.textContent = 'Play'; }}
tabs.forEach((t, k) => t.addEventListener('click', () => {{ show(k); stop(); }}));
q('[data-next]').addEventListener('click', () => {{ show(i + 1); if (timer) play(); }});
pauseBtn.addEventListener('click', () => (timer ? stop() : play()));
show(0);
if (still) stop(); else play();
}}
</script>"""
    graph = [{"@type": "WebSite", "@id": f"{ORIGIN}/#website", "url": f"{ORIGIN}/", "name": "Bes",
              "publisher": {"@id": f"{ORIGIN}/#business"}}, faq_ld(faqs)]
    return page("/", "Bes | Automation for Small Businesses in the UK",
                "Scale the business and let tech run the operations. Emails, bookings, orders, invoices and reports "
                "automated on the tools you already use. Book a free 15-minute call.", body, graph, current="/")


def automate_page():
    trail = [("/", "Home"), ("/what-i-automate/", "What I automate")]
    rows = []
    for p in PROCESSES:
        ex = (f'<a href="/work/{p["case"]}/">See it running: {CASE[p["case"]]["title"]} →</a>' if p["case"] else "")
        rows.append(f'<div class="prow" id="{p["id"]}"><h3>{p["job"]}</h3>'
                    f'<div><small>The slow way</small><p>{p["slow"]}</p></div>'
                    f'<div><small>Automated</small><p class="now">{p["auto"]}</p>{ex}</div></div>')
    types = "".join(f"<div><b>{h}</b><p>{t}</p></div>" for h, t in BUSINESS_TYPES)
    body = f"""{crumbs(trail)}<div class="hero" style="padding-top:28px">
<h1 class="big">If it's repetitive,<br><span class="hl">it can run itself.</span></h1>
<p class="sub">The jobs I take off small businesses most often, built on the tools you already use.</p></div>
<section><div class="rows">{"".join(rows)}</div></section>
<section><h2 class="big2">Who it's <em>for.</em></h2><div class="types">{types}</div>
<p class="more">Don't see yours? <a href="/contact/">Tell me what takes too long →</a></p></section>
{closer()}"""
    graph = [{"@type": "Service", "@id": f"{ORIGIN}/what-i-automate/#service", "name": "Small business automation",
              "serviceType": "Business process automation", "provider": {"@id": f"{ORIGIN}/#business"},
              "areaServed": BUSINESS["areaServed"], "url": f"{ORIGIN}/what-i-automate/"}, breadcrumbs(trail)]
    return page("/what-i-automate/", "What I Automate for Small Businesses | Bes",
                "Customer emails, orders and bookings, chasing payments, data entry, reports and after-hours "
                "messages: the slow jobs I automate for UK small businesses.", body, graph, current="/what-i-automate/")


HOW_FAQ = [
    ("How much does it cost?", "Every project gets a fixed price after the free call. You agree it before any work starts."),
    ("How long does it take?", "It depends on the job. You'll get a plan with timings before anything is built."),
    ("Do I need to be technical?", "No. You tell me how things work today; I handle the rest and show you how it runs."),
    ("What tools does it work with?", "Most things with an inbox or an API: Gmail and Outlook, Google Sheets, website "
     "forms, payment providers, WhatsApp and Telegram alerts, and more. I build in n8n, which connects to hundreds of apps."),
    ("Do you only work in Leeds?", "No. I'm based in Leeds and work with businesses across the UK, remotely."),
]


def how_page():
    trail = [("/", "Home"), ("/how-it-works/", "How it works")]
    control = "".join(f"<li>{x}</li>" for x in [
        "Anything involving money or a judgement call waits for your yes, on your phone.",
        "Every automation is a workflow you can open and follow, not a black box.",
        "It only sees what you connect it to, and you can switch it off any time.",
        "After launch I keep an eye on it and adjust it as you grow."])
    body = f"""{crumbs(trail)}<div class="hero" style="padding-top:28px">
<h1 class="big">Three steps.<br><span class="hl">No jargon.</span></h1>
<p class="sub">From a 15-minute call to a system running in your business.</p></div>
{three_block(heading="Here's the <em>whole process.</em>", link=False)}
<section><h2 class="big2">You stay <em>in control.</em></h2><ul class="ticks">{control}</ul></section>
{faq_block(HOW_FAQ)}
{closer()}"""
    return page("/how-it-works/", "How It Works | Bes, Automation for Small Businesses",
                "A free 15-minute call, a fixed price agreed upfront, then your automation built on your own tools "
                "and looked after as you grow.", body, [faq_ld(HOW_FAQ), breadcrumbs(trail)], current="/how-it-works/")


def about_page():
    trail = [("/", "Home"), ("/about/", "About")]
    body = f"""{crumbs(trail)}<div class="hero" style="padding-top:28px">
<h1 class="big">I'm Bes.<br><span class="hl">I build the systems.</span></h1></div>
<div class="me"><img src="/assets/screenshots/portrait.jpg" alt="Besfort Hyseni" width="900" height="900">
<div><p>I find the repetitive work in a business and replace it with systems that run themselves. Then I put a clean screen on the front, so you can see it working.</p>
<p>One person, from the first call to the thing running in your business. No account managers, no hand-offs.</p>
<p>Based in Leeds, working with small businesses across the UK.</p></div></div>
<section><h2 class="big2">What I <em>work with.</em></h2>{cards([
        ("Automation", "n8n workflows and AI agents that read, sort, reply and route."),
        ("Your tools", "Gmail and Outlook, Google Sheets, forms, payments, WhatsApp and Telegram."),
        ("Websites and dashboards", "Built by hand and wired into your systems, so you can see everything working.")])}</section>
{closer(heading="Let's find the hours <em>you're losing.</em>")}"""
    graph = [{"@type": "ProfilePage", "@id": f"{ORIGIN}/about/#page", "mainEntity": {"@id": f"{ORIGIN}/#besfort"}},
             breadcrumbs(trail)]
    return page("/about/", "About Bes | Automation Developer in Leeds",
                "Besfort Hyseni builds automations and the screens in front of them for UK small businesses, from "
                "the first call to the system running.", body, graph, current="/about/",
                image="/assets/screenshots/portrait.jpg")


def contact_page():
    trail = [("/", "Home"), ("/contact/", "Contact")]
    tips = "".join(f"<li>{x}</li>" for x in ["What the job is", "Roughly how often it happens",
                                              "Which tools you use for it today"])
    body = f"""{crumbs(trail)}<div class="hero" style="padding-top:28px">
<h1 class="big">What's eating<br><span class="hl">your week?</span></h1>
<p class="sub">Tell me in a line or two. I'll reply within two working days to set up a free 15-minute call.</p></div>
<section><h2 class="big2">Worth <em>mentioning.</em></h2><ul class="ticks">{tips}</ul></section>
{closer(heading="Book a free <em>15-minute call.</em>", line="No jargon, no obligation, and the price is agreed before any work starts.")}"""
    return page("/contact/", "Contact | Book a Free 15-Minute Call | Bes",
                "Tell me which job is taking too long and I'll reply within two working days to set up a free "
                "15-minute call.", body, [breadcrumbs(trail)], current="/contact/")


def write(path, content):
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(out, ROOT))


def main():
    urls = []
    for path, build in [("/", home), ("/what-i-automate/", automate_page), ("/how-it-works/", how_page),
                        ("/about/", about_page), ("/contact/", contact_page)]:
        write(path, build())
        urls.append(path)
    for l in LANDINGS:
        write(l["path"], landing(l))
        urls.append(l["path"])
    write("/work/", work_index())
    urls.append("/work/")
    for i, c in enumerate(CASES):
        write(f"/work/{c['slug']}/", case_page(c, CASES[(i + 1) % len(CASES)]))
        urls.append(f"/work/{c['slug']}/")

    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{ORIGIN}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
          + "</urlset>\n")
    write("/robots.txt", "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\n\n"
          f"Sitemap: {ORIGIN}/sitemap.xml\n")
    contact = f"- Enquiries: the form on any page{', or ' + EMAIL if EMAIL else ''}"
    lines = [
        "# Bes — automation for small businesses",
        "",
        "> Besfort Hyseni (Bes) builds automations for UK small businesses: AI customer-email inboxes, order and "
        "booking pipelines, follow-ups, reporting dashboards and the websites wired into them, mostly in n8n. "
        "Every project starts with a free 15-minute call and a price agreed before work starts.",
        "",
        "## Start here",
        f"- [Home]({ORIGIN}/): scale the business, let tech run the operations.",
        f"- [What I automate]({ORIGIN}/what-i-automate/): " + "; ".join(text(p["job"]) for p in PROCESSES) + ".",
        f"- [How it works]({ORIGIN}/how-it-works/): free 15-minute call, fixed price, built and looked after.",
        f"- [About]({ORIGIN}/about/): Besfort Hyseni, based in Leeds.",
        "",
        "## Services",
    ] + [f"- [{text(l['title']).split(' | ')[0]}]({ORIGIN}{l['path']}): {text(l['description'])}" for l in LANDINGS] + [
        "",
        "## Case studies",
    ] + [f"- [{text(c['title'])}]({ORIGIN}/work/{c['slug']}/): {text(c['summary'])}" for c in CASES] + [
        "",
        "## Contact",
        contact,
        f"- Home: {ORIGIN}/",
        "",
    ]
    write("/llms.txt", "\n".join(lines))


if __name__ == "__main__":
    main()
