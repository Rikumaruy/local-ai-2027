<p align="center">
  <img src="docs/cover.png" width="440" alt="The Complete Guide to Running AI Locally in 2027. From your first model to an offline workflow.">
</p>

# The Complete Guide to Running AI Locally in 2027

**From your first model to an offline workflow.**

I gave a small language model this meeting note.

> Could Luis send the figures by Monday? Nobody volunteered.

It created an assignment.

The model was running on a CPU. It took **326 milliseconds** to put a job on someone's desk that nobody had agreed to do.

That was one of twelve notes. The model got five exactly right. Four times it invented an assignment. [Here are the results and the run log](example/field-notes.md).

This guide shows you how to run a language model on your own computer, measure the trade between speed and mistakes, then build a small tool you can use with the internet disconnected. The example turns messy meeting notes into drafts for human review.

[Quick start](#quick-start) · [Hardware worksheet](docs/hardware.md) · [The twelve notes](example/notes.json) · [Scorecard](docs/scorecard.md) · [Troubleshooting](docs/troubleshooting.md)

## Quick start

Install [Python 3.11 or newer](https://www.python.org/downloads/). Clone this repository or [download the ZIP](https://github.com/metamorphicc/local-ai-2027/archive/refs/heads/main.zip) and open a terminal in the extracted folder. If your system uses `python3` or `py`, substitute it for `python` below.

```bash
git clone https://github.com/metamorphicc/local-ai-2027.git
cd local-ai-2027
python owl.py inspect
python owl.py size 8 4
python owl.py replay
```

The last three commands work with plain Python. They show hardware information, estimate raw weight storage and replay handwritten example answers. **Replay does not start a model.**

For real inference, install [Ollama](https://ollama.com/download) and open it. Download the weights while connected. The small model is deliberately easy to start with.

```bash
ollama pull qwen2.5:0.5b
python owl.py bench qwen2.5:0.5b
```

If a coding assistant reads [AGENTS.md](AGENTS.md) or [CLAUDE.md](CLAUDE.md), type `start` in the project folder for a guided session. You can also follow the eight steps below by yourself.

## 1. Pick a job small enough to finish

“I want a local assistant” gives you no stopping point. Write a job you could check in ten seconds.

| Input | Useful output | Failure worth catching |
|---|---|---|
| One meeting note | Owner and deadline | An offer becomes an assignment |
| A rough email | A shorter draft | The model changes the price |
| A paragraph of research | A quotation and its source | A paraphrase appears inside quotation marks |
| A list of expenses | A proposed category per line | The model changes an amount |

This guide uses the first row. Start with one active commitment per note. The model never gets a calendar, an email account or permission to assign work.

**Try this.** Fill out the first four lines of the [scorecard](docs/scorecard.md). Pick the mistake that would make you stop using the tool, even if it answered instantly.

## 2. Read your machine before you download anything

Run `python owl.py inspect`. Record physical RAM and free disk space. Find the memory available with your usual apps open. If you have a discrete GPU, record its dedicated memory separately.

Three different numbers matter.

- **Storage** is where the downloaded model lives.
- **Working memory** holds the weights, context cache and runtime buffers.
- **Processor placement** tells you where the computation happens. Check `ollama ps` while a model is loaded.

For an 8-billion-parameter model at exactly four bits per weight:

```text
8,000,000,000 × 4 bits ÷ 8 = 4,000,000,000 bytes ≈ 3.73 GiB
```

That is only the raw weight estimate. A machine with 4 GiB available has very little headroom in this example. The [hardware worksheet](docs/hardware.md) includes five model sizes, three precisions and the extra cost of a long context.

**Try this.** Compare `python owl.py size 14 4` with `python owl.py size 8 8`. The model with more parameters can have a smaller raw weight footprint.

## 3. Get the first answer

Choose the installer for your operating system. On Windows or macOS, open the desktop app. On Linux, use the service installed with your distribution or start `ollama serve` if no service is running.

```bash
ollama --version
ollama ls
ollama pull qwen2.5:0.5b
ollama run qwen2.5:0.5b
```

At the chat prompt, paste this:

> Read the note and give me only the person who agreed to act and the final deadline. Use null for anything missing. Note: Rin will test the build by Friday. The deadline was moved to Monday.

You want Rin and Monday. Ask again with “Rin finished testing yesterday.” The correct answer now has no active owner. Exit the chat with `/bye`.

If you get a connection error, begin with [the first failing command](docs/troubleshooting.md). Leave the network binding at its local default.

## 4. Choose a model by the mistakes it makes

Start with two sizes of the same family. This keeps the comparison easier to interpret. Here are the [Qwen 2.5 model tags](https://ollama.com/library/qwen2.5). Read the model card and license before choosing one for your use.

```bash
ollama pull qwen2.5:1.5b
ollama ls
python owl.py bench qwen2.5:0.5b
ollama ps
ollama stop qwen2.5:0.5b
python owl.py bench qwen2.5:1.5b
ollama ps
```

If the first model is already loaded, stop it before beginning a cold comparison. Allow the same background applications and power settings for both. Repeat the pair in reverse order. Copy the full digest and results onto your scorecard.

**Read the table one column at a time.**

| Result | What happened |
|---|---|
| match | Both fields agree exactly with the answer key, including intentional blanks |
| invented | A task appeared where no one had committed |
| missed | A real commitment disappeared |
| owner | The model named the wrong person |
| deadline | The right person got the wrong date |
| error | Output was malformed, incomplete or failed the field checks |

The scorer assigns one category per note. A wrong owner takes priority over a wrong deadline. Count errors in the total. Blank answers on every note would earn five matches despite missing all seven real assignments.

## 5. Separate speed from waiting

A model can generate text quickly and still make you wait while it loads. Owl uses non-streaming requests, so wall time measures the full round trip to a complete response. It does not measure time to first token.

```text
decode tokens per second = eval_count × 1,000,000,000 / eval_duration
```

Ollama reports these [durations in nanoseconds](https://docs.ollama.com/api/usage). For a hypothetical 20 tokens in half a second, the decode rate is 40 tokens per second. It says nothing about whether the model understood the deadline.

Record the first request separately. Owl takes the median of later valid responses and reports the count. Compare the number of rejected responses too. A model that fails on long examples can appear faster when those rows drop out.

**Try this.** Watch how quickly memory usage falls after `ollama stop MODEL_TAG`, replacing the placeholder with your actual tag. Stopping a model leaves its files on disk.

## 6. Turn a chat into a tool

Run:

```bash
python owl.py draft qwen2.5:0.5b
```

Paste one short fictional note when asked. For example, “Maya will send the draft by Friday.” The desired output is:

```json
{"owner": "Maya", "due": "Friday"}
```

Open [owl.py](owl.py). Three decisions make this small program useful.

1. **The reply has a shape.** The [structured output schema](https://docs.ollama.com/capabilities/structured-outputs) allows two fields. Each can hold a string or null.
2. **Python checks the reply.** Each nonempty value must appear literally in the note. A deadline without an owner is rejected. This catches many invented strings. It still allows the Luis mistake.
3. **A person holds the last step.** The program prints a draft. It never writes to a calendar.

The note is read through an input prompt so you can keep it out of the command itself. The script accepts at most 500 characters for a draft. Terminal history, scrollback and other software may still retain information. Start with fictional notes.

## 7. Make it work with the network disconnected

A local HTTP address tells you where your program sent the request. You also need to know what the receiving service does.

- Install the runtime and download the exact weights first. Confirm the full local tag with `ollama ls`.
- Read [Ollama's local-only settings](https://docs.ollama.com/faq). To disable cloud features, merge `"disable_ollama_cloud": true` into your existing `~/.ollama/server.json` configuration, preserving other settings, then restart Ollama. The runtime also supports `OLLAMA_NO_CLOUD=1` in its server environment.
- Use the supplied script directly. It calls the local inventory and chat endpoints at `127.0.0.1:11434`. It rejects obvious cloud tags and remote entries. The script cannot audit other applications on your computer.
- Disconnect from the network yourself when convenient. Leave your operating system's loopback interface available. Run `python owl.py draft qwen2.5:0.5b` with a **new** fictional note.
- Stop the model, reload it with another draft and compare the result. Record whether both requests worked. Reconnect whenever you are ready.

A successful disconnected run shows this particular workflow can operate offline. Review any extensions, file sync, logging and retention separately before using sensitive information.

## 8. Decide what stays on your machine

The best model for this job is the smallest one that handles your actual notes within your time budget. If neither candidate meets your requirements, keep the manual process.

Make a fresh set of notes before changing the prompt. Include cancellations, renamed owners, revised dates and no-action examples. Keep some notes hidden until you freeze the new prompt. Use the same hardware and compare the same items.

**One useful experiment.** Add a third field called `evidence`. Require a direct quotation showing a commitment. Update the schema, validator and scoring code together. Check whether the quoted sentence is a question, a cancellation or an actual promise. Measure how often the change repairs an invented task and how often it loses a real one.

When you finish, write a decision someone else can reproduce.

> I kept [model and digest] for [one task]. It got [count] of [total] right on unseen notes. The slowest acceptable response was [budget]. I still review [failure type] by hand.

## What is in this repository?

- [Owl](owl.py) — machine inventory, weight calculator, replay, benchmark and draft commands.
- [Example notes](example/notes.json) and [handwritten replay](example/replay.json) — inspect the scoring without downloading a model.
- [Measured run](example/field-notes.md) — a real CPU run, including rejected responses.
- [Troubleshooting](docs/troubleshooting.md) and [comparison sheet](docs/scorecard.md).
- [Offline tests](tests/test_owl.py) — run `python -m unittest discover -s tests -v`.
- [Manual hosted experiment](.github/workflows/live.yml) — downloads a runtime and two models on a GitHub runner. It uses only bundled fictional notes. A hosted run measures that runner. Use your own device for the decision.

## Why the owl?

The whole point of the exercise is to notice what happened in a quiet room. A single question mark can turn a promise into a suggestion. The owl is there to remind me to read the sentence twice.

The field guide format takes inspiration from [helicerat's roadmap](https://github.com/helicerat/trade-with-ai).
