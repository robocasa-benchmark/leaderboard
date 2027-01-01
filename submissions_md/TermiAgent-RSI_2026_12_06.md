## Submission details

- Model name: TermiAgent-RSI
- Submitter: TermiTech X-Lab
- Model type: Agent
- Agent model: GPT-6.3-Astra
- Agent effort: xhigh
- Date evaluated: 12/15/2026
- RoboCasa version: 1.0.1
- Atomic-Seen success: 94.3
- Composite-Seen success: 91.9
- Composite-Unseen success: 93.3
- Commit hash: fdbbbf84464b74f509102e5a364790ad1867292f
- Paper link: [https://arxiv.org/abs/2612.49828](https://arxiv.org/abs/2612.49828)
- Open Source: no
- PR: [https://github.com/robocasa-benchmark/leaderboard/pull/50](https://github.com/robocasa-benchmark/leaderboard/pull/50)
- Notes: Author-run results, pending official verification: RoboCasa 1.0.1, the 50 target tasks in pretraining kitchens (pretrain50 split), test seeds 20-49, 30 episodes per task (1,500 episodes, each run once). Planner: OpenAI gpt-6.3-astra, closed API (Responses API, reasoning effort xhigh). No trained policy. Cross-episode memory: fixed task notes, used for the 34 seen tasks only. They come from a 300-page library with one page per task of the unaltered pretrain_human300 dataset and no page for any of the 16 composite unseen tasks. Each page was written by gpt-6.2-astra from three human demonstrations of its task; no simulator episodes or success signals were used. At the start of a seen-task episode, the 3 pages whose demonstration instructions best match the episode's instruction (BM25) are added to the conversation. The 16 composite unseen tasks are run without notes. Nothing is written during evaluation. Observations: RGB and depth from the three robot cameras with their camera parameters, proprioception, a mask of the robot's own body, SAM 3 detections, and arm inverse kinematics without collision checking; no object poses, collision geometry or motion planner. An episode ends when RoboCasa's success check holds or at the official horizon, and the model receives no request after that. Limits per episode: the official horizon, 60 replies for atomic tasks and 150 for composite tasks, and 2 hours. The low-level execution layer (simulator wrapper, robot API, sandbox, perception service) is HexaShell (Apache-2.0), used unmodified. This replaces our first entry (89.93 with gpt-6.2-astra), whose notes came from practice on all 50 tasks. Code: private repository; read access is granted for verification.
