# When the first run fails

Start with the first command that fails. Avoid changing drivers, runtimes and model versions in one pass.

| Symptom | Smallest useful check | Next move |
|---|---|---|
| Python is missing | `python --version` | Try `py -3` on Windows or `python3` elsewhere. Install Python 3.11+ if necessary. |
| Cannot open owl.py | Look for README.md and owl.py in the current folder | Open a terminal in the extracted repository root. |
| Connection refused | `ollama ls` | Open the Ollama desktop app or run `ollama serve` in another terminal. Owl expects 127.0.0.1 on port 11434. |
| Address in use | `ollama ls` already works | One service is enough. Leave the existing service running. |
| Model missing | `ollama ls` | Copy the entire local tag, including the part after the colon. Run the pull command while online if missing. |
| First request times out | Watch memory pressure and `ollama ps` | Try a smaller model. Owl sets a 120-second HTTP socket timeout. |
| Incomplete response | Inspect the outcome and model type | Try an instruction model that handles short JSON responses. For experiments, increase `num_predict` in a separate branch and record the change. |
| Valid JSON but an error | Compare each string with the exact input | The parser rejects invented names, rewritten dates, extra fields and a deadline without an owner. |
| High token rate, slow reply | Compare wall time with decode time | Check loading and prompt processing. A tiny answer can have a fast decode rate while the full request is slow. |
| Good results only on reruns | Check which model was already loaded | Use `ollama stop MODEL_TAG` before each first request and keep repeated runs separate. |
| Result changes after an update | Compare model digests and runtime versions | Keep the prior measurements separate. Recheck all twelve notes. |

## State and cleanup

`ollama stop MODEL_TAG` unloads a model. The downloaded files remain available. If you decide to reclaim disk space, check the exact name first. [The CLI reference](https://docs.ollama.com/cli) describes the separate removal command.

`python owl.py replay` uses only the example files. If replay works and the live run fails, check runtime availability, then the model, then the response. A service failure stops the command. A bad individual reply earns an error and the benchmark moves on. Exit code 2 means one or more individual responses failed validation. Exit code 1 means the run stopped. A completed run can still include wrong answers.

[Return to the guide](../README.md).
