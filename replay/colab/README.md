# The replay again, on rented machines (17 and 18 December 2026)

**Where this stands.** Finished on 18 December; all four machines are stopped. The build of 16 December reproduced byte for byte, the wider checks it had no room for were run, the published proof of GRH was checked by one independent checker, and the step from that proof to the test was checked here in two halves and by con-leche on the compiled files, for two projects (for the second, the two-halves route stopped one step short: its compare run was killed for memory). A limit on these machines kept Lean itself from loading the whole proof, so that check was run on gembox, the 27 GB shared Linux machine the study was written on, for both projects (`../direct.sh`).

On 17 December Ko asked for the study to be rebased and its checks run again. The build of 16 December (`../replay.sh`, on gembox, under a 12 GB cap) had left three things undone for want of memory and time: a second kernel on the whole project, anything that touches the proof of GRH, and any test of Mathlib's cache of compiled files. Four Colab machines did those, and repeated the 16 December replay from a fresh download first.

These scripts are kept as the record of how the runs were made. They were run from one machine with the `colab` command-line tool signed in, and were not tested again after being moved into this package (two paths in `launch.sh` were changed for it).

**The results are in `../../REVIEW.md`, section 4**, written for a reader who was not here. Memory sizes here and there are in units of 2³⁰ bytes, as the tools report them. This file is about how the run was made: the machines, the fence around other people's code, the tools, what went wrong, and how to repeat it.

| machine | shape | what it did | REVIEW |
|---|---|---|---|
| `cond` | 8 threads, 51 GB (`--high-mem`) | the 16 December replay again with the same scripts; then nanoda on every constant of the project, and on every constant that is loaded with it; then `leanchecker --fresh` | 4.3 |
| `src` | 24 threads, 47 GB (`--tpu V5E1`, used for its CPUs) | Mathlib and its dependencies compiled from source with no cache, compared with the cache file by file and constant by constant; then the project on top; then con-leche on both | 4.4, 4.5 |
| `uncond` | 8 threads, 51 GB (`--high-mem`) | the community repository's cache of the November proof restored; the project compiled inside it; the two files that plug in the proof of GRH, compiled against a stand-in for it and exported; con-leche on the real compiled proof | 4.7 |
| `export` | 12 threads, 53 GB (`--gpu L4`, used for its memory and CPUs) | Sutherland's published export of the proof, checked against the hashes on his page and then by con-leche; then the two exports from `uncond` checked against it | 4.6, 4.7 |

## How third-party code was kept in

The projects are other people's code, and compiling Lean runs it. On gembox that happens inside `../replay.sh`'s sandbox. A Colab machine refuses `unshare`, so the fence there is this one:

1. `vm/driver.py` runs as root, detached. It makes `/work` for the user `nobody` and keeps the kit in `/content/k`, which `nobody` cannot write. Before anything else it shows that the fence holds: as `nobody` under the seccomp network filter, a connection to pypi.org must fail. If it does not fail, nothing third-party runs.
2. Root installs what is trusted here, with the network: the Lean toolchain v4.33.1 through elan, and `leanprover/lean4export` at `15f6055` with `MainFile.lean` added. `nanoda_bin` goes up with the kit and its sha256 is checked.
3. `vm/fetch_ROLE.sh` runs as `nobody` **with** the network: `git clone` at pinned commits, Mathlib's cache tool, on `uncond` the community repository's cache script, which I read first (it calls git, curl, Lake and leantar and executes nothing it downloads), and on `export` two files from Sutherland's page. No project module is compiled in this phase.
4. `vm/work_ROLE.sh` runs as `nobody` **under the filter for its whole length**. Every compile of third-party source and every load of a downloaded compiled file happens here, with no network and no route to the machine's metadata server. Each step is run by `vm/rt.py`, which records its time, exit code and largest process.
5. Root never opens a path under `/work`. Results leave through `vm/collect_cell.py`, which has `vm/pack.py` pack `/work/out` as `nobody`, under the filter, into a file root opened. `collect.sh` on gembox fetches that every five minutes and unpacks it with Python's `data` filter (`unpack.py`), then stops each machine when its driver reports done.
6. A script added to a machine after its start (`vm/extra.py ROLE SCRIPT SECONDS`) runs the same way: as `nobody`, under the filter, through `rt.py`.

`vm/work_smoke.sh` is a two-minute test of all of this on a small machine, run before the long ones. It showed, as `nobody` under the filter: pypi.org does not resolve, the metadata server refuses the connection, the kit is not writable, both controls behave, and the two entry points of the exporter give the same bytes.

