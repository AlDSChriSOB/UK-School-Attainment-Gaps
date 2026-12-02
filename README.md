# England School Attainment Gaps

This decision-support dashboard lets an education analyst inspect district differences at Key Stage 4 without ranking individual pupils or implying school effectiveness. The official Department for Education disadvantage flag is used directly rather than assigned from neighbourhood averages.

- Run `python run.py` (Python 3.10+ standard library), then open `index.html`. Search by district and download the analysis CSV.
- `python run.py --refresh` rebuilds the frozen source extract using the pinned DfE API. Use `--source PATH` to replay a separately saved CSV or its gzip transfer encoding.
- Only the 2024/25 residence geography, national and LAD aggregates, all state-funded cohort, and two disadvantage groups are used. Published cohort sums are checked against averages; provider suppression and the independent minimum-50 rule are observed. A minimum-100 sensitivity check is included.
- This is a difference in group means, not a causal estimate. Schools can draw from multiple districts and a district result may conceal variation by school and cohort. The comparison group is “not known to be disadvantaged”.
- Source attribution: Department for Education, Explore Education Statistics, API data set 18e39901-e1a0-3b70-aeae-b3fe542fcf1c version 2.0.1. Data published under Open Government Licence where applicable.

Test workflow: `python -m unittest -v`. Optional interaction verification: install Playwright and its Chromium engine, then run `python browser_test.py`.
