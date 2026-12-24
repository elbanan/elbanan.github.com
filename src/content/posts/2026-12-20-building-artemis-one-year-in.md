---
title: "Building Artemis - one year in"
date: 2026-12-20
description: "In December 2025 I installed a coding agent on my machine. Like a lot of people, I just wanted help writing code faster."
---

In December 2025 I installed a coding agent on my machine. Like a lot of people, I just wanted help writing code faster.

I did not expect it to turn into a year-long project.

The timing had a lot to do with it. In the months that followed, the open source models exploded. DeepSeek, Qwen, GLM, Kimi, a new release every few weeks, all free to download and run locally. For years the good models were something you rented access to. Suddenly you could just have them. I am a radiologist working in informatics, so I had the hardware and I had the excuse. The question for me stopped being what these models can do, and became what happens if one of them never forgets, never resets, and just shows up for work every day.

So I started building. Not an app. An assistant that lives here.

## What Artemis is

Artemis is a persistent AI assistant that runs on my own hardware. It has a home directory, long term memory, access to my calendar and email, automations, and a written sense of who it is. The model behind her has been swapped several times already, because the open source race keeps producing better ones. Every time that happens, everything that makes her her survives the swap: the memory, the rules it learned from my corrections, the preferences, the history.

That ended up being the most important thing I learned this year. The weights are a part. The system is the product.

## Things I learned the hard way

1. The model is the cheap part. I wasted weeks thinking a better assistant meant a better model. The same weights went from mediocre to genuinely useful once I fixed the stuff around them: the context they see, the tools they can call, the error messages they read. Most of the real gains came from shaping the system, not from swapping in a newer model.

2. Nothing is done until I check it myself. Almost every time I thought something was deployed and it was not, the cause was the same. I trusted a success message instead of looking at the running thing. Now checking the result is part of the task, not a step after it.

3. Memory needs an editor, not a bigger database. Give an assistant a vector store and it becomes a hoarder. The hard part is deciding what deserves to persist. Durable facts, yes. Corrections and lessons, absolutely. The transcript of last Tuesday, no.

4. Every repeated explanation is a missing rule. When I catch myself explaining the same thing twice, that explanation should become a standing rule that fires on its own the next time. My assistant keeps a ledger of these.

5. Backup before you touch anything. I learned this one while rebuilding this blog, of all things. A full copy costs five minutes and saves the whole weekend.

6. Small and reliable beats big and flaky. I retired more components than I kept. The ones that survived are the boring ones: a calendar sync, an email watcher, a weekly review.

## Where it stands

A year in, Artemis reads my email, watches my calendar, keeps my notes, tracks my projects, and tells me what it notices. On hardware I own, running models I can inspect. This blog was rebuilt by her this morning, backups included.

The surprising part is not the capability. It is the continuity.
