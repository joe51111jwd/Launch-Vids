# 01 • Feature launch video playbook

How we sell feature launch videos to smaller startups: who to target, which feature to pick, how to make the video without filming, how to post it, and how a founder's attention becomes a $5K–$10K job.

Status: DRAFT, 2026-12-16.

---

## 1. What we make

**A feature launch video is a short film about one product feature, told through the product itself.** Screens, UI motion, type, sound and 3D where it helps. No camera crew, no actors, no founder on screen.

| We make | We don't make |
| --- | --- |
| Launch videos for a single feature or release | Filmed brand films or live-action spots |
| Motion design and UI-driven product films | Founder-story or interview videos |
| Remakes of a startup's own feature announcement, done better | Anything that needs a shoot, a location or talent |
| Big-brand concept films as portfolio pieces (Google, Claude, Apple) | |

**Why this works for smaller startups.** Big launch video studios start around $70K, which is a real product budget for a seed-stage company. Most small startups announce features with a screen recording, a static image or a text post. We give them a launch that looks like a big company's, at **$5K–$10K** (target about $10K).

**Length and format.** Aim for 20–45 seconds, 16:9 for X, with a 9:16 cutdown when the founder posts to other feeds. The Whop Invest reference is about 37 seconds. Keep it readable on mute, because most X views start muted: the story has to work through type and UI alone.

**Style is open.** James: finding the right clients matters more than style, and any style is fine. Match the startup's own brand (colors, type, UI) before matching any reference.

---

## 2. Who to target

The client is a **small, recently funded startup that ships features people can see on screen, and whose founder posts those features on X.**

### Fit checklist (a good target ticks most of these)

1. **Early stage and recently funded.** Seed or small Series A in the last ~60 days. Money just arrived, and they need to show momentum to users and investors.
2. **Small team.** Founder-led marketing, no in-house motion designer or video team.
3. **Ships features often.** A new feature, integration or release every week or two. That means repeat work, not one video.
4. **The product shows well on screen.** Dashboards, editors, chat, calls, charts, mobile apps. If the feature can't be shown, it can't be filmed our way.
5. **Founder is active on X.** They post launches themselves, so they'll see a tag.
6. **Their current launch posts underperform.** Short clips or text posts with low views compared with the founder's following. That's the gap we fill.
7. **Budget in our range.** Won't pay ~$70K, could pay $5K–$10K. A seed of roughly $2M–$20M usually fits.

### Disqualifiers

- They already make strong launch videos in-house, or say their launches already do huge numbers.
- They already work with a launch video studio.
- Big raises or big teams that can afford a $70K studio or have their own creative team.
- The founder has gone quiet on X.
- The product has nothing visual to show.

### Where targets come from

- Funding news (seed and Series A announcements) from the last 60 days.
- Founders' own launch posts on X: look for frequent feature posts with weak video.
- Warm introductions. Legend, through Zach, is the current warm lead.

The ranked list is in [03-targets.md](03-targets.md).

---

## 3. How to pick the feature

One video, **one feature**. The feature is the story.

### Which feature

Pick in this order:

1. **Their newest feature** (shipped in the last ~14 days). It's fresh in the founder's mind and they want it seen.
2. **A feature they're teasing right now.** Making the launch before they post it is the strongest hook.
3. **A feature that launched quietly**, with a text post or a plain screen recording, even if it's a few weeks old.
4. **Their next obvious feature**, only if they've publicly hinted at it. Never invent a feature they haven't shown or announced.

### Feature scorecard

Score each candidate 0–2 on each line (template: [templates/feature-pick-scorecard.md](templates/feature-pick-scorecard.md)).

| Question | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Can it be shown on screen in under 5 seconds? | No | Partly | Yes, instantly |
| Is there a clear "before → after" or problem → result? | No | Some | Yes |
| Is it recent or teased? | Older than a month | This month | Last 2 weeks or teased |
| Did their own announcement underperform? | Strong launch | Average | Text or weak clip |
| Would the founder be proud to repost it? | Unlikely | Maybe | Yes |
| Is it accurate? Can we rebuild the UI from public info? | No | Needs guessing | Yes, public demo, docs or screenshots |

Pick the highest score. If accuracy scores 0, don't pick it: a wrong UI loses the founder's trust immediately.

### The one-sentence story

Before any design, write: **"[Feature] lets [who] [do what] [how much faster / better]."**
Example shape: "The LinkedIn Follower Extractor lets a sales rep pull a competitor's followers into a lead list in one click."
If you can't write that sentence from public information, you don't understand the feature well enough to animate it.

---

## 4. How to make it without filming

Everything comes from what the startup has already made public, plus motion, type, sound and 3D.

### Source material (public only)

- The founder's launch post and any clip or screenshots in it
- Their website, product pages, changelog, docs and public demo videos
- App Store / Chrome Web Store listings and screenshots
- Their brand: logo, colors, fonts, tone of their copy

Don't sign up for paid tiers, scrape private data, or show anything they haven't made public. If the real UI can't be rebuilt accurately from public sources, show the feature more abstractly (type, icons, simplified UI) rather than faking details.

### Tools already used in this repo

- **Blender (Cycles)** for 3D product shots and camera moves (Apple-Glass, KLIK).
- **Remotion** for code-driven UI motion, type and edits (VIDEOS-EVERY-DAY, Riff).
- **FFmpeg** for exports, crops and checks.
- Original music and sound design; keep music and effects as separate stems so the edit stays revisable.

