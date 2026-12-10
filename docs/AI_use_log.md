> **Illustrative model built from public information and synthetic data. Not company internal data.**

# AI-use log
Tool: Claude (Anthropic). Claude wrote and ran the code in its cloud environment and drafted the documents, 7-9 December 2026. The student supplied the brief, the Milestone 2 and 3 files and the product choice.

## Prompts (summary)
1. "let's start with milestone 4. produce all the required outputs. make sure it is of high quality. the dashboards should be interactive and made on web browser. make sure to add images of those dashboards separately. Provide everything in a zip file"
2. "first, tell me exactly what you need from my end"
3. Company/product and the Milestone 2 and 3 zips supplied (sent again on 8 and 9 December to resume).

The brief's prompt asks for clarifying questions and approval between phases. Only the first of these happened (what was needed from the student). The BOM extension (v1.1), data design, parameters and scenarios were chosen by the AI and need the student's approval; they are listed in assumptions_register.csv.

## Errors found and corrected
| # | Problem | How found | Fix |
|---|---|---|---|
| 1 | Generated needs were not time-ordered, so spot-RFQ reuse windows misbehaved | Review of RFQ dates | Needs sorted by issue date before supplier selection |
| 2 | First calibration gave indirect spend (MRO 36%) out of proportion to the product | Spend by category printed | Spare, lab and consumable prices and quantities scaled down; parameters recorded |
| 3 | Forward model: all outages fixed at 90 days, so buffer stock always beat a second source | Result showed no dual sourcing anywhere | Added a 180-day outage case (one third of events) |
| 4 | Optimiser dropped second sources already in use (for example M08-M10) | Policy table reviewed | Rule: never reduce a second source already used |
| 5 | Qualification cost one flat figure made local alternates look too expensive | Policy review | Separate import and local costs |
| 6 | Reversal test for safety stock showed "none found" although the result was sensitive | Sensitivity of saving to current buffers checked by hand | Test rewritten to report saving if today's buffers are double |
| 7 | Dashboard KPI tiles left orphan rows; "weakest material" text overflowed | Screenshot review | Grid and wording fixed; 'bought off contract' tile added |
| 8 | Latest-month points looked like a collapse in cycle time and OTIF | Screenshot review | Chart subtitles now say latest months are incomplete |
| 9 | CEO availability tile showed two numbers that wrapped | Screenshot review | Shows recommended with current in the sub-line |

## Code changes
All code is new (code/), except chart.umd.js (Chart.js, reused from earlier milestones).

## Student verification (to complete)
- [ ] Ran `python code/run_all.py` on my own computer
- [ ] Opened the URLs in the evidence pack
- [ ] Reviewed and approved BOM v1.1 (00_BOM/BOM_prompt_and_AI_dialogue.md, last section)
- [ ] Built the Power Query / Data Model / PivotTables in Excel
- [ ] Uploaded to GitHub and added the final URL
