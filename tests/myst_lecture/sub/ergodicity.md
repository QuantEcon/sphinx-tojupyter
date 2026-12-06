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

# Stationarity and Ergodicity

```{code-cell} ipython3
:tags: [hide-output]
import numpy as np
```

## Ergodicity Overview

We look {ref}`again <solvode>` at the chain whose forward equation is
{eq}`intro-fwd`, using the {prf:ref}`jump chain algorithm <ejc_algo>` and
results from {cite}`stachurski2009economic`.

(stationary)=
## Stationary Distributions

A distribution $\psi^*$ is stationary when $\psi^* Q = 0$.

```{prf:theorem}
:label: statfromq

$\psi^*$ is stationary for $(P_t)$ if and only if $\psi^* Q = 0$.
```

```{prf:proof}
Differentiate $\psi^* P_t = \psi^*$ at $t = 0$.
```

```{prf:corollary}
:label: perimposs

An irreducible semigroup is aperiodic.
```

{prf:ref}`ergodicity to same-page corollary <perimposs>` follows from
{prf:ref}`ergodicity to same-page theorem <statfromq>`.

(uniqueness)=
## Uniqueness

See {ref}`ergodicity to same-page section <stationary>` and the sibling
page's equation {eq}`euler`.

## Links from Ergodicity

- {ref}`ergodicity to root section <intro-overview>`
- {prf:ref}`ergodicity to root theorem <intro-thm>`
- {doc}`ergodicity to root page <../intro>`
- {doc}`ergodicity to index page </index>`
- {ref}`ergodicity to exercise <ergodicity-ex-1>`
- {numref}`ergodicity numref to exercise %s <ergodicity-ex-1>`
- Untitled references: {ref}`ergodicity-ex-2` and {ref}`ergodicity-sol-2`

## Exercises

```{exercise}
:label: ergodicity-ex-1

True or false: every state is accessible from itself.
```

```{solution} ergodicity-ex-1
:class: dropdown

True: with $t=0$ we have $P_t(x,x) = 1 > 0$.
```

```{exercise}
:label: ergodicity-ex-2

Confirm that {prf:ref}`statfromq` implies {prf:ref}`perimposs`.
```

```{solution} ergodicity-ex-2
:label: ergodicity-sol-2
:class: dropdown

Combine {eq}`intro-fwd` with {prf:ref}`statfromq`.
```
