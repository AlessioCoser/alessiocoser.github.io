---
layout: page
title: About me
permalink: "/about-me/"
---

I have been building software for over 15 years, mostly with [eXtreme Programming](http://www.extremeprogramming.org/) practices: **TDD**, **pair and mob programming**, [continuous integration](https://martinfowler.com/articles/continuousIntegration.html), to keep feedback loops short.

I believe a team should be autonomous and own its product across the [whole life-cycle](https://martinfowler.com/bliki/DevOpsCulture.html), from development to release and maintenance.

I start from the **business problem** and work with product and business people to keep the software aligned with their goals, running workshops like **Event Storming** and **story mapping** to shape both the product and its architecture.

Today I practice **augmented coding**: AI coding agents driven by skills I wrote for TDD, slicing and refactoring, so that AI **amplifies engineering discipline** instead of bypassing it.

## Areas of expertise

- **Practices:** XP, TDD, Refactoring, Trunk Based Development, CI/CD
- **Product:** Event Storming, Story Mapping, Lean, Dynamic Reteaming
- **AI:** Augmented Coding, Claude Code, MCP, Agent harness design, Agent integrations
- **Languages:** TypeScript, JavaScript, Python, Kotlin, Java, React
- **Data & Cloud:** PostGIS, GeoPandas, AWS, Docker, Kubernetes

## Experience

{% for job in site.data.experience %}
**{{ job.company }}** · {{ job.role }} · <span class="text-muted">{{ job.period }}</span>
: {{ job.summary }}
{% endfor %}

The full story is in my [CV (PDF)]({{ site.cv }}).
