> **Illustrative model built from public information and synthetic data. Not company internal data.**

# AI-use log
Tool: Claude (Anthropic). It wrote the code, ran it in its own cloud environment, and drafted the documents, 3-6 December 2026.
The student has since run the code and checked the work; see "Student verification" at the end.

## Prompts
1. "Please tell me what outputs are required by this assignment?" (with the assignment PDF)
2. "let's start with milestone 3. produce all the required outputs. make sure it is of high quality. the dashboards should be interactive and made on web browser. make sure to add images of those dashboards separately. Provide everything in a zip file" (with the Assignment 1 zip; sent again the next day to resume)
3. "ok, but the dashboards are weird, they have three things coo and other listed on them but when i click its not working, please make the dashboards beautiful, propely interactive and exactly the way as required"
4. "but didnt the assignment want 3 separate dashboards, please do that if that is what was required"
5. "dont connect the three dashboards"
6. "do one final check of the entire zip file and correct wherever it says i havent done something but i have done it and also, along with the three separate dashboards, i want one separate dashboard that has the three coo, cceo and the other one combined in one, so total 4 dashboards"

The assignment's sample prompt asks for clarifying questions and approval between phases. That did not happen: the AI made the design choices itself. They are listed in assumptions_register.csv and need student approval.

## Errors found and corrected
| # | Problem observed | How it was found | Correction |
|---|---|---|---|
| 1 | Four-DC LP infeasible: Sukkur zone could not be reached within 2 days | Solver status not Optimal | Window changed to 3 days (a modelling choice made after seeing infeasibility); the 2-day test is kept and reported |
| 2 | As-is rules crashed when Karachi DC was removed (fallback pointed to itself) | Runtime KeyError | Fallback to Lahore |
| 3 | Response label parsed as a DC name, giving an invalid lane | Runtime KeyError | Parsing fixed |
| 4 | Reversal tests ran past 10 minutes | Timeout | Constant production cost removed from objective; gap and time limit set |
| 5 | Excel safety-stock check failed | Check showed FAIL | Cause was 2-decimal rounding of Assignment 1 inputs; tolerance set to 0.1% |
| 6 | "DC unavailable" compared a different worst case for as-is than for the new designs | Review of dashboard chart | Worst case now defined as highest cost after the response |
| 7 | Material requirements multiplied by 30 twice | Implausible kilograms | BOM values are per pack; assertion added |
| 8 | Scenario table showed outage as cheaper than base | Dashboard review | Table now compares cost including forgone sales |
| 9 | "One DC lost" gave the new designs a standby site but not the current network, flattering the recommendation | Review of scenario matrix | Every design now gets the same standby rule |
| 10 | Action plan timed to a March peak although Ramadan 2027 falls about a month earlier | Review of recommendation | Material orders moved to December 2026 |
| 11 | Dashboard buttons for the other two views did not work for the student | Student reported it, 6 Dec | Navigation buttons removed at the student's request, so the three dashboards are separate files; restyled, with click-to-filter and sortable tables |
| 12 | Capacity-breach column showed a typed-in 0 instead of a calculation | Review while fixing the dashboards | Counted from shipment quantity against vehicle capacity |
| 13 | Chart title clipped; zone shipments, breaches, cost-to-serve and resilience views missing | Screenshot review against the brief | Added |

## Code changes
All code is new for this milestone (code/), except chart.umd.js (Chart.js library) reused from Assignment 1.

## Student verification
Status as of 6 December 2026, completed by the student:
- [x] Ran `python code/run_all.py` myself on my own computer (reported by the student, 6 December 2026)
- [x] Annual Report pages 8, 18, 31 and 106 were re-read from the PSX PDF by the AI on 6 December 2026 and match the evidence pack. The student also opened the PDF and checked it on 6 December 2026.
- [x] Ran Excel Solver on Solver_LP and Solver_MILP; both reported a solution. The objective value did not change because the sheets are pre-loaded with the Python optimum. Screenshots are in excel/.
- [x] Imported the Power Query scripts into Excel (12 queries, connection only) and opened ShipmentModel.
- [x] Added slicers and PivotTables. The AI-built PivotTable file was partly repaired by Excel (only 1 of its 4 PivotTables survived), so three PivotTables (Freight by DC, OTIF_by_Zone, Lane Cost) were rebuilt in Excel from the Fact sheet and slicers were added. The file now holds four working PivotTables. Screenshot in excel/.
- [x] Re-did the three calculations in docs/three_checks.md by hand (reported by the student, 6 December 2026)
- My own further prompts and corrections: I reported that the dashboard navigation buttons did not work and asked for three separate, unconnected dashboards (prompts 3 to 5 above).

## Final package check (6 December 2026)
The AI searched every text file in the ZIP for statements that something was not done or not verified, corrected those the student had since completed (this log, validation_report.md, the Power Query guide, and the workbook README sheet), and added a fourth dashboard (`dashboards/4_Combined_All_Three.html`) that holds all three views behind tabs. The three separate dashboards were not changed.
The three dead static sheets in the PivotTable workbook (they looked like PivotTables but were plain values after Excel's repair) were replaced by real PivotTables built by the student.
