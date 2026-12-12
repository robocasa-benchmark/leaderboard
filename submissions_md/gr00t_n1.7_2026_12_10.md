## Submission details

- Model name: GR00T N1.7
- Submitter: RoboCasa Team
- Model type: VLA
- Date evaluated: 12/10/2026
- RoboCasa version: 1.0.1
- Atomic-Seen success: 65.4
- Composite-Seen success: 13.5
- Composite-Unseen success: 6.0
- Code URL: [https://github.com/robocasa-benchmark/GR00T-N1.7](https://github.com/robocasa-benchmark/GR00T-N1.7)
- Checkpoint URL: [https://huggingface.co/sepnasiriany/gr00t-n1.7-robocasa365-pretrain-human300](https://huggingface.co/sepnasiriany/gr00t-n1.7-robocasa365-pretrain-human300)
- Commit hash: ab19d1c00332c894239afdb27128740a816f3940
- Paper link: [https://arxiv.org/abs/2503.14734](https://arxiv.org/abs/2503.14734)
- Open Source: yes
- Batch size: 512
- Number of training steps: 60,000
- Notes: GR00T N1.7 was fine-tuned from the released checkpoint on unaltered pretrain_human300 for 60,000 steps at a global batch size of 512 (16 GH200 GPUs, learning rate 1e-4 with cosine decay), with the vision encoder, projector and diffusion action head trainable and the language model frozen, using a 16-step action horizon.
