# Internship and Placement Eligibility Matcher

A Python-based tool that checks student eligibility for internship and placement opportunities, explains unmet criteria, matches skills, calculates suitability scores, and ranks eligible companies.

## Features
- Student and company record management using CSV files
- Mandatory eligibility checks for CGPA, branch, and active backlogs
- Clear reasons when a student does not meet a company's criteria
- Skill-overlap percentage and missing-skill analysis
- Weighted recommendation score (60% skill match + 40% CGPA)
- Ranked company recommendations with package as a tie-breaker
- Reverse matching to identify suitable candidates for a company
- Built-in self-test routine

## Run
Requires Python 3. Run:

```bash
python placement_matcher.py
```

The program uses Python standard-library modules. Follow the on-screen menu to add or review student/company records and run matching.

## Scoring
For eligible opportunities:

```
score = (skill_match_percent * 0.60) + ((CGPA / 10) * 100 * 0.40)
```

Mandatory eligibility checks are applied before scoring; a high score cannot override a failed requirement.

## Project
**Course:** Computational Thinking and Programming (2026CSAE100)  
**Batch/Section:** 111 / S56  
**Institution:** Bennett University

## Team
| Member | Enrollment ID | Contribution |
|---|---|---|
| Mohammad Maaz Khan | S26CSEU3265 | CSV data storage and record management |
| Veer Jain | S26CSEU3298 | CLI interface, input validation and exception handling |
| Arush Mahawar | S26CSEU3207 | Mandatory eligibility engine and rejection diagnostics |
| Payas Rai | S26CSEU3269 | Skill matching, weighted scoring and company ranking |
| Parth Choudhary | S26CSEU3284 | Testing, analytics and documentation |

## Project files
- `placement_matcher.py` — main Python application
- `Milestone2_Report.docx` — project report
- `Milestone2_Presentation.pptx` — project presentation
