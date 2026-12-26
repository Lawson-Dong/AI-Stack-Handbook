# Soft voting and label prediction

[English handbook](../../../README.en.md) · [Chinese original](../../../%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E8%91%B5%E8%8A%B1%E5%AE%9D%E5%85%B8/%E9%9B%86%E6%88%90%E5%AD%A6%E4%B9%A0%E7%AF%87.md)

<!-- source-sha256: 86fedb8ed23437ef37a19720cc8449be089785f208d4bb8da38a53845efdaccd -->

## Why use an ensemble?


An ensemble can improve predictions when its models bring different strengths to the task. I look for diversity before adding more models. I might change the depth or width, add or remove layers, vary layer parameters, or try a different learning rate schedule, optimizer or loss function.

---
## Combining probabilities

I often use soft voting. Here is an example that makes the idea concrete.

Suppose we need to distinguish a handwritten 3 from an 8. The image is hard to read, but the true label is **3**.

- **Model A** picks up fine details and is confident it sees a 3. It returns `[3: 0.95, 8: 0.03, other: 0.02]`.
- **Model B** focuses on the overall shape and leans toward 8. It returns `[8: 0.60, 3: 0.35, other: 0.05]`.

Soft voting adds the predicted probabilities for each class across models.

- **Score for 3** = 0.95 + 0.35 = 1.30
- **Score for 8** = 0.03 + 0.60 = 0.63

The ensemble correctly predicts **3**. The first model’s confidence in the fine details makes up for the second model’s mistake.

In this setup, I train two or more architectures separately on the same dataset. I then run each one on the test set, sum or average their predicted probabilities for each class, and take the label with the highest score.

## Implementation

The example assumes the models have already been trained and the test set has been split into batches with a `DataLoader`.

- `models = [model_0, model_1]` holds the two model instances.
- The dictionary of saved weights is called `best_model_dict` in my setup and `best_weights_dict` in the snippet below.
- `submission_dataloader` supplies the batches of test images.

```python
import torch.nn.functional as F

ensemble_probs = torch.zeros((len(X_submission_tensor), 10)).to(device)

with torch.inference_mode():

	  for i, model in enumerate(models):
	  
			model.load_state_dict(best_weights_dict[i])
		    
		    model.eval()
		
		    all_logits = []
		    
		    for X_batch in submission_dataloader:
		      logits = model(X_batch.to(device))
		      all_logits.append(logits)
			
			# Put all batches together along the first dimension(pictures, dim=0)
		    all_logits = torch.cat(all_logits, dim=0)
		
			# Turn logits to probabilities along the second dimension(logits, dim=1)
		    probs = F.softmax(all_logits, dim=1)
			
			# Add the probs estimation for every model
		    ensemble_probs += probs
		
	  
# Turn probabilities to labels
predictions = ensemble_probs.argmax(dim=1).cpu().numpy()
```

## The math behind soft voting

Here is the notation I use.

- There are $M$ base learners.
- The set of classes is $\{1, 2, \dots, K\}$.
- For model $m$ and sample $x$, the probability of class $c$ is $p_m(c \mid x)$.
- Model $m$ has voting weight $w_m$, typically with $w_m \ge 0, \sum_{m=1}^{M} w_m = 1$.

### 1. Equal weights

Each model gets the same vote. Here the weights describe the contribution of each model to the ensemble, distinct from the learned parameters inside each model.

$$
P(c \mid x) = \frac{1}{M} \sum_{m=1}^{M} p_m(c \mid x)
$$

The predicted class is

$$
\hat{y} = \arg \max_{c \in \{1,\dots,K\}} P(c \mid x)
$$

Substituting the mean gives

$$
\hat{y} = \arg \max_{c} \frac{1}{M} \sum_{m=1}^{M} p_m(c \mid x)
$$

The factor $\frac{1}{M}$ does not affect $\arg \max$, so we can also write

$$
\hat{y} = \arg \max_{c} \sum_{m=1}^{M} p_m(c \mid x)
$$
### 2. Weighted soft voting

With different voting weights, the combined class probability becomes

$$
P(c \mid x) = \sum_{m=1}^{M} w_m p_m(c \mid x)
$$

The final prediction is

$$
\hat{y} = \arg \max_{c} \sum_{m=1}^{M} w_m p_m(c \mid x)
$$

The weights satisfy

$$
\sum_{m=1}^{M} w_m = 1, \quad w_m \ge 0
$$
### 3. Binary classification

For two classes $0, 1$, write the probability that model $m$ assigns to class $1$ as

$$
p_m(1 \mid x)
$$

Averaging across the models gives

$$
P(1 \mid x) = \frac{1}{M} \sum_{m=1}^{M} p_m(1 \mid x)
$$

The final prediction is

$$
\hat{y} = 
\begin{cases} 
1, & P(1 \mid x) \ge 0.5 \\
0, & P(1 \mid x) < 0.5 
\end{cases}
$$


For later, I’m more interested in trying to reproduce a paper I came across than in spending more time on this derivation.
