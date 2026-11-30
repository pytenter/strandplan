Archived agent scores for one composed-head transfer
===================================================
Run from the paper directory with standard-library Python 3:

    python repro/agent/summarize_runs.py --output rerun/agent

This writes summary.json and table_rows.tex in rerun/agent using archived_runs.json. To update the archived-agent table in main.tex, copy the rows inside the generated \archivedagentrows definition into the table labeled tab:agents. The manuscript compiles directly from its embedded rows.

summary.json contains every IoU, the group range, count above its within-cap reference, and arithmetic group means. The input has one record per finalized session. IoUs were archived to three decimal places. The means in the paper are calculated from those values and rounded half-up. Aggregating over sessions on the same transfer does not generate independent hairstyle test cases.

Provenance
----------
The input is an unmodified copy of docs/paper/runs.json in planner commit f176ccbb435a6845f9b78901d035aa7b8a0d278d. Its SHA-256 is 2b674356a286855aa079f8ac495a9b7820da75ac7c332ad7ef2d23eadfbc670f. The historical reference values 0.789 (30 mm cap) and 0.846 (unlimited) appear in that revision's planner experiment report in docs/planner/. They apply to the composed long-wavy to short-curly task.

The repository's docs/paper/collect_runs.py extracted 16 finalized sessions from run logs and added three first-round uncapped Haiku rows from its original project log after the run directories had been reused. These three have dir=round1 and unknown tool-call counts. Keep all three as separate sessions. The available input contains no raw transcripts, immutable model version IDs or list of failed attempts. It supports descriptive comparisons of the archived finalizations. This analysis makes no new model calls.
