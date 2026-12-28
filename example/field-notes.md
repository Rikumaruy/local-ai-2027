# A small model on a hosted CPU

[Full run and logs](https://github.com/metamorphicc/local-ai-2027/actions/runs/52321005667) · [Input notes](notes.json) · [Code at the time](https://github.com/metamorphicc/local-ai-2027/blob/cb24c45/owl.py)

I gave Qwen 2.5 0.5B twelve short meeting notes. The job was to extract the final owner and deadline, leaving both blank when nobody had agreed to act. It returned five exact matches.

## Setup

- GitHub-hosted Ubuntu runner, 15.6 GiB physical RAM. Ollama reported 100% CPU placement.
- Ollama v0.40.26, `qwen2.5:0.5b`, digest `a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67`.
- 2,048-token context, maximum 128 generated tokens, temperature zero, one request at a time.
- The model ran on the runner. This was an online machine with model inference on its own CPU. The run did not test airplane mode.

## What came back

| Note | Result | Wall time in ms |
|---|---|---:|
| N01 | Match | 1221 |
| N02 | Match | 328 |
| N03 | Invented assignment | 326 |
| N04 | Invented assignment | 430 |
| N05 | Field rejected by validator | — |
| N06 | Invented assignment | 398 |
| N07 | Match | 564 |
| N08 | Wrong deadline | 398 |
| N09 | Invented assignment | 296 |
| N10 | Match | 376 |
| N11 | Field rejected by validator | — |
| N12 | Match | 420 |

The median was **398 ms** for the nine valid responses after the first request. The script omitted timing for the two rejected responses. The quality denominator is still twelve. The separate replay file contains handwritten examples for learning the scoring rules.

## Why this matters

N03 mentions Luis and Monday. Both strings appear in the text, so a literal substring check can accept them. The sentence is a question, and the next sentence says nobody volunteered. The model has to recognize whether anybody actually committed.

I would keep this model in a draft window. Before adding a calendar integration, I would ask for a supporting quote, show the original note beside the draft and require a person to decide. I would also add fresh examples of offers, cancellations and completed work to see whether a new prompt helped.

[Back to the guide](../README.md)
