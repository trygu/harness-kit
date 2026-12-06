# Done

Done means proven, not finished-looking. An agent loop exits on green
proof, never on the appearance of completion.

- Declare the proof before looping: the command whose green means the
  work is done. The project map (`AGENTS.md` section 5) declares it.
- Run the proof; do not assume it. A diff nobody ran is a hypothesis.
- Red proof keeps the loop alive: fix and re-run. When the proof will
  not go green, stop and escalate — a loop that cannot exit on proof
  must exit on escalation, never on optimism.
- Proof is a command, not a story: anyone — CI, a reviewer, the next
  agent — must be able to re-run it and see the same verdict.