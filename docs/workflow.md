# Workflow detail

| Stage | Input | Output | Failure handling |
|---|---|---|---|
| Query | city, category, dates, target | criteria | ask once, then proceed |
| Criteria | exclude list, viral rule | locked rules | never loosen mid-run |
| Social search | keyword matrix | candidate posts + source links | widen phrases, add platform |
| Maps check | candidate name + city | address, district, pin | mismatch -> needs check |
| Verify | opening evidence + date | pass/fail per rule | promo-only -> rejected |
| Dedupe | known/excluded names | duplicates removed | name+address normalized |
| Valid? | all rules | valid / needs check / rejected | loop to criteria, bar unchanged |
| Return | valid rows | Markdown table with source + Maps links | report stop reason |
