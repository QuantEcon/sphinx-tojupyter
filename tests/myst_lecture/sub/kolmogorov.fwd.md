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

## Links from the Forward Equation

- {ref}`dotted page to sibling section <stationary>`
- {ref}`dotted page to same-page section <solvode>`
- {doc}`dotted page to root page <../intro>`
- {ref}`dotted page to references <references>`
