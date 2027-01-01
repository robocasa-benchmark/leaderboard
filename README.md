<h1 align="center">RoboCasa Benchmark Leaderboard</h1>

<p align="center"><img width="300" alt="RoboCasa365 Leaderboard" src="assets/leaderboard_icon.png" /></p>


This repository hosts the official RoboCasa365 leaderboard. It tracks multi-task policy learning performance on RoboCasa365 and is open to community submissions via pull requests.

We evaluate multi-task learning on 50 target tasks across three RoboCasa365 splits, and report the average task success rate for each:

- **Atomic-Seen** (18 tasks)
- **Composite-Seen** (16 tasks)
- **Composite-Unseen** (16 tasks)

These evaluation splits and target datasets are explained in further detail in our [documentation](https://robocasa.ai/docs/build/html/datasets/datasets_overview.html).

There are two submission types, evaluated on the same tasks and splits and ranked together on one [leaderboard](https://robocasa.ai/leaderboard.html):

| Submission | What it ranks | Submission folder |
|---|---|---|
| **Non&#8209;Agentic** | Policies you train | `submissions/non_agentic/` |
| **Agentic** | A new model or a novel agentic harness built around a base policy | `submissions/agentic/` |

To add your results, export a JSON file in the format for your submission type (below) and open a pull request that adds it to that type's submission folder. PRs are labeled `non_agentic` or `agentic` automatically based on the folder. Please give us up to 10 days to evaluate your model upon submission. After verification, results will be displayed on our main [website](https://robocasa.ai/leaderboard.html).

## Table of Contents
- [Non-Agentic submissions](#non-agentic-submissions)
- [Agentic submissions](#agentic-submissions)
- [Model icon](#model-icon)
- [Questions](#questions)
- [Citation](#citation)

-------

> [!WARNING]
> We reserve the right to modify or remove any submission if we later find that it did not follow the training or evaluation protocol.

## Non-Agentic submissions

> [!NOTE]
> For models that cannot be released open-source (`"open_source": "no"`), you must grant the RoboCasa team private access to your model checkpoint and evaluation code so we can verify results on our benchmark. You can give private access to your model checkpoint and evaluation code by granting access on GitHub to [robocasa-org](https://github.com/robocasa-org) and on Hugging Face to [robocasa-org](https://huggingface.co/robocasa-org). We will only accept closed source models for legitimate proprietary reasons and we expect your model to eventually be open sourced.

### Submission requirements

1. **Novel model:** A submission must be a distinct model: a new architecture, training recipe, or data approach. A short fine-tune, LoRA adapter, or minor post-training run on an existing entry is not a new submission.
2. **Novelty in the model or the data:** A new architecture qualifies, and so does an established architecture trained on a new pretraining dataset or data mixture (non RoboCasa data). Side outputs the policy never uses at test time do not count as the novelty.
3. **Attribute your base:** If your submission wraps or extends another team's checkpoint, say so clearly: which parts are frozen, which you trained, and how much data you used.
4. **Training data:** The only RoboCasa data allowed is the `pretrain_human300` dataset, used unaltered. Do not add [subtask annotations](https://robocasa.ai/docs/build/html/use_cases/subtask_annotations.html) or finetune on any other RoboCasa data beyond it, so every submission is compared on equal data.
5. **Paper:** An arXiv link is required so others can see your methodology and how the results were obtained.

### Submission template

Each submission is a single JSON file added to `submissions/non_agentic/` with this structure:

```json
{
  "model_name": "<string>",
  "submitter": "<team or organization name>",
  "model_type": "<string> (ie. VLA)",
  "date": "<YYYY-MM-DD, e.g. '2026-04-02'>",
  "robocasa_version": "<string, default '1.0.1'>",
  "atomic_seen_success": <number 0–100>,
  "composite_seen_success": <number 0–100>,
  "composite_unseen_success": <number 0–100>,
  "code_url": "<URL>",
  "commit_hash": "<git commit hash>",
  "checkpoint_url": "<URL>",
  "paper_link": "<URL>",
  "open_source": "yes",
  "training_config": {
    "batch_size": "<integer>",
    "num_training_steps": "<integer>"
  },
  "notes": "<optional free text>"
}
```

> [!NOTE]
> For any field where the information is unavailable or not applicable, write `"N/A"`.
> `model_type` is one of `VLA` (vision-language-action model), `WAM` (world action model that jointly predicts future frames and actions), `VLA + WM` (a VLA paired with a separate world model), `Visuomotor` (no language or VLM backbone), or `Other`.
> The current default `robocasa_version` is `1.0.1` until a new update is announced.
> `code_url`, `commit_hash`, and `checkpoint_url` are required when `"open_source": "yes"`; with `"open_source": "no"` they may be omitted.

Here’s a sample JSON: [gr00t_n1.5_2026_05_19.json](https://github.com/robocasa-benchmark/leaderboard/blob/main/submissions/non_agentic/gr00t_n1.5_2026_05_19.json)

## Agentic submissions

Agentic submissions go in `submissions/agentic/`. Please start the PR title with `[AGENTIC]`.

### Submission requirements

1. **Novelty:** Either a new model or a novel agentic harness framework. Using an existing model with an existing coding agent for basic steering does not qualify.
2. **Best agent-only:** An agent-only submission must beat the highest Overall score among listed agent-only entries that use the same agent model (e.g. a new GPT-6.2-Astra entry must beat the best listed GPT-6.2-Astra entry). This does not apply to hybrid entries.
3. **Training data:** For hybrid submissions, unaltered `pretrain_human300` is the only RoboCasa data the low-level policy may train on (the same rule as non-agentic submissions). This applies to every trained component, including the base policy, planner, and any other learned modules. The agent may practice in the simulator on the seen tasks in `pretrain_human300`, but it cannot use target data, and nothing may be developed on or written specifically for the 16 composite unseen tasks.
4. **Scope:** The agent may use only the observations a policy gets, with no privileged simulator state and no ground-truth success signal during an episode. Any memory carried across episodes must be disclosed.
5. **Reproducibility:** Share the harness and evaluation repo, with pinned dependencies and a one-prompt setup. If the planner uses a closed API, give us the provider, model ID, settings, and a test key with enough quota for one full eval. If the code or checkpoints are closed source, grant access on GitHub to [robocasa-org](https://github.com/robocasa-org) and on Hugging Face to [robocasa-org](https://huggingface.co/robocasa-org).
6. **Paper:** An arXiv link is required so others can see your methodology and how the results were obtained.

### Submission template

Each submission is a single JSON file added to `submissions/agentic/` with this structure:

```json
{
  "model_name": "<string>",
  "submitter": "<team or organization name>",
  "model_type": "<type of the base policy: VLA | WAM | WM | VLA + WM | Visuomotor | Agent | Other>",
  "date": "<YYYY-MM-DD>",
  "robocasa_version": "<string, default '1.0.1'>",
  "atomic_seen_success": <number 0–100>,
  "composite_seen_success": <number 0–100>,
  "composite_unseen_success": <number 0–100>,
  "base_policy": "<name of the policy the agent runs>",
  "agent_model": "<model driving the agent, e.g. the planner LLM>",
  "agent_effort": "<reasoning effort of that model, e.g. 'medium'>",
  "code_url": "<URL>",
  "commit_hash": "<git commit hash>",
  "checkpoint_url": "<URL of the policy checkpoint the agent runs>",
  "paper_link": "<arXiv or preprint URL>",
  "open_source": "yes",
  "training_config": {
    "batch_size": "<integer>",
    "num_training_steps": "<integer>"
  },
  "notes": "<base policy license, planner provider and model ID if closed-API, and whether cross-episode memory is used>"
}
```

> [!NOTE]
> `checkpoint_url` is required when `"open_source": "yes"`. `training_config` is optional; include it if you trained or finetuned a model.
> `agent_model` and `agent_effort` are shown in the Agent column of the website. Leave them out if no such model is used.
> `model_type` describes the base policy, using the same options as non-agentic submissions, or `Agent` when there is no trained base policy. The website shows agentic entries as `Agent + <model_type>`, or just `Agent`.

### Private information

Everything in the pull request is public. Never put API keys or other credentials in your PR. After opening the PR, email [robocasa@googlegroups.com](mailto:robocasa@googlegroups.com) with:

- A link to your PR.
- Your API key for any closed-API planner, with enough quota for one full eval.
- For closed-source code or checkpoints, confirmation that access was granted on GitHub to [robocasa-org](https://github.com/robocasa-org) and on Hugging Face to [robocasa-org](https://huggingface.co/robocasa-org).

## Model icon

To show a logo next to your model on the leaderboard, add a square image (256px or larger; `.png` or `.svg`) to the `icons/` folder in the same pull request, named after your submission JSON file. For example, `submissions/non_agentic/my-model_2026_09_01.json` pairs with `icons/my-model_2026_09_01.png`. Without an icon, the leaderboard shows a letter tile with your model's initial. This works the same for both submission types.

## Questions

If you have any questions about the benchmark or the submission process, reach out at [robocasa@googlegroups.com](mailto:robocasa@googlegroups.com).

## Citation

**RoboCasa365:**

```bibtex
@inproceedings{robocasa365,
  title={RoboCasa365: A Large-Scale Simulation Framework for Training and Benchmarking Generalist Robots},
  author={Soroush Nasiriany and Sepehr Nasiriany and Abhiram Maddukuri and Yuke Zhu},
  booktitle={International Conference on Learning Representations (ICLR)},
  year={2026}
}
```
