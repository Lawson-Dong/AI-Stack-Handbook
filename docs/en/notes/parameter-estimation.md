# Normal equations and parameter estimation

[English handbook](../../../README.en.md) · [Chinese original](../../../%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8.md)

<!-- source-sha256: f9352b47bff7c4a8555c7dc6b3ce7b6f193147edcadd269af007c06496127794 -->

## The normal equation for linear regression

$$
\theta = (X^T X)^{-1} X^T y
$$
For some models, we can solve for the optimal parameters in one step. In the linear regression case, the loss is convex and the equation we get by setting the derivative to zero can be solved directly for the parameters.

Deep linear networks also admit a normal-equation formulation. I rarely see fully linear deep networks used in practice, though. The size of the problem grows quickly (remember how expensive matrix inversion is), and the solution need not be unique.

Here is how I solve the least-squares problem in PyTorch.

```python
import torch
theta = torch.linalg.lstsq(X_t, y_t).solution
```

- `torch.linalg` is PyTorch’s linear algebra module. It includes tools for matrix inversion, eigenvalue computation and singular value decomposition.
- `lstsq` stands for least squares.
- `.solution` pulls just the fitted parameters out of the result. The full result can also include the rank and singular values.


---

## Maximum likelihood estimation (MLE)

> Find the parameters that make the observed data most likely.

Hold the observations fixed and look for the parameters that best explain them. In practice, I choose a model and fit its parameters to the data I have.

The model might be a probability distribution, such as a Bernoulli or a Gaussian.

**Bernoulli distribution**

$$
p(x\mid\theta)=\theta^x(1-\theta)^{1-x},
\quad x\in\{0,1\}
$$

**Gaussian distribution**

$$
p(x\mid\mu,\sigma^2)=
\frac{1}{\sqrt{2\pi\sigma^2}}
\exp\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)
$$

| | Bernoulli NB | Gaussian NB |
|---|---|---|
| Assumed distribution | Bernoulli | Gaussian |
| Parameters to learn | $\theta$ | $\mu,\sigma^2$ |
| Objective | Maximum likelihood | Maximum likelihood |
| Calculus | Single-variable | Multivariable |
| Closed-form estimate | $\hat{\theta}=\frac{m}{N}$ | $\hat{\mu}=\frac{\sum_{j=1}^{N}x_j}{N}$ |
| Closed-form variance estimate | — | $\hat{\sigma}^2=\frac{\sum_{j=1}^{N}(x_j-\hat{\mu})^2}{N}$ |
| Iterative optimization required | No | No |

The maximum likelihood estimate is

$$\hat{\theta}_{\mathrm{MLE}}
=\arg\max_{\theta}P(X_{\mathrm{obs}}\mid\theta)$$

Two ways to look at this are worth revisiting. The connection to minimizing KL divergence explains how maximum likelihood can bring a model distribution closer to the true distribution. The closed-form solutions show how the estimates depend on sample statistics. But a sample can miss important features of the population, and the model family itself can be misspecified. That limits how closely the fitted distribution can describe the real one.

## Maximum a posteriori estimation (MAP)

> Find the most plausible parameters given the observed data and prior knowledge.

Combine observations with what we already know to find the most plausible parameters.

MLE uses the evidence in the data. MAP also accounts for prior knowledge.

**Why use a prior?**

Suppose I toss an ordinary coin three times and get heads every time.

The maximum likelihood estimate for the probability of heads is

$$\hat\theta_{\mathrm{MLE}}=1 $$

Yet for an ordinary coin I would expect the probability of heads to be closer to 0.5.

MAP lets me incorporate that expectation through a prior.

$$\hat{\theta}_{\mathrm{MAP}}
=\arg\max_{\theta}
\underbrace{P(X_{\mathrm{obs}}\mid\theta)}_{\text{Likelihood}}
\underbrace{P(\theta)}_{\text{Prior}}$$