con-leche is third-party code as well. Root fetches its source at the two commits Sutherland's page names and installs Lean v4.36.0 (`vm/cl_setup.py`, which builds and runs nothing). The build and every run are `nobody`'s, under the filter (`vm/cl_lib.sh`).

## The limit that changed the plan

A Colab machine has `vm.max_map_count = 65530`, and `/proc/sys` is mounted read-only, so not even root can raise it. Lean maps every compiled module it imports into memory, one mapping each. The November proof has about 164,000 modules. So **no Lean process on a Colab machine can `import Main`**: it dies at 65,532 mappings with "failed to read file" on a file that is there (`out/uncond/bridge.out`, `dbg_maps.out`). Memory is not what stops it: the process had reached 2.6 GB on a machine with 51.

I did not try to get around the limit by remounting `/proc/sys`. It is the platform's boundary, not an accident. The route taken instead needs no process to load the whole proof (`vm/cl_uncond.sh`):

1. A module of one's own named `Main` that imports the proof's `Statements` and declares the two headline theorems as **axioms** with their statements unchanged: an import, two axioms and a comment.
2. The two files that plug the proof into the test (`GRHBridge.lean`, `Unconditional.lean`) are compiled against it, unchanged. Each of their theorems now rests on the three standard axioms and that one.
3. The compiled result is replayed by Lean's kernel, exported, and checked by nanoda with the one axiom permitted. With the axiom not permitted nanoda must refuse, and does.
4. The export goes to machine `export` (`relay.sh`, through gembox), where con-leche's `--compare` run checks Sutherland's published export of the proof and then accepts the axiom only if that export holds a theorem of the same name and statement, with everything the statement reads identical in both.

What this does and does not show is said in `REVIEW.md`, section 4.7. Two more checks came after it and are described there: con-leche reading the restored compiled files directly, which the limit does not stop because it does not map them, and Lean itself importing the whole proof on gembox, where the limit is 1,048,576 (`../direct.sh`).

## The new tools

- `AllNames.lean` lists, from inside Lean, every constant the project's modules declare and every constant loaded with them, leaving out what is marked unsafe or partial and what depends on an axiom other than the three standard ones. It prints what it leaves out, and what an export of each list should contain by kind, by lean4export's own rule.
- `MainFile.lean` is a second entry point for lean4export that reads the names from a file. The stock one reads each from the command line as a name literal, which cannot spell a private name. Everything after the names are read is the stock code. For names both can spell, the two write the same bytes (checked on gembox and on Colab).
- `CompareOleans.lean` reads two compiled files of the same module and compares their imports and every constant: name, universe parameters, type, value, and for inductive types, constructors and recursors their other fields. It reports separately constants that are equal only up to the names of bound variables. Tested on gembox against a tree where one module's file was swapped for another's, which it reports. `ShowConst.lean` prints one constant from both copies. On `src` the version that names the constants ran under the name `CompareOleans2.lean` (`vm/extra_src.sh`); it is the file kept here, byte for byte.
- `export_fingerprint.py` makes a table with one line of hashes for each constant of an export, with and without the names of bound variables, and compares two tables. It is how two exports whose bytes differ can be said to hold the same constants. Tested on two copies of one export (no difference), on one with a binder renamed and on one with a value changed and a definition dropped (each reported as what it is). `export_show.py` prints a constant's type from an export with every binder's name.
- `compare_1216.py` sets the outputs of `cond` beside those of 16 December in `../`.
- `Probe.lean` prints the options a module is elaborated with. `UCheck.lean` restates three of the unconditional theorems with `Nat.Prime` spelled out and asks for their axioms.
- `vm/cmp_bytes.py`, `vm/hashtree.py`, `vm/cmp_manifest.py`: sha256 comparisons of compiled files.
- `relay.sh` carries a file from one machine to another through gembox: only when its sha256 matches the one the first machine printed, in 30 MB parts, joined and checked again on the far side. `copy_out.sh` copies what came back into `out/`, leaving out the large tables and the packed exports.

## What went wrong on the way

