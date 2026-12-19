# DRAFT — do not publish yet

> Drop into `elbanan.github.com/src/content/posts/` as `2026-XX-XX-reasoning-router.md` when ready.
> Figure placeholders marked `<!-- figure: -->`. Artemis can generate the diagrams on request.

---

+++
title: How hard should my AI think?
date: TBD
description: Building a tiny router that decides when my assistant should bother thinking. Part 1 — the why and the data.
+++

My home AI assistant has a thinking budget problem, and it's the good kind of problem to have.

The setup, briefly: I run my own LLM stack at home — a spare-room server that powers an assistant that reads my email, tracks my kid's school calendar, drafts radiology reports, and generally knows where everything is. It works. Most of the time it works well.

The annoyance is that it treats every message the same. Ask it to reschedule a dentist appointment and it spins up the full reasoning pipeline, the same one it uses for a multi-constraint PACS integration question. Meanwhile, the reverse also happens: a genuinely hairy architecture question gets a shallow pass because the router heuristics guessed low. One knob, badly tuned, for everything.

Anyone who has watched a model spend thirty seconds producing a beautiful answer to "what's on my calendar today?" knows the feeling. Correct. Unhurried. Unnecessary.

## The obvious solution, evaluated

There is now a small genre of "prompt complexity routers" — tiny classifier models that read your incoming message and decide how much reasoning budget it deserves. The canonical one I found is `s1d1-router`: a 307M-parameter encoder, one pass, out comes a complexity score from 0.01 to 1.00. Exactly the right shape of solution.

I almost deployed it. Reading the evaluation saved me from a week of confusion, because the authors' own results contain a quiet embarrassment: on their benchmark, the highest complexity tier — the one you'd map to "think as hard as possible" — is essentially never predicted. The top of their scale was too rare in the training data for the model to learn it. The router agrees with ground truth impressively until you look at the tier you care about most.

It also trains and evaluates on first messages only. My assistant's traffic is mostly follow-ups — "ok, do the same for the other file" — where the difficulty lives in context the model never sees.

Fine. The concept is right and the artifact isn't. Which raises a fun question: what do you do when the tool you want doesn't exist and you have a very specific asset — a year of your own conversation logs?

## The asset

My assistant logs everything. Not for the blog post — for continuity, so it remembers that Tuesday's question about MRN lookup ranges was the third iteration of the same problem. The database is 4.5 GB and utterly boring: timestamps, tool calls, token counts, the full text of every message either direction.

It turns out that's a machine learning dataset. Concretely:

- 5,000 conversations, ~39,000 messages
- ~16,500 actual user turns — the trainable examples
- 121,000 logged tool calls, which quietly solve a labeling problem I'll describe in a second

The pipeline distills all of it to 87 MB: a 24 MB training file and a 63 MB sidecar holding conversation context for labeling. 12,563 turns survive the filters. Median input is 1.9 KB. The 4.5 GB becomes 87 MB because a training corpus wants the signal, not the receipts.

<!-- figure: funnel diagram — 4.5 GB db → 39K messages → 16.5K user turns → 12.5K trainable, with 87 MB at the bottom -->

## Two predictions, one model

The router does exactly two things, and the split matters.

**First: will this turn need tools?** "What's on my calendar" and "query the PACS audit log" both need tools; "explain eGFR staging" doesn't. For this, the ground truth is free — it's already in the logs. Every historical turn knows whether tools were fired after it. 37.6% of turns used one, which is a healthy class balance, which is the most boring sentence in this post and I'm proud of it.

**Second: how hard should the reasoning be?** No / low / medium / high / max. And here's where it gets epistemologically interesting, in the way that eats weeks.

What is the ground truth for "how hard should the model have thought about this"? The lazy answer is: whatever level was actually used. But that's circular — the historical level came from the same heuristic roulette we're trying to replace. Train on it and you've built a model that faithfully imitates the thing you don't like.

The answer we landed on: a judge. A strong LLM, a written rubric with operational anchors — *could a template with one slot answer this correctly? then it's "low"* — labeling all 12.5K turns with the full conversation in view and, crucially, blind to which level was historically used. Blind, because judges anchor shamelessly on the answer when you show it to them.

But a judge is just another opinion. So the plan carves out a few hundred turns where we settle the question empirically: rerun them at every reasoning level, on idle hardware, and observe which cheaper level produced an equally good outcome. That mini-dataset doesn't train the model — it audits the judge. If judge and reality agree, the labels ship. If they disagree in a specific band, that's where we collect more evidence.

Teacher sees everything; student sees 512 tokens. The whole design is that asymmetry.

<!-- figure: two-lane diagram — judge lane (full thread + rubric → label + rationale) feeding trainer lane (msg ± 1 reply → 2-head encoder) -->

## The model itself

Boring on purpose: ModernBERT-base, 149 million parameters, two heads on the pooled output — one regression for the complexity score, one sigmoid for the tool bit. It trains in minutes on leftover GPU and serves as int8 ONNX on CPU in single-digit milliseconds, which is the entire point. The router's budget to insert itself into every single message is maybe ten milliseconds. A model that takes 200 ms to save you 2 seconds has confused itself with the product.

There's a version of this post where I describe an elaborate multi-task architecture with a task classifier and per-domain routing heads. I deleted it. Two outputs. If it needs more than two outputs to route a yes/no and a 1–5, the features are wrong, not the architecture.

## First numbers

The calibration round is done. The judge labeled fifty turns sampled straight from the corpus &mdash; rubric in hand, a written rationale attached to every label, blind to whatever level was historically used. Fifty is nothing. It is also enough for two findings, one of which is amusing.

The distribution is bottom-heavy, exactly as the imbalance note predicted. A third of my messages need no reasoning at all &mdash; not *minimal*, none: acknowledgments, confirmations, "yes, ship it." Every one of those is a free win for a router allowed to say *don't think*. Then low 16%, medium 30%, high 20%.

The amusing one is the last band. Max: zero. Not once in fifty draws &mdash; the same quiet embarrassment I flagged in the commercial router, the expert tier nobody predicts. The difference is that these labels are handmade, so the cause is inspectable instead of mysterious: my rubric reserves "max" for multi-system, hours-long slogs with real stakes, and my logged life apparently contains fewer of those than my rubric does. Either the traffic genuinely has no max tier, or the top band is gated too strict and a router trained on this data would inherit a vocabulary missing its loudest word. Undetermined. But this is precisely the question the calibration round exists to ask *before* training, and it asked it on turn fifty-one instead of after a fine-tune.

Two smaller things the round surfaced. Fourteen percent of labels landed exactly on band edges &mdash; 0.40, 0.60, 0.65 &mdash; which is where judgment lives, so the next rubric revision gets half-open intervals. And the regime split came out 72% follow-up messages, matching the corpus-wide 74%, which confirms the part where the commercial router's first-message-only design would misread most of my traffic.

## Status

Corpus built and verified. Rubric stress-tested on fifty labels; the 12,563-turn judged run is next, then the tool predictor, which needs no judge at all &mdash; the logs already answered that question. The humbling arithmetic, before anyone asks: a router saving tokens on an efficient local model is a quality-of-life optimization, not an infrastructure transformation. The win is fewer sluggish over-thought replies and, more interestingly, a dataset that tells me how I actually use the thing.

That data I'll have soon. Part 2 when the router earns its keep — or doesn't. Both results go up here; negative results from home labs are half the literature that never gets written.

&mdash; Mo
