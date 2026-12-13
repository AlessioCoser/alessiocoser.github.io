---
layout: post
title:  "Reinvent the wheel: a reactive DOM library"
author: alessio
tags: [TypeScript, JavaScript, Reactivity]
categories: [ framework, library, react, solidjs, javascript, typescript, nodejs, npm, reactivity ]
image: assets/images/posts/reinvent-the-wheel-a-reactive-dom-library.png
---
<script src="https://platform.linkedin.com/in.js" type="text/javascript">lang: en_US</script>

"Reinventing the wheel" usually means wasting time on something that already exists. I don't think it is always a bad thing. Doing it on purpose keeps making me a better software developer.

<center>Reinventing the wheel is often essential to delve deeper.<br />To simplify. To innovate.</center>

The last wheel I reinvented is a **reactive library with DOM components**. I wrote it from scratch, with **no runtime dependencies** (only build and test tools), and I released it on [npmjs.com](https://www.npmjs.com/package/doom-reactive-state).

This is a counter component written with it:

```javascript
const { signal, Div, H2, Button, Span, d } = require("doom-reactive-state")

const App = () => {
  const [count, setCount] = signal(0)

  const onclick = () => setCount(count() + 1)

  return Div([
    H2(['Count: ', Span(d`${count}`)]),
    Button({ onclick }, 'increment'),
  ])
}

document.body.appendChild(App())
```

The components are plain functions that return real DOM elements. When `count` changes, **only the text inside the `Span` is updated**: `App` doesn't run again.

Please <script type="IN/Share" alt="share" data-url="{{site.url}}{{page.url}}"></script> **this article on LinkedIn and tag me** if you want to start a public conversation on this topic, or [**contact me**](/contact) if you prefer to talk about it privately.

## Why build it
I picked up again a project I had started at the end of 2022: a library like React or SolidJS to build reactive web applications. I was preparing a workshop based on that first attempt, *Reinvent the wheel: React from scratch*, for the Working Software Conference 2024, and it made me want to do it all over again.

Two things in React never convinced me. The **whole component re-renders on every state change**. And when I declare an `effect` I have to **list all its dependencies by hand** in a second parameter. I thought there could be a simpler approach.

By experimenting I ended up going in a direction very close to SolidJS. Only later I found two articles that explain the concept of reactivity really well: [a hands-on introduction to fine-grained reactivity](https://dev.to/ryansolid/a-hands-on-introduction-to-fine-grained-reactivity-3ndf) and [building a reactive library from scratch](https://dev.to/ryansolid/building-a-reactive-library-from-scratch-1i0p).

## How it works
The core is surprisingly small. This is a simplified version of `signal` and `effect`:

```javascript
let currentSubscriber = null
const subscriptions = new Map() // signal -> its subscribers

function subscribersOf(signal) {
  if (!subscriptions.has(signal)) subscriptions.set(signal, new Set())
  return subscriptions.get(signal)
}

function signal(initial) {
  let value = initial
  const s = {
    get() {
      if (currentSubscriber) subscribersOf(s).add(currentSubscriber)
      return value
    },
    set(next) {
      value = next
      subscribersOf(s).forEach((subscriber) => subscriber())
    },
  }
  return [s.get, s.set]
}

function effect(fn) {
  const subscriber = () => {
    currentSubscriber = subscriber
    try { fn() } finally { currentSubscriber = null }
  }
  subscriber()
}
```

The trick is in `get`. While an effect runs, it is the `currentSubscriber`. Every signal it reads **registers it as a subscriber**. When a signal changes, `set` runs again all the effects that read it.

That's why **an effect doesn't need a list of dependencies**: running it once is enough to discover which signals it reads. And that's how the DOM gets updated: each reactive property or text of an element is wrapped in its own small effect, so a change touches **only that node**, never the whole component.

This is also where the JavaScript fundamentals came back. The value lives in a **closure**, and in the real library `get` and `set` use **`this`** to know which signal is being read or written. The real code also handles derived signals, and it doesn't run again the effect that is setting the value.

## Starting from zero
I kept the GitHub repository from the first attempt, but **I deleted everything** and started again. There is even a commit called "cleanup the project. Restart from scratch.".

I admit I copied a few things from the old commits, more out of laziness than anything else. For example the `h` function, which creates any HTML DOM element.

Other things I dropped for good. They widened the scope of the experiment too much, and I felt I had already understood the idea behind them. For example, compiling TSX with custom functions: I skipped it, so **the library needs no compilation step**.

This cleanup let me **start with a lighter baggage** and simplify a lot of things.

## TDD as an exploration tool
Since the whole project was an exploration, I wrote almost everything in **TDD**. It kept me on track and told me whether what I was adding really behaved as I expected. It was the essential tool to **verify how JavaScript and the DOM actually behave** in specific situations.

For the reactivity part I chose a [sociable approach to unit testing](https://martinfowler.com/bliki/UnitTest.html#SolitaryOrSociable). The tests go through the public functions (`signal`, `effect`, `derive`), so I was free to refactor and move responsibilities between functions and classes without breaking them. A failing test can point to more than one component, but the tests are **very resilient to changes in the internal implementation**. Exactly what I needed while exploring.

For the DOM part, which I took as it was from the first attempt, I kept the tests I had written back then. They are closer to integration tests: the `h` function creates a reactive element (such as a `div`) and works directly on the browser DOM, **there is no virtual DOM**. In the tests I used [jsdom](https://github.com/jsdom/jsdom), a library that simulates a real DOM without opening a browser, so the tests are much faster.

In the first attempt I had also adapted an algorithm from [dom-expressions](https://github.com/ryansolid/dom-expressions): the reconciliation of arrays of DOM elements, which updates only the nodes that really changed. I had to cover it with a lot of tests before I could modify it, so you'll forgive me if I didn't feel like rewriting it from scratch once again.

## What I (re)learned
Besides reactivity, the project made me go through a lot of things I don't do every day:

- **Publishing a package** on [npmjs.com](https://www.npmjs.com/package/doom-reactive-state).
- **Bundling a TypeScript library** with [tsup](https://github.com/egoist/tsup): CommonJS and ES modules for npm, plus an IIFE build to use it straight from a `<script>` tag.
- **Exposing the TypeScript types** to the people using the library.
- **JavaScript fundamentals**. Years ago I studied them in [You Don't Know JS](https://github.com/getify/You-Dont-Know-JS/tree/1st-ed). To handle reactivity and the automatic discovery of dependencies, I had to consciously use things many developers take for granted, like the `this` keyword, closures and scopes.

## Conclusions
There is still a lot to improve. For example, I left out:
- inserting and removing an element from the DOM conditionally;
- a better implementation of derived signals;
- many other things I haven't thought of yet.

Still, I am very happy with what I discovered along the way. I didn't build this library to replace React or SolidJS: I built it to **understand how they work**. Now I know what happens behind a signal, why an effect can find its dependencies on its own, and what it takes to ship a library to npm. That is the real value of reinventing the wheel.

If you look at the [repository](https://github.com/AlessioCoser/doom-reactive-state) and have suggestions on how to improve something, write to me 🙏🏽 so we can compare notes, and maybe I'll learn something else!

**Update (September 2025):** version 1.6.0 adds **conditional rendering** with `If`, one of the missing pieces above, and **reactive lists** with `For`, backed by a new keyed reconciliation algorithm. You can find them documented in the [readme](https://github.com/AlessioCoser/doom-reactive-state#readme).

Please let me know your opinion <br /><script type="IN/Share" alt="share" data-url="{{site.url}}{{page.url}}"></script> this article on LinkedIn and tag me if you find it interesting.