- elan sets a default toolchain without installing it; the first trial stopped at "lake: not found". The driver now runs `elan toolchain install`.
- `leanchecker --help` is not a help flag: with no module named it replays everything on its search path. It hung the first trial's setup until killed.
- Two machines in a row landed in `europe-west4` and never answered (`SSL: WRONG_VERSION_NUMBER` on every call for five minutes). Each was stopped and replaced; the third landed in `asia-southeast1` and answered at once.
- `leanchecker` on `cond` with 8 threads was killed by the machine at 48.7 GB: it replays its targets in parallel, an environment each. Run again with 2 threads (`vm/extra_cond.sh`): 32 minutes, 21.9 GB.
- The collect cell put the network filter on a child process from inside the notebook kernel (`preexec_fn`), and with the kernel's several threads that hung now and then. The packing is now a process of its own (`vm/pack.py`).
- A cell sent to a machine that is working sometimes gets no reply at all, while the next one is answered in two seconds. The collector lost three polls in a row to that, seven minutes each. It now tries three times a poll with a short timeout, and has not missed since.
- The mapping limit above. It cost the direct compile of the two bridge files and an hour of finding out why a file that exists "failed to read".
- `export_fingerprint.py` was not in the kit of the machine that needed it first; the step failed in a second and was run again. `launch.sh` now sends it.
- `src` had finished and reported done before I asked it for one more step. Its state file was put back to "hold", the step run through `vm/extra.py`, and the state restored, after which the collector stopped the machine.
- The first version of `export_show.py` took the key `ie` to be first in every record. The exporter writes keys in alphabetical order, so it is not. Fixed and run again.
- The relay logged the second project's file as sent when it had not arrived. The upload of 136 MB had timed out five times (111 MB had gone through an hour before), and the cell that moves the file into place then failed, but a failed cell prints its own source in the error, and the script was looking for a word that the source contains. `export` waited 13 minutes for a file that was not coming before I looked. Sent again in five parts and checked by sha256 on the far side. `relay.sh` now does that every time, and the word it waits for is one an error cannot print.
- con-leche's compare run on the second project's file was killed at 50.5 GB on the 53 GB machine, after it had checked the whole proof and was part of the way through the project's own declarations. The tests' file had fitted with 9 GB to spare. No larger machine was to be had.
- At most three machines could run at once, and other work on the same account waited an hour and a half for one of them. When the compare run died I stopped `export` five minutes into the first of the two long steps left in its script (`fp_solution_late`; `cl_plain_late` never started), and stopped `cond` during its last step, `leanchecker --fresh`, which had run 70 minutes on one thread and printed one line. `REVIEW.md`, section 4.8, says what stands where those would have.
- `UCheck.lean` was written for the direct compile, and its opening comment still says `Main` is the real proof. On Colab it was only ever compiled against the stand-in.

## To repeat it

On gembox, signed in to Colab:

```
bash launch.sh smoke                      # two minutes, a small machine; read its out/ before going on
bash launch.sh cond --high-mem
bash launch.sh uncond --high-mem
bash launch.sh src --tpu V5E1             # or --high-mem: slower, cheaper
bash launch.sh export --gpu L4            # needs the 53 GB; start it when src has stopped (four at once are refused)
systemd-run --user --unit=garden-grh-colab --collect bash collect.sh cond:23 uncond:20 src:10 export:12
systemd-run --user --unit=garden-grh-colab-relay --collect bash relay.sh
```

`vm/work_uncond.sh` ends by running `vm/cl_uncond.sh`, and `vm/work_export.sh` waits for the two files that makes. On 18 December several of those steps were added while the machines ran, so the step names and their order in `out/*/steps.tsv` are not exactly those a fresh run gives; the scripts here are in the order I would run them again.

Results arrive in the collector's state directory, one `ROLE/out/` per machine, with `steps.tsv` first. The collector stops each machine when it is done; `colab --auth adc usage` should then show no active assignment.

## Files

`launch.sh`, `collect.sh`, `relay.sh`, `copy_out.sh`, `unpack.py`, `compare_1216.py`, `export_fingerprint.py`, `export_show.py` run on gembox (the last two on the machines as well) · `vm/` runs on the machine: `driver.py`, `start_cell.py`, `collect_cell.py`, `pack.py`, `rt.py`, `extra.py`, `lib.sh`, `fetch_lib.sh`, `fetch_*.sh`, `work_*.sh`, `extra_*.sh`, `fp.sh`, `cl_lib.sh`, `cl_control.sh`, `cl_src.sh`, `cl_uncond.sh`, `ctl_leanchecker.sh`, the three comparison scripts, the cells that start an added step (`*_cell.py`, `cl_setup.py`), `bin/elan` (answers the one question the community cache script asks of elan) · the six `.lean` files above · `out/` what came back, one directory per machine: `steps.tsv` and one file per step; `out/gembox/` holds the table comparisons that were run on gembox, and `out/gembox-direct/` the outputs of `../direct.sh`. The tables of hashes (`fp_*.tsv`, 8 to 17 MB each) and the packed exports are not kept here; each table's four summary hashes are in the `fp_*.out` beside where it would be.
