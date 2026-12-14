---
layout: post
title:  "XP with AI, without reading the code"
author: alessio
tags: [AI, XP, Testing]
categories: [ ai, claude-code, xp, tdd, testing, architecture, rust ]
image: assets/images/posts/xp-with-ai-without-reading-the-code.png
---
<script src="https://platform.linkedin.com/in.js" type="text/javascript">lang: en_US</script>

For about a month I ran an experiment: I built an application from scratch with Claude Code, in Rust, a language I don't know. I didn't read the production code it wrote. Of the tests, I read only the names and the shape of each step. I wanted to see whether engineering discipline could still guide the work when I couldn't read the code.

I usually rely on reading and judging code, and I had given that up. So I worked the way I do when I coach developers, where I don't write their code: I ask questions, look at what the tests say, and push for small steps.

The application is [Loci Space](https://locispace.com), a virtual pixel-art space with voice and screen sharing: a macOS client and a service. It isn't public yet, but my colleagues use it from time to time. That month the client shipped more than twenty releases.

I told part of this story in an internal talk at QMates. The talk was organized around three questions, and so is this article: Is it possible? Is it safe? Is it sustainable?

Please <script type="IN/Share" alt="share" data-url="{{site.url}}{{page.url}}"></script> **this article on LinkedIn and tag me** if you want to start a public conversation on this topic, or [**contact me**](/contact) if you prefer to talk about it privately.

## Is it possible?

### My CLAUDE.md, skills and agents
My intent was for the AI to amplify engineering discipline, never to bypass it, and I wrote that at the top of my user-level `CLAUDE.md`. To support it, I have skills and agents for slicing, ATDD, TDD, refactoring, reviewing and a few more. They are at user level too, so they apply to every project. I think they can still be improved a lot.

Each skill covers one situation, like fixing a bug or splitting work that is too large. `CLAUDE.md` holds only what must hold in every conversation. That includes the few rules of a skill that apply even when the skill isn't loaded. A reviewer or critic agent is one of these skills, run read-only in a fresh context.

The skills started from Daniele Scillia's [AMPD](https://github.com/dan-the-dev/xp-developer-skills) framework, which I changed a lot to fit my approach and how I use AI. The ideas and the reasoning in them aren't new: they come from the books [listed at the end](#the-books-behind-the-skills). The skills adapt them to working with an AI, so that it follows each practice instead of improvising.

### The flow
Every feature started from a plan, split into slices. I approved and reordered it, riskiest slices first. Then every slice went through the same steps: examples written as tests, production code, and in the end a release. I validated the examples as specifications before any production code was written: I read the test names and checked that I understood the abstractions in each arrange, act and assert step. If I didn't, I asked.

This is the whole flow:

[![The flow. For each feature: a plan and its critique, then the slices, every now and then an architecture review, then customer feedback. For each slice: examples written as tests, code, review, manual test, docs and release.](/assets/images/xp-with-ai-without-reading-the-code/flow.png)](/assets/images/xp-with-ai-without-reading-the-code/flow.png){:target="_blank"}

### Guiding with questions
For that month I felt like a coach looking over the AI's shoulder while it thought aloud. When I didn't understand something, or something in its reasoning didn't add up, I asked and dug deeper, and that often led to improvements.

This mattered most for boundaries. Left alone, the AI had trouble deciding where to draw the line between components, or noticing when one had more than one responsibility. What helped most were open prompts that left the AI room to interpret and analyze. One component, App, handled routing, input and every screen. "I wonder if we could split App into smaller collaborators…" isn't really a question, but it was enough for the AI to find the different responsibilities inside App, and to point out things I hadn't noticed, since I don't read the code. In the end App became a router, an input interpreter and screens.

After an open prompt like that, I asked targeted questions, or asked the AI to explore a few alternatives. It then proposed a direction, and often the direction was right. When it wasn't, the conversation had given me enough context to correct it without seeing the code.

The same worked for simplicity: "Is the complexity we're adding worth it?" made it weigh a change before making it.

### Ports and adapters
Those were the boundaries inside the client. Its boundaries with the outside world follow a [hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/): almost everything that talks to the outside world (the service, the video server, updates, the clipboard, sound, and so on) sits behind a port, with an adapter for the technology and an in-memory fake for the tests.

Because every port has a fake, the whole client runs in a test without a window, a network or macOS. And when something tied to an outside technology changed, the change stayed in its port and adapter and didn't spread to the rest of the application.

## Is it safe?
Safe here means that the business behavior is the one I expect, even in code I don't read.

### Making it testable first
At the start I spent a lot of time making sure tests could drive the whole application from the outside, the way a user does, before building much on it. By the second day, before most features existed, a test could already walk a character into a wall and check that it stopped, without opening a window or needing a graphics card.

After that, whatever could be driven from outside went into automated tests, a real video server in Docker included. What couldn't, like the macOS adapters, the feel of the app and a real network between two offices, was left to manual testing.

A fake can hide real problems. The fake video server sent events in a different order than the real one: all tests were green, but anyone who joined a room late saw no one. Since then the same examples run against both the fake and the real server. These are the contract tests: if the fake drifts, one of them fails.

### Black-box tests, no mocks
When a test is coupled to the structure, a refactoring turns it red, and the easiest way back to green for the AI is to change the test, which changes the specification without my noticing. If tests don't depend on the structure, a refactoring commit shouldn't touch any test file. If one does, I can spot it without reading Rust.

So from the first day I asked for tests "as [black-box](https://en.wikipedia.org/wiki/Black-box_testing) and [sociable](https://martinfowler.com/bliki/UnitTest.html) as possible". I also asked explicitly to avoid mocks, with fakes only at the ports.

Here is one of those tests, from the repository:

```rust
#[test]
fn double_clicking_a_cell_beyond_a_wall_leaves_the_character_where_it_is() {
    let corridor = Playthrough::on_map("corridor-wall-at-x6.tmx").starting_at(1, 1);

    let on_screen = corridor.double_click_cell(7, 1).wait(frames(150)).run();

    assert_eq!(on_screen.character_cell, Cell::new(1, 1));
}
```

I can follow it without knowing Rust. The name says what should happen, and each step uses words from the domain: a corridor with a wall at x = 6, a start at (1, 1), a double click beyond the wall, and the character still at (1, 1).

This is a component test: the whole client runs, and only the ports are faked. Like most component tests, it doesn't look at pixels. It is [subcutaneous](https://martinfowler.com/bliki/SubcutaneousTest.html): it checks the view model, a description of what each screen shows.

To check what a screen really looks like, there are snapshot tests, which compare the rendered screen with an approved image. They are more fragile, so I use them only where the view model can't answer: one for each screen, and the cases where the drawing itself is the behavior, like a character passing behind an object.

By the end of the month there were about a thousand component tests, running in about ten seconds. With adapter, service, contract and end-to-end tests, the full check takes under a minute.

The picture shows the other kinds of test: what each one runs for real, and where a fake takes its place. On the left, a scripted player drives the client in place of the window, keyboard and mouse.

[![The client as a hexagon with its ports. Component tests run the whole client with a fake at each port. Adapter tests run the real adapters against the real service, video server and downloads. Contract tests run the same examples on fakes and real adapters.](/assets/images/xp-with-ai-without-reading-the-code/tests.png)](/assets/images/xp-with-ai-without-reading-the-code/tests.png){:target="_blank"}

### Reviews by agents without context
I noticed that when I told a reviewer agent what I suspected, it tended to agree with me. From then on reviewers got only the code, the goal and the constraints.

An agent reviewed the code before every push and critiqued each plan, and a few times I had the test suite audited. The audits checked what my reading of the names couldn't: whether a test really checks what its name says. They found a few that didn't.

In the last week several agents without the context of the conversation reviewed the whole codebase, each from one angle. I went through their findings with Claude: two of them were real security flaws. Neither was serious in practice, and both were fixed the same day, each with a failing test first.

### Pact contracts set the minimum client version
My colleagues have the client installed, so the service must never silently break a version in use. Every client release carries its own [Pact](https://docs.pact.io/) contract. When the service is released, CI replays the contracts of the most recent clients. The oldest client that still passes becomes the minimum version, and older clients must update before they can connect.

### Manual testing
Automated tests can't tell me how the app looks and sounds. For the macOS panels, screen capture, voice and the feel of an animation, I have to try it myself. So manual testing is still needed in every slice, and it takes time. For now I keep it small in three ways:

- each slice includes a manual test, with its steps written in the work in progress, so I check only what the slice changed;
- every bug I find by hand gets a failing test first where possible;
- the development command always starts two clients, so I can try connections, calls, video and screen sharing on my own. Only a few checks still need a colleague, like a real network between two offices.

The last feedback came from my colleagues, who use the app. They reported a few problems. None was serious, and two of the biggest, the join sound heard twice and video too dark in low light, were things the tests couldn't see.

## Is it sustainable?
A month is too short to tell.

### Keeping the state in `docs/`
When a conversation gets long, Claude summarizes it to free up context (a compaction), and anything that was only in the chat gets lost. So I kept the state of the work in the repository, in `docs/`, and every new conversation started from there.

This is the folder:

```
docs/
├── vision.md
├── development-plan.md
├── work-in-progress.md
├── risks.md
├── features/
│   ├── screen-sharing.md
│   ├── raised-hand.md
│   └── ...
├── architecture.md
├── client-architecture.md
├── decisions.md
└── releases.md
```

`work-in-progress.md` also lists the manual tests waiting for me. The files in `features/` describe only behavior. `decisions.md` keeps the rationale of each decision and the discarded alternatives. When a behavior changes, its documents change in the same commit.

### Refactorings and the tests
The split of App described earlier touched no test file. Later the screen that shows the space was split into parts that each own their state, screen sharing among them, again without touching a test file.

In the last week, after a spike, I replaced the rendering engine. The swap took a day and changed 56 files of production code. In the test scenarios only 31 lines changed, imports and a couple of helpers, and no test name or assertion. The snapshots had to be re-approved, because the new engine renders edges slightly differently.

### Checking the architecture
All the tests can pass while the code gets harder to change, so I also checked the architecture.

Every now and then I did an architecture review. I asked Claude to draw the architecture: the system in its context, its deployable parts, the components inside the client and the service. Then I discussed it with Claude. I can't read the code, but I can read a diagram and ask about it: why does this part know about that one, why does this dependency go that way. Those conversations led to several improvements, and the diagram was updated to match the code.

For TDD, refactoring or slicing there was a skill describing how to work. For the architecture there wasn't. I decided by hand, case by case, when to redraw it, when to run a review, which angles to cover, how to check the findings, and when a finding called for a refactoring. It worked, but only when I remembered to do it, and that isn't good enough. An agent with a skill for this work might take over part of it; I haven't tried yet.

## Limits and costs
Because I don't know Rust and don't read the code, I can miss non-idiomatic code or a hidden cost. The linter and the reviewers help, and so does a rule in `CLAUDE.md` that tells Claude to check an API in its documentation instead of relying on memory.

Working this way is tiring. When I write the code myself, hours or days of work pass between one decision and the next. Here the AI writes the code quickly, so the decisions come one after another, with no pause: plans, examples, test names, docs.

Keeping the repository up to date is work too, even when Claude writes the documents, because someone has to read them, understand them and, when needed, correct them.

There's also a cost I can't report. I didn't look at token consumption at all, so I can't say how much this way of working costs, or how much the reviews, the audits and the agents running in parallel add to it.

## What I learned
For this application, it was possible to build working software, used by my colleagues, without reading the code. The behavior was almost always the one I expected, but a few problems and two security flaws still got through. Whether it's sustainable in the long run I can't say yet: a month is too short, though the tests held up through the refactorings, the engine swap included.

Three things I'd do again: make the app testable from outside before building on it, give reviewers the code without my suspicions, and ask questions when the AI struggles with boundaries. Often they lead it to the right direction, and when they don't, they give me enough context to correct it.

XP still guided the work. The suite gave me feedback in under a minute, and to keep things simple I kept asking whether the complexity we were adding was worth it.

## Open questions and next steps
Besides a skill for the architecture work, I'll probably write one that describes the whole flow I followed.

There are also two things I want to try. The first comes from [Tests as data](https://martinfowler.com/articles/tests-as-data.html), where Matteo Vaccari argues that when AI writes the code, the customer tests become the main contract between people and AI, and that the contract works better as data read by a small test runner. Tests written as data would be easier to read without going through Rust, and harder for the AI to bend while it changes the code.

The second is architectural tests: tests that fail when a dependency crosses a boundary, for example a screen that depends on an adapter. That way, part of what I now check by hand in architecture reviews would be checked on every push.

Some questions I can't answer yet:

- How big should the steps be? My TDD skill still has the AI make one test pass at a time, while Vaccari suggests that agents do better when told what we want and how to verify it, without instructions on how. So far my one-test-at-a-time approach has worked, but more than a few times the AI did everything in one go anyway, then went back to check that each test could fail.
- How can I reduce manual testing further?
- Before every compaction I asked Claude whether everything was written in the plan. Was that excess caution, or a sign that a tool is missing?
- As plans pile up over time, can a tool like [OpenSpec](https://github.com/Fission-AI/OpenSpec) help keep them in order?
- Will it still hold when the project is a year old and the architecture has grown in directions I didn't draw?
- Does it work for someone else? I brought years of XP habits to the conversation, and I don't know how much of the result depends on the skills and how much on the person asking the questions.
- Is this still pairing? In pairing by the book, the navigator thinks ahead and keeps track of what to do next while the driver writes. Here the AI writes the code and proposes the plan; I order and approve it, ask questions and redirect. It still feels like pairing, but I'm not really the navigator anymore, and I don't know yet what to call this role.
- And in a team? I worked alone with the AI. With several people guiding several agents on the same codebase, what changes?

This is a single experiment, on a single project. If you're trying something similar, or you have an answer to any of the questions above, [get in touch](/contact): I'd love to talk about it.

## The books behind the skills

- Kent Beck, *Extreme Programming Explained* and *Test-Driven Development: By Example*
- Martin Fowler, *Refactoring*
- Michael Feathers, *Working Effectively with Legacy Code*
- Gojko Adzic, *Specification by Example* and *Impact Mapping*
- Steve Freeman and Nat Pryce, *Growing Object-Oriented Software, Guided by Tests*
- Jeff Patton, *User Story Mapping*
- Gerard Meszaros, *xUnit Test Patterns*

Please let me know your opinion <br /><script type="IN/Share" alt="share" data-url="{{site.url}}{{page.url}}"></script> this article on LinkedIn and tag me if you find it interesting.
