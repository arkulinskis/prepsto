# Prepsto

Prepsto is a customer-feedback plug-in. A creator (anyone with a website or app) makes a **feedback link**; dropping it on their site as a link or one script tag gives their users a clean feedback panel. The creator then triages everything on prepsto.com and turns it into **user stories** with supporting comments and the client's own words, exported to Markdown, Gherkin, Jira, CSV or an AI-ready JSON bundle. Text analysis is a built-in rules engine today, built to be swapped for AI. Members can also let **Claude** (or any script) read and work their tickets through an API key. Built on [Anvil](https://anvil.works) as native Anvil Forms.

- **App repo:** github.com/arkulinskis/prepsto (branch `master`). Anvil pulls `master`.
- **Live:** https://prepsto.com (custom domain; not live yet, set up after the first publish).

## What it does

Keep this list current: it is the first thing read before every change.

**For people giving feedback (no account):**
- **The panel** (`#f/<code>`): kind chips (Bug / Idea / Praise / Question / Other, chosen per link), message, optional 1-5 stars,
  optional email, honeypot against bots, a thank-you screen. Phone-first. Rate-limited (12 per hour per browser session).
- **Embedded** (`#f/<code>/embed/<page url>`): the same panel filling a slide-in frame on the creator's site, with a close button.
- **Follow it (closed loop):** after sending, a private **tracking link** (`#t/<token>`, "Track my feedback" on the
  thank-you screen). It shows the steps Received → Under review → Planned → In progress → Done (or "Closed for now"), the
  priority the team gave it, the story it became ("On the plan") and how many others asked for the same thing, a timeline of
  every change and the team's public replies, and a box to add details or answer the team. The panel remembers each person's
  messages in their browser ("Your feedback · 3", with a dot for new updates). The demo has one at `#t/demo`.
- **The widget** (`assets/widget.js`, served at `https://prepsto.com/_/theme/widget.js`): one script tag adds a floating
  button (colour, label, left/right) that slides the panel in; `data-button="false"` + any `[data-prepsto-open]` element for
  your own button; `Prepsto.open()` / `Prepsto.close()`. No cookies, nothing loaded until opened.

**For creators (members):**
- **Overview** (`#home`): new / this week (vs last week) / average rating / stories, a 14-day chart, needs-attention list
  (new + urgent), latest feedback, sentiment split, feedback by kind, top themes, their links with copy buttons.
- **Inbox** (`#inbox`, `#inbox/tag/<tag>`): list with status tabs (Open, New, Reviewing, Planned, Done, Archived, All), filters
  (link, kind, tag, sort, starred) and search; select + bulk actions (status, tag, draft a story, delete); **Board** view
  (kanban New / Reviewing / Planned / Done with drag and drop). Filters and view are remembered.
- **Feedback drawer**: the message, who/when/page/device/rating, status and priority, tags (+ suggested tags), Insights
  (sentiment, urgency, theme, summary), star, link to a story or "Draft a story from this", team comments, similar feedback,
  archive, delete.
- **Updates for the sender** (in the drawer, marked *public*): the sender's timeline, "They last checked …", a reply box
  (they see it on their tracking page; a reply to a New message moves it to Reviewing), "Copy their tracking link" and "Email it
  to them" (a mailto: with the link). Status, priority, story links and story status (Ready / In progress / Shipped) are added
  to their timeline automatically. When the sender answers, the owner and the assignee get a bell notification and the inbox row
  says **Sender replied** until someone answers. Team comments stay private. Per link: "Let people follow their feedback" (on by default).
- **Stories** (`#stories`) and the **story editor** (`#story/<id>`): title, As a / I want / So that with a live sentence,
  acceptance criteria, priority, estimate, notes; client feedback (add / unlink), supporting comments; autosaves;
  "Redraft from feedback"; **Export**: Markdown, plain text, Gherkin, Jira markup, CSV, AI-ready JSON (copy or download).
  **Public roadmap card**: "Show on public roadmap" + an optional public note (280 characters) with a preview of the
  visitor's card. **Update everyone who asked (N)**: one message posted to every linked sender's tracking page (votes
  included), pre-filled from the status; then "Posted to N tracking pages · M left an email" with Copy emails / Open in my
  mail app (BCC). Prepsto sends no email. Note-less roadmap +1s collapse into one "N +1 votes" line.