### A simple structure for a 25–40 second feature film

| Time | Beat | What happens |
| --- | --- | --- |
| 0–3 s | **Hook** | The problem or the feature name, in big type or one striking UI moment. Must read on mute. |
| 3–8 s | **Setup** | Show where the user is before the feature. |
| 8–25 s | **The feature, working** | The real flow, step by step, with cursor or touch, UI responses, and short captions. This is the core. |
| 25–32 s | **Payoff** | The result: saved time, the output, the "after". |
| 32–40 s | **End card** | Product name or logo, feature name, and optionally one line. Hold long enough to read. |

This is a default, not a rule. Style is open.

### Style reference: "the whop vid" (not locked)

Whop's Whop Invest launch (Dec 14, about 37 s, motion design, music and sound, no voiceover). What it does, from its frames:

- Dark UI canvas with the product's real screens, cursor clicks and tab switches.
- Big kinetic type broken into short phrases ("You built it", "You earned it", "Invest it"), with one word in the brand accent color.
- Short inserts and notification cards to add pace.
- A payoff line ("From your first sale → to your first investment").
- Brand-color end cards ("Invest in your future", "Do more with your money") closing on the logo.

Use it as one option for pacing and type. Don't copy its artwork, and don't treat it as the house style.

### Quality bar (from James's reviews of the Apple Glass film)

These are James's own notes on that film. They carry over to any launch video:

- **Avoid cuts that feel like cuts.** He asked "why does it cut around so much" and said he wants it "strictly to be like a product and look like you're moving around." Prefer continuous moves and transitions that follow the UI.
- **Fades can feel cheap.** "The fade transitions just make it feel cheap."
- **Stay on beat.** "Idealy we shift the vid to be on beat."
- **End strong.** The ending "needs to end on a more powerful and statement piece ending." Land on the product and the name.
- **Self-critique to 10/10.** Review once with the sound off (does the story read on mute?), then with the mix.
- **Sharp details.** Text and UI must be crisp, not blurry.

### Before posting checklist

- [ ] Feature and UI match what the startup actually shipped
- [ ] No invented numbers, claims, customers or features
- [ ] Story reads with the sound off
- [ ] Cuts on the beat; no cheap fades
- [ ] Ending lands on the product name
- [ ] Exports: 16:9 master, 9:16 cutdown if useful, thumbnail frame

---

## 5. Posting plan

From Dec 15: **one video a day**, alternating **startup remakes that tag the founder on X** with **big-brand remakes**.

| Day | Type | Purpose |
| --- | --- | --- |
| 1 | Big brand: **Google** (first video) | Show range and craft to a wide audience |
| 2 | Startup remake, tagging the founder | Direct pitch to one target |
| 3 | Big brand: **Claude** | Portfolio |
| 4 | Startup remake, tagging the founder | Direct pitch |
| 5 | Big brand: **Apple** | Portfolio |
| 6 | Startup remake, tagging the founder | Direct pitch |
| … | Alternate from here | |

The Google, Claude and Apple order comes from James on Dec 16. The exact dates depend on when each video is finished.

### Posting a startup remake

- Post from James's account with the video and tag the founder (and the company account if it posts).
- Caption: frame it as a launch video for the product, the way James wrote the Google one: "This is a launch video for Search. We're relaunching Search." Then tag the company's accounts and its CEO. Don't recap the joke or the plot of the video, and don't make it cute. The point of the post is that we make good launch videos.
- For a big brand, tag basically every official account for that brand plus the CEO.
- Reply to your own post with nothing salesy. Let the work speak; the DM comes only after engagement.

### Tracking

Log every post in the tracker in [03-targets.md](03-targets.md): date, company, feature, post link, and founder reaction (view, like, reply, repost, follow, DM).

---

## 6. Turning attention into a $5K–$10K job

1. **Watch for engagement** in the first 24–48 hours: like, reply, repost, quote, follow, or a DM from the founder or team.
2. **Follow up only with founders who engage.** Send a short DM offering to make the video for their **next** feature, at $5K–$10K. Drafts are in [templates/post-and-dm-drafts.md](templates/post-and-dm-drafts.md). James approves and sends every DM; agents don't message founders.
3. **Offer the Premiere Pack** (see [02-feature-premiere.md](02-feature-premiere.md)) as the paid deliverable: the feature film plus cutdowns and stills, ready for their launch.
4. **Price:** anchor around **$10K** per feature video, within **$5K–$10K**. Don't quote below $5K without James.
5. **Pitch repeat work.** Startups that ship weekly can use a monthly bundle (for example, Encore posts a new feature every few days). Only offer this after the first video lands.
6. **If there's no engagement in 48 hours,** don't chase. Move to the next target. A like from the company's account without the founder can still count as a warm signal; James decides.

### Warm leads

Legend (through Zach) is warm. Treat warm leads differently: no public remake unless James decides, and let the introduction carry the conversation.

---

## 7. Rules

- Nothing gets posted or sent without James's approval.
- Independent concept only: no implied partnership, no fake testimonials, no invented metrics.
- Public material only. Accurate UI or simplified UI, never wrong UI.
- Keep client conversations, prices agreed and private notes out of public repo branches. (The Apple Glass brief says to keep private notes out of the repository.)
