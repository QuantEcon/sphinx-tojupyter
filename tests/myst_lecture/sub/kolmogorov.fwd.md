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

# The Kolmogorov Forward Equation

(solvode)=
## Solving the Forward Equation

The forward equation of {ref}`dotted page to root section <intro-equations>`
can be solved numerically.

$$
\psi_{t+h} \approx \psi_t (I + h Q)
$$ (euler)

```{code-cell} ipython3
h = 0.01
```

(fwd-figures)=
## Figures, Tables and Listings

```{figure} flow.png
:name: fwd-flow

Probability flowing between states
```

```{table} Transition rates
:name: fwd-rates

| From | To | Rate |
|------|----|------|
| 1    | 2  | 0.5  |
```

```{code-block} python
:caption: One Euler step
:name: fwd-euler

psi = psi @ (I + h * Q)
```

(fwd-flow-labelled)=
```{figure} flow.png

The same figure, labelled with a target
```

## Links from the Forward Equation

- {ref}`dotted page to sibling section <stationary>`
- {ref}`dotted page to same-page section <solvode>`
- {doc}`dotted page to root page <../intro>`
- {ref}`dotted page to references <references>`
- {numref}`dotted page numref to same-page figure (Fig. %s) <fwd-flow>`
- {numref}`dotted page numref to same-page table (Table %s) <fwd-rates>`
- {numref}`dotted page numref to same-page listing (Listing %s) <fwd-euler>`
- {numref}`dotted page numref to labelled figure (Fig. %s) <fwd-flow-labelled>`