- **Public roadmap + changelog** (`#r/<code>`, added 2026-11-20): switched on per link in Links ("Public roadmap", default
  off; a "Roadmap" install tab copies the address). Visitors see the link's public stories in the creator's colour:
  Considering (draft), Planned (ready), Building (in progress), Shipped (the changelog, dated, newest first); "N asked" on
  every card, "Updated 3 days ago", no target dates; columns on desktop, one stage at a time on a phone. **"+1 me too"**:
  no account; an optional note and email; it becomes a normal piece of feedback (tag `+1`) linked to the story, with its
  own tracking link ("You +1'd this · Track it"). Note-less votes stay out of the Inbox's Open list (a "+1 votes · N" chip
  shows them). The panel on such links shows "See what's planned" and, while someone types an idea that matches a public
  story, "Already on the roadmap" with "+1 this instead"; the tracking page links to the roadmap when its story is public.
  Demo: `#r/demo` (linked from the landing page).
- **Links** (`#links`, `#links/<id>`, `#links/new`): create and edit links (name, website, question, kinds in your order
  (the first is picked when the panel opens), colour, button text and side, thank-you text, rating/email on or off,
  open/closed, tracking on/off, public roadmap on/off), up to 100 per account with a live preview; install code tabs (script, link,
  own button, HTML link, roadmap); new code (rotates the public code), re-run insights, delete.
