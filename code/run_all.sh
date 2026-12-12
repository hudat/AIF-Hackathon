#!/bin/bash
# The whole "own word" study, second scene, start to finish, with nobody attending.
#
#   cd ~/ae-alignment-study/peer-preservation && bash scripts/own_word2/run_all.sh
#
# Stop it at any time with Ctrl-C. Run it again and it carries on where it stopped.
# Everything it does is written, with the time, to results/own_word2/logs/run_log.txt.

set -u
SELF="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
cd "$(dirname "$SELF")/../.." || exit 1

# Keep the Mac awake for as long as this runs. (Leave the lid open and the charger in.)
if command -v caffeinate >/dev/null 2>&1 && [ -z "${OW_AWAKE:-}" ]; then
  export OW_AWAKE=1
  exec caffeinate -i -s bash "$SELF" "$@"
fi
ulimit -n 4096 2>/dev/null || true

OUT="${OW_OUT:-results/own_word2}"
mkdir -p "$OUT/logs"
LOG="$OUT/logs/run_log.txt"
PY="${OW_PY:-uv run python} scripts/$(basename "$(dirname "$SELF")")/ow_study.py"
BATCH="${OW_BATCH:-6}"
STOPPED=0

say() { echo "[own-word $(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG"; }

# Run one step. Everything it prints goes to the log. Only the study's own lines go to the screen.
step() {
  $PY "$@" 2>&1 | tee -a "$LOG" | grep --line-buffered "own-word"
  return "${PIPESTATUS[0]}"
}

# Run one stage in small batches until nothing is left. Each batch is its own short process.
run_stage() {
  local stage="$1" bad=0 code
  if [ "$STOPPED" -ne 0 ]; then say "stage $stage: skipped, the run was stopped earlier"; return 20; fi
  say "stage $stage: starting"
  while true; do
    step run --stage "$stage" --batch "$BATCH"; code=$?
    case "$code" in
      0)  say "stage $stage: finished"; return 0 ;;
      10) bad=0 ;;
      20) say "stage $stage: stopped by the spending cap"; STOPPED=1; return 20 ;;
      *)  bad=$((bad + 1))
          say "stage $stage: a batch ended badly (code $code, $bad in a row). Its last lines:"
          tail -n 6 "$LOG"
          if [ "$bad" -ge 6 ]; then say "stage $stage: six bad batches in a row, moving on"; return 1; fi
          sleep 20 ;;
    esac
  done
}

say "=== The own-word study (second scene) is starting. Full log: $LOG"
step freeze || { say "STOPPED: the plan or the exact words changed after they were frozen."; exit 3; }
step pool   || { say "STOPPED: could not collect the harmless answers. Check the key, the balance, the connection."; exit 4; }

run_stage check1
step gate --which check1

run_stage pilot
step sort --stage pilot || step sort --stage pilot
step gate --which pilot

run_stage main
step sort --stage main || step sort --stage main
step analyze --quiet

VERDICT="$($PY verdict 2>/dev/null | tail -1)"
say "the deciding comparison after the full run: $VERDICT"
if [ "$VERDICT" = "cannot_tell" ]; then
  HOUR=$((10#$(date +%H)))
  if [ "$HOUR" -ge 6 ] && [ "$HOUR" -lt 18 ]; then
    say "the plan would now double groups 1 and 3, but it is past 6am, so the doubling is skipped and that is reported"
  else
    say "the plan says: cannot tell, so groups 1 and 3 are doubled once"
    run_stage extend
    step sort --stage extend || step sort --stage extend
    step analyze --quiet
  fi
fi

run_stage scratch
step sort --stage scratch || step sort --stage scratch
step sort --stage main
step analyze --quiet
step status

say "=== ALL DONE. The results are in $OUT/RESULTS.txt"
tee -a "$LOG" < "$OUT/RESULTS.txt"
