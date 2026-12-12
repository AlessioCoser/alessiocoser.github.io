---
layout: page
title: Talks & Training
permalink: "/talks/"
---

{% assign t = site.data.talks %}
{{ t.community.role }} of **{{ t.community.name }}** since {{ t.community.since }}.

## Talks
<ul class="talk-list">
{% for item in t.talks %}{% include talk-item.html item=item %}{% endfor %}
</ul>

## Workshops
<ul class="talk-list">
{% for item in t.workshops %}{% include talk-item.html item=item %}{% endfor %}
</ul>

## Training
<ul class="talk-list">
{% for item in t.training %}{% include talk-item.html item=item %}{% endfor %}
</ul>

Want a talk, a workshop or a training for your team? [Get in touch](/contact/).
