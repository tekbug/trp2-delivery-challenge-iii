# What other software factories do

Read on 14 December 2026. "Software factory" is a loose name. These are the parts worth taking.

| Source | Idea | What we do with it |
| --- | --- | --- |
| [StrongDM techniques](https://factory.strongdm.ai/techniques) | Clone the outside services' behaviour and test against the clone at volume | Build our own copy of the Halden Trail world, because real runs are limited to 3 |
| Same | Split interactive work from fully specified work | Discovery ends in a mold. Nobody answers questions after that |
| [the-startup](https://github.com/rsmdt/the-startup) `implement` | The builder sees a brief, the examiner sees the scenarios, and a failed build hears symptoms only | Same loop, with file permissions in place of "do not read" |
| Same | A broken environment is reported apart and costs no retry | Same |
| [Super Simple Software Factory](https://github.com/disler/super-simple-software-factory) | Plain code owns order, retries and acceptance. Agents fill bounded steps and return typed results | Same shape for our stages |
| Same | A tool list is not a boundary: compare the files before and after each agent | Check each builder's changes against what its step may touch |
| [Matt Pocock, `software-factory`](https://github.com/mattpocock/skills) | Every trigger speeds things up, so add the brakes first | Build the gate before the second builder |
| [Attractor](https://github.com/strongdm/attractor) | A factory as a graph of steps with checkpoints | Only the checkpoints: a restarted harness resumes its order |

**Where we differ.** the-startup passes a build at 90% and accepts 2 passes out of 3. For checks that move money we need every
check to pass on every run.

Attractor's three specifications are about 278 KB. We read the outline, not the whole text.
