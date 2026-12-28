# How much model fits?

Start with the exact machine and the one task you care about. A laptop that feels fine for extracting a date can become frustrating when you paste a manual into it.

## Read the numbers

Run `python owl.py inspect`. Owl prints the OS, machine architecture, Python version, total physical memory when available and free space on the current volume. On a VM or in a container, check the actual allocation separately. The model store can be on another volume.

| Machine | What to look at while generating |
|---|---|
| Windows | Task Manager → Performance → Memory and GPU. Distinguish dedicated GPU memory from shared memory. |
| macOS | Activity Monitor → Memory. Watch memory pressure and swap. CPU and GPU share memory on Apple silicon. |
| Linux | `free -h` for host memory. Use the vendor utility for your device, such as `nvidia-smi` on supported NVIDIA systems. |

With a model loaded, use `ollama ps` to inspect placement. Record what you see. Do not add system memory and dedicated GPU memory together and assume the result behaves like a single fast GPU.

## Back-of-the-envelope sizing

```text
raw weight GiB = parameter count × bits per weight / 8 / 1,073,741,824
```

| Parameters | 4 bits | 8 bits | 16 bits |
|---:|---:|---:|---:|
| 0.5 billion | 0.23 GiB | 0.47 GiB | 0.93 GiB |
| 3 billion | 1.40 GiB | 2.79 GiB | 5.59 GiB |
| 8 billion | 3.73 GiB | 7.45 GiB | 14.90 GiB |
| 14 billion | 6.52 GiB | 13.04 GiB | 26.08 GiB |
| 32 billion | 14.90 GiB | 29.80 GiB | 59.60 GiB |

These figures assume every parameter uses exactly the listed precision. Quantization stores compressed weights, often with extra scales, blocks and mixed precision. A tag may round its parameter count. A download, raw weights and a running process can all have different sizes.

## The second bill

A model can keep previously computed keys and values in memory while it generates. For a conventional transformer with a full cache, the following is a useful estimate per independent sequence.

```text
KV bytes ≈ 2 × layers × tokens × KV heads × head dimension × bytes per element
```

Example architecture: 32 layers, 8 KV heads, 128 dimensions, two bytes per element. At 2,048 tokens this cache is 256 MiB. At 8,192 tokens it is 1 GiB. Allocation, sliding windows, cache quantization and shared prefixes can change the result. Add runtime buffers and the rest of the machine's workload. Never infer the cache precision from the weight precision.

## A decision procedure

1. Close unrelated heavy tasks. Write down available memory and free space on the model volume.
2. Start with one small model and one short request. Observe peak memory, processor placement and responsiveness while it runs.
3. Repeat with the context size your application needs. Include room for the answer and prompt formatting.
4. If the machine starts swapping or becomes sluggish, stop the model. Reduce context, choose a smaller model or try a more compact quantization. Change one variable at a time.
5. Increase model size only to address a mistake you can reproduce. Compare the same notes.

Read the official notes on [context length](https://docs.ollama.com/context-length) and [model placement](https://docs.ollama.com/faq). [Return to the guide](../README.md).
