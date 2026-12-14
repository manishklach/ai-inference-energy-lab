# Public CI review after v0.3.0

At baseline 724a437 the most recent 30 public runs returned by GitHub Actions had success conclusions. No failure in this sample establishes a billing problem. No private workflow was queried.

| Public run | Job seconds | Of those, pip install |
|---|---:|---:|
| [#42 traffic](https://github.com/manishklach/ai-inference-energy-lab/actions/runs/49164184177) | 16 | 5 |
| [#42 Observatory](https://github.com/manishklach/ai-inference-energy-lab/actions/runs/49164184169) · 3.10 / 3.12 | 18 / 9 | 3 / 4 |
| [#43 traffic](https://github.com/manishklach/ai-inference-energy-lab/actions/runs/49164563330) | 8 | 2 |
| [#43 Observatory](https://github.com/manishklach/ai-inference-energy-lab/actions/runs/49164563395) · 3.10 / 3.12 | 12 / 12 | 3 / 7 |
| [Main replay](https://github.com/manishklach/ai-inference-energy-lab/actions/runs/49164636037) | 11 | 5 |

Reproduce with `gh api repos/manishklach/ai-inference-energy-lab/actions/runs/RUN_ID/jobs` replacing RUN_ID. Subtract started_at from completed_at for each job and installation step. The two PRs used 43 and 32 summed runner-seconds. Parallel runtimes overlap. These are neither billed minutes nor end-to-end waiting times.

**Fast required.** Keep replay, cpu (3.10) and cpu (3.12) on every PR, including documentation. Preserve both installs, tests, CLI smoke, tamper controls and separate verification. Add the installed walkthrough outside the source tree.

**Change-sensitive.** Documentation links, kernel replay, adapter tests and packaging are candidates for selective execution if they grow. Today they stay required. Neither an expensive archive replay nor a redundant compatibility job was identified. Caching a dependency-free root install adds complexity without demonstrated benefit.

**Extended.** No checks moved. New compatibility versions or long integrations would need separate measurement before scheduling. No paid hardware.

**Only redundant PR revisions are cancelled.** Group by workflow and PR number. Keep main and manual runs independent. An isolated push saves zero. A superseded revision could save the unspent fraction of roughly 32–43 job-seconds under the sampled conditions. Cancellation races and setup overhead limit savings. Check the latest SHA before merging.