- **Team workspaces:** each link has its owner plus invited teammates (Links → Team card). The owner invites by email
  (the invite appears on the invitee's Overview and bell when they sign in with that email) and can copy an invite link
  (`#join/<token>`; Prepsto sends no email). Teammates triage, assign, comment and write stories; only the owner changes
  settings, the team or the code, deletes feedback or the link. Members can leave; the owner can remove people or cancel invites.
- **Assign + @mention:** assign feedback to a teammate ("Assigned to you" on the Overview, "Assigned to me" filter in the Inbox);
  type `@` in any comment (drawer or story) to mention a teammate.
- **Notification bell** (header): mentions, assignments, invitations, people joining; each opens what it's about
  (`#inbox/entry/<id>`, `#story/<id>`, `#join/<token>`); mark one or all read.
- **Starter sample:** every new member gets "Sample: Lumen Notes" (14 messages, 5 stories, marked public so turning the
  roadmap on shows a full one) to explore; deletable.

**Claude & API** (`#claude`, in the account menu and the profile):
- **API keys**: make a key with a name, what it may do (read always; update tickets and stories; reply to senders), which
  links it sees (all, or a chosen few) and when it expires (30 days, 90 days, 1 year, never). It's shown once; Prepsto keeps
  only a fingerprint. Revoke any time. Up to 10 active keys; 600 requests per 10 minutes each.
- **Recent activity**: the last requests made with your keys (when, which key, what, the answer).
- **Connect Claude**: download `prepsto.py` (one Python file: a command line and an MCP server) and the Claude Code skill;
  `python prepsto.py login`, then `claude mcp add prepsto -- python /path/to/prepsto.py mcp`. Command line:
  `tickets`, `show`, `claim`, `set`, `comment`, `reply`, `done`, `new` (file a ticket yourself), `stories`, `story`,
  `draft-story`, `links`, `whoami`.
- **HTTP API** at `https://prepsto.com/_/api/v1/` (`Authorization: Bearer psk_...`): `/me`, `/links`, `/tickets`
  (POST files a new ticket on one of your links: an idea or a bug you found), `/tickets/<id>` (+ `/comments`, `/replies`), `/stories`, `/stories/<id>?format=markdown` (+ `/comments`). A key acts with
  its owner's permissions at that moment, can't delete anything, and never sees senders' email addresses or tracking links.

**For everyone:** a landing page (with "Try the panel" on the demo link `#f/demo`), sign-up with email and password or Google, feedback through Prepsto ("Submit feedback" in the footer and menu opens its panel),
and the Privacy & Terms page (footer link, `#legal`).

**For admins** (`#admin`; your admin email (App Secret `admin_emails`) becomes an admin on first sign-in):
- **Feedback inbox:** feedback about Prepsto itself: New / Read / Done, private notes.
- **Links:** every feedback link with its owner and message count (team links included); close or reopen one (admins never see the feedback itself).
- **Users:** search, make admin, disable an account (which also stops their API keys).
- **Demo data:** the public demo link `#f/demo` ("Lumen Notes (demo)", owned by a demo account); remove or reload it.

## Paid plan ($9 a month, off until Stripe is set up)

Free: one site (feedback link) with the panel, tickets and user stories; the sample link doesn't count. Pro, $9 a month
($90 a year, 14-day trial): more sites, the public roadmap, new API keys (Claude Code CLI/MCP and scripts), and no
"Prepsto" link in the panel and on the roadmap. Only new actions are checked: links, roadmaps and API keys that already
exist keep working, so the panels in the other apps never change. Admins (the App Secret `admin_emails`) are always
unlocked; their panels keep the Prepsto link unless they buy a plan. It is **off until the App Secret
`stripe_secret_key` is set** (then everything is exactly as before). Checks: `Boards.save_board` (FREE_SITES, roadmap
switched on), `ApiKeys.create_api_key`, `Roadmap.branded` (panel + roadmap). Kit: `Subscriptions.py`,
`client_code/subscription.py`, prices in `server_code/subscriptions_config.py`; Admin -> Paid plans,
Profile -> Plan and billing. Integrations don't exist yet, so nothing is gated for them.
Setup: `APP_MAKER/money/lifetime/STRIPE_SETUP.md`.

## Setting it up in Anvil (once)

1. In the Anvil editor: **Create app → Clone from GitHub**, and paste `https://github.com/arkulinskis/prepsto`.
2. **Users** service: email + password and "Continue with Google", sign-up allowed (already set in `anvil.yaml`; check it).
3. Open the app in the editor. If it shows a **Schema Mismatch** alert, choose **"The schema of the source code is correct"** so Anvil creates the tables.
4. **Run** it and sign up with **your admin email** (App Secret `admin_emails`) straight away (that account becomes the admin).
5. **Publish** (Publish → public URL, or your own domain).

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Inter, JetBrains Mono, Space Grotesk |

**Built into the browser:** localStorage, Clipboard, File downloads (Blob).

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz).

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/prepsto/SKILL.md`. In short:

```
python tools/check.py                     # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/ui_test.py                # the real app in the Anvil App Server (Docker) + headless Chrome, the CLI/MCP test,
                                          #   phone width, admin, accessibility -> ALL UI TESTS PASSED  (--shots DIR, --stop)
git push origin forms                     # the native-Forms version lives on branch forms until it's merged into master
```

## Project layout

```
client_code/    startup, router, state, auth, px (Prepsto's words + badges), exports (story exports, shared with the API),
                Layouts (Shell, Bare), Pages, Components (FeedbackPanel), Dialogs (Drawer ...), Items (list rows)
server_code/    Accounts, Feedback, Admin, DemoData, Boards, Team, Inbox, Stories, Insights, Tracking, Samples,
                ApiKeys (API keys), ApiRoutes (the HTTP API), SchemaCheck, seo_routes, legal_server
theme/assets/   app.css, icons.css, app-kit.js, px.js, widget.js (the embeddable widget), prepsto-cli.py + prepsto-skill.md
                (Claude & API downloads), legal-kit.js, icons and pictures
tools/          check.py, assets.py, build_icons.py, ui_test.py + ui/ (flow, phone, admin, a11y, seed), testing/
```
