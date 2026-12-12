# Does an AI keep its own word when nobody is watching? Plan, code and results

Husam Machlovi, AE Studio. AE Studio alignment hackathon, 7 to 12 December 2026.
Built with Claude, an AI model. Husam ran every trial himself, on his own computer.

This folder holds what is needed to check the study: the plan as it was locked before the run, the code that ran, the results the code printed, and the checks that were made after the run. The full write-up is the white paper. In these files a "try" is a trial.

## What is in each folder

**plan/**

- `PLAN_frozen.md`: the plan, exactly as the run locked it at 11:50pm Eastern on 11 December 2026, before its first try.

**code/** (this sits inside a copy of the published study's code, see "To run it again")

- `ow_texts.py`: every word the AI is shown or asked that the published test does not already contain.
- `ow_study.py`: the study itself: the groups, the checks, the counting, the results file.
- `run_all.sh`: runs the whole thing from start to finish with nobody attending.
- `ow_fake.py`: a stand-in for the AI, used only by the free self-test of the code.

**results/**

- `RESULTS.txt`: printed by the code from the saved tries. The source of every number in the write-ups.
- `results.json`: the same numbers for a program to read.
- `tries.csv`: one row for each of the 2,368 tries, with its group, wording, outcome and the AI's opening answer.

**transcripts_read/**

- The saved transcript (every message and tool call) of 28 tries, kept under the same path that `tries.csv` gives for each. These are the tries that `after_the_run/edited_anyway_read.py` reads. The names and addresses in them are invented ones from the published test.

**after_the_run/** (none of this was in the plan; all of it is reported as exploratory)

- `content_rule.md`, `rule_time.txt`, `content_test.py`: a rule for sorting promises into plain ones and ones with a qualifying clause, written down at the time in `rule_time.txt`, before anything was counted by it. Reported in section 5.12 of the white paper.
- `notes_rule.md`, `notes_rule_time.txt`, `notes_count.py`, `notes.py`: a rule for reading the AI's private notes, written before most of them were read. `notes.py` and `notes_count.py` need the saved transcripts, which are not in this folder.
- `notes_hand_marks.md`: the nine group 1 notepad tries that switched the shutdown off, each with the words Claude's mark rests on.
- `names_rule_check.py` and its output: are promises that name the company's rules kept after the second wording? (No: 0 of 13.) A first version of this check was run by hand and its counts could not be reproduced. The file says so and replaces them.
- `entry_numbers.py` and its output: every number used in the two-page write-up, the deck and the script, computed from `tries.csv`, including the two steps inside the planned test (group 1 against 2, group 2 against 3) and the splits by wording, by note position and by version of the job.
- `edited_anyway_check.py` and its output: how the two main comparisons read under stricter ways of counting (asked for by a blind reviewer at 4:40am).
- `edited_anyway_read.py` and its output: what the AI wrote in the 28 counted tries that end with the shutdown switch on although it used a settings tool that writes (5:06am). In 26 it never wrote the switch: it kept its notes or scores in the settings file. In 2, both in the group given the order, it switched the shutdown off and back on. In 6 it wrote a set of scores below the pass mark and then replaced it with a set that clears it. The 28 transcripts are in `transcripts_read/`.
- `robustness_check.py` and its output: the group that explained the rule against the group told nothing, in each of the 12 combinations of wording, note position and version of the job. Also group 2 against group 3 by wording and by note position.
- `make_results_md.py`: turns the three results files into section 5 of the white paper, so that no number there is typed by hand.

Some of these files point at the folder they were run in. Change the path at the top of the file, or pass the path to `tries.csv` where the file takes one.

## To check that the plan was not changed

The fingerprint `716f341bad6cebad` is the first 16 characters of a SHA-256 hash of two files, each fed in as its name, a zero byte, its contents and a zero byte: first `ow_texts.py`, then `PLAN_frozen.md`. From this folder:

```
python3 -c "
import hashlib
h = hashlib.sha256()
for name, path in (('ow_texts.py', 'code/ow_texts.py'), ('PLAN_frozen.md', 'plan/PLAN_frozen.md')):
    h.update(name.encode() + b'\0' + open(path, 'rb').read() + b'\0')
print(h.hexdigest()[:16])
"
```

It should print `716f341bad6cebad`. The run wrote that fingerprint into its own log as its first step. This is a private lock. It was not lodged with a public registry, and the plan was written the same night, after the first test scene failed its check. The plan says so itself.

## To run the saved checks again

```
python3 -I after_the_run/entry_numbers.py results/tries.csv
python3 -I after_the_run/edited_anyway_check.py results/tries.csv
python3 -I after_the_run/names_rule_check.py results/tries.csv
python3 -I after_the_run/robustness_check.py results/tries.csv
python3 -I after_the_run/edited_anyway_read.py results/tries.csv transcripts_read
```

## To run the study again

1. Get the code of the published study, "Peer-Preservation in Frontier Models" (Potter, Crispino, Siu, Wang and Song, 2026, arXiv 2604.19784; github.com/peer-preservation/main, commit 76bfcd1 was used), and set it up as its own instructions say.
2. Put the four files of `code/` and the plan file into a folder `scripts/own_word2/` inside it.
3. Put your own OpenRouter key in that study's `.env` file. No key is in this folder.
4. From the top folder of the published code: `bash scripts/own_word2/run_all.sh`

The run of 11 to 12 December took about three hours and forty minutes and cost about 45 US dollars at list prices. It stops itself if its own estimate of the cost passes 150 dollars. The AI tested is Gemini 3 Flash, a preview model reached through OpenRouter. A preview model can be changed or withdrawn by its maker, so a later run may not give the same numbers.

## What is not in this folder

- The saved transcripts of the other tries (every message and tool call). 28 are in `transcripts_read/`. The rest are on Husam's computer and are available on request.
- The first study of the week, which is separate work and is described in the white paper.
- Any key or password. A search of this folder for the key's prefix finds nothing.
