---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  language: python
  name: python3
---

(intro)=
# Introduction

```{contents} Lecture Contents
:depth: 2
```

(intro-overview)=
## Overview

A continuous time Markov chain is described by its intensity matrix
$Q$.[^qnote] The theory follows {cite}`lasota1994chaos`.

[^qnote]: Also called the generator. Its rows sum to zero, so $Q \mathbb{1} = 0$; see
    [QuantEcon](https://quantecon.org).

```{code-cell} ipython3
import numpy as np

Q = np.array([[-1.0, 1.0],
              [2.0, -2.0]])
```

(intro-equations)=
## The Kolmogorov Equations

The forward equation is

$$
\psi_t' = \psi_t Q
$$ (intro-fwd)

and it has two properties worth recording.

1. Its solution is

   $$
   \psi_t = \psi_0 e^{tQ}
   $$ (intro-sol)

2. Its solution stays in the set of distributions, since each row of $Q$
   sums to zero:

   \begin{equation}
   \sum_x \frac{d}{dt} \psi_t(x) = 0
   \end{equation}

Written out for each state $x$, the forward equation is a numbered amsmath
environment, which myst-parser gives a new random label on every build:

\begin{equation}
\frac{d}{dt} \psi_t(x) = \sum_y \psi_t(y) Q(y, x)
\end{equation}

```{prf:theorem} Existence
:label: intro-thm

For every distribution $\psi_0$, equation {eq}`intro-fwd` has a unique
solution.
```

```{prf:algorithm} Jump chain
:label: ejc_algo

1. Draw $W$ from the exponential distribution with rate $\lambda(x)$.
2. Move to $y$ with probability $K(x, y)$.
```

```{admonition} Matrix exponentials
:name: intro-expm

SciPy computes $e^{tQ}$ with `scipy.linalg.expm`.
```

A code block that the notebook keeps as text:

```{code-block} python
from scipy.linalg import expm
```

and a fenced one:

```python
P = expm(Q)
```

```{raw} latex
\newpage
```

(intro-links)=
## Links from the Introduction

- {ref}`intro to same-page section <intro-equations>`
- {ref}`intro to sub section <stationary>`
- {prf:ref}`intro to sub theorem <statfromq>`
- {doc}`intro to dotted page <sub/kolmogorov.fwd>`
- {ref}`intro to dotted page section <solvode>`
- {ref}`intro to named admonition <intro-expm>`
- {prf:ref}`intro to same-page algorithm <ejc_algo>`
- {ref}`intro to sub exercise <ergodicity-ex-2>`
- {ref}`intro to sub solution <ergodicity-sol-2>`
- {doc}`intro to index page <index>`
- The solution in {eq}`intro-sol` comes from a list.
- {numref}`intro numref to dotted page figure (Fig. %s) <fwd-flow>`
- {numref}`intro numref to dotted page table (Table %s) <fwd-rates>`
- {numref}`intro numref to dotted page listing (Listing %s) <fwd-euler>`
- {ref}`intro to dotted page figure <fwd-flow>`
