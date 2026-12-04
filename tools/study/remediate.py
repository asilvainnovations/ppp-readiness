"""Produce the remediated study (Markdown) from the semi-final extraction.

Implements PPP-Research-01: Remediation and Embedded-Verification Options for
MTIT-BOI. Part A (interpretive fixes A1–A14), Part B (Embedded Readiness
Evidence Register), Part C (rewrite map) and Part D (implementation schedule).
No new research is proposed anywhere in the output.
Every edit asserts that its anchor exists exactly where expected.
Usage: python -I remediate.py semi.md remediated.md
"""
import re
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
s = open(SRC, encoding="utf-8").read()
LOG = []


def fuzzy(old):
    """Regex for `old` that tolerates Markdown emphasis markers around words."""
    parts = re.split(r"(\s+)", old)
    return "".join(r"\s+" if p.isspace() else r"\**" + re.escape(p) + r"\**" for p in parts if p)


def rep(old, new, count=1):
    global s
    if s.count(old) == 0:
        pat = re.compile(fuzzy(old))
        hits = pat.findall(s)
        assert len(hits) == count, f"fuzzy anchor x{len(hits)}: {old[:80]!r}"
        s = pat.sub(lambda _m: new, s, count=count)
        LOG.append(old[:60])
        return
    n = s.count(old)
    assert n >= count and (count == 0 or n == count or count == -1), f"anchor x{n}: {old[:80]!r}"
    s = s.replace(old, new) if count == -1 else s.replace(old, new, count)
    LOG.append(old[:60])


def section(title_start, new_body, keep_heading=True, new_heading=None):
    """Replace the body (and optionally the heading) of a '## ' section."""
    global s
    m = re.search(r"(?m)^## [\d.\s]*" + re.escape(title_start) + r"[^\n]*\n", s)
    assert m, f"section not found: {title_start}"
    end = re.search(r"(?m)^(## |# |<!-- style[^\n]*-->\n\n(## |# ))", s[m.end():])
    stop = m.end() + (end.start() if end else len(s) - m.end())
    head = m.group(0)
    if new_heading:
        head = re.sub(r"^(## [\d.\s]*)(.*)$", lambda q: q.group(1) + new_heading, head.rstrip("\n")) + "\n"
    s = s[:m.start()] + (head if keep_heading else "") + "\n" + new_body.strip("\n") + "\n\n" + s[stop:]
    LOG.append("section " + title_start)


def insert_before(anchor, text):
    global s
    assert s.count(anchor) == 1, f"insert anchor x{s.count(anchor)}: {anchor[:60]}"
    s = s.replace(anchor, text.strip("\n") + "\n\n" + anchor)


NI = "<!-- noindent -->"
IND = "‡"  # indicative marker for valid n < 10

# =========================================================================== front matter
FRONT = f"""# ERRATA AND GEOGRAPHIC NOTE

<p align="center"><strong>Remediated edition — December 2026</strong></p>

This edition of PPP-Research-01 applies the MTIT-BOI remediation and embedded-verification options to the semi-final study. No new survey, focus group discussion, field validation or follow-up study was conducted. All changes come from (a) re-analysis of the existing 98-record workbook, (b) corrected wording and presentation, and (c) replacing every recommendation that called for further research with verification drawn from documents that LGUs and BARMM offices already produce.

{NI}**Geographic note (dated 5 December 2026).**

- **Sulu.** The Supreme Court ruled on 9 September 2024 that Sulu is not part of BARMM, and declared the ruling final and immediately executory on 26 November 2024. Executive Order No. 91, s. 2025 (30 July 2025) placed Sulu in Region IX (Zamboanga Peninsula). The seven Sulu records were collected under the study's contractual terms and are retained as a deliverable, but they are reported in Annex A as a comparative survey area and are excluded from every BARMM aggregate.
- **Maguindanao.** The 57 records under the source heading “Maguindanao” are reported as “Maguindanao del Norte, Maguindanao del Sur and Special Geographic Area (combined)”. Under RA 11550 the former province is now two provinces, and the eight SGA municipalities ratified on 13 April 2024 are coded by the PSA under an interim SGA grouping, not under either Maguindanao. The records cannot be split until the respondent master list is retrieved.
- **Lanao.** The 21 records under the source heading “Lanao” are reported as Lanao del Sur, provisionally, until the master list confirms that no respondents came from the BARMM-affiliated municipalities of Lanao del Norte.
- **Development plan.** References to the regional plan now read “2nd Bangsamoro Development Plan 2023–2028”.

{NI}**Headline figures after remediation.** Unless stated otherwise, regional figures now describe the **current-BARMM subset of 91 records** (Basilan, Lanao del Sur, Maguindanao combined, Tawi-Tawi). Percentages use the valid-response denominator.

<!-- table widths=170,100,100,81 -->
| Indicator | Semi-final (98 records) | Remediated (current-BARMM, 91 records) | Valid n |
|:---|:---:|:---:|:---:|
| Heard of PPP | 57.14% (56 of 98) | 62.2% (56 of 90) | 90 |
| Self-rated awareness High | 3 of 85 | 3 of 82 | 82 |
| Reported PPP participation | not reported | 30.0% (24 of 80) | 80 |
| Respondent readiness mean | 2.22 | 2.18 | 84 |
| Perceived LGU readiness mean | 2.40 | 2.39 | 76 |
| Rated “Ready” or better — self | not reported | 31.0% (26 of 84) | 84 |
| Rated “Ready” or better — LGU | not reported | 42.1% (32 of 76) | 76 |

For the contractual total of 98 records the corrected awareness figure is 59.6% (56 of 94 valid responses), not 57.14%. The substantive conclusions of the study are unchanged by these corrections.

{NI}**Summary of changes.**

<!-- table widths=40,150,261 -->
| Ref. | Change | Where applied |
|:---:|:---|:---|
| A1 | Percentages re-based on valid responses, as the study's own missing-data rule requires | {{S:Treatment of Missing Data}}, Chapters 6–8 |
| A2 | Sulu moved to a comparative annex and removed from BARMM aggregates | Annex A; Chapters 1, 4, 6–9, 11 |
| A3 | Geography labels corrected (Maguindanao del Norte/del Sur/SGA; Lanao del Sur provisional; 2nd BDP 2023–2028) | {{S:Background of the Study}}, {{S:Study Area and Coverage}}, Chapter 6 |
| A4 | Unit of analysis stated as respondent records, not LGUs | {{S:Study Population and Sampling}}, {{S:Sample and Representation}} |
| A5 | Reporting rule: no verbal interpretation of area statistics with valid n below 10 (marked {IND}) | {{S:Comparative Analysis}}, Chapters 6–8 |
| A6 | One declared banding rule for readiness means, plus the share rating “Ready” or better | {{S:Readiness Scoring}} |
| A7 | LGU-versus-self readiness difference tested on paired responses and reworded | {{S:Perceived LGU Readiness}}, {{S:The Participating LGUs Demonstrate}} |
| A8 | Area profiles reframed as provisional program-entry hypotheses; tables ordered alphabetically | {{S:Provisional Program-Entry}} |
| A9 | PPP participation item analysed as the closest behavioural indicator | {{S:Participation as a Behavioural}} |
| A10 | “Randomly selected” replaced by purposive/activity-based selection | {{S:Scope and Limitation}} |
| A11 | Self-report caveat now points to documentary verification through routine workflows | {{S:Self-Reported Readiness}}, {{S:The Study's Findings Must}} |
| A12 | Section numbering corrected throughout | Whole report |
| A13 | Legal framing of LGU PPPs in BARMM clarified | {{S:Regulatory Implications for BARMM}} |
| A14 | Shari'ah-compliance consideration added to project screening | {{S:Recommendation 4}} |
| B | Embedded Readiness Evidence Register (verification through routine administrative documents) | {{S:Embedded Readiness Evidence Register}} |
| C | Recommendations calling for new research replaced | {{S:Recommendation 14}}, {{S:Evidence Continuity Strategy}} |
| D | Prioritized implementation schedule | {{S:Remediation and Evidence Register Implementation}} |

"""
s = FRONT + s

# =========================================================================== A3 / A10 — chapter 1
rep("Bangsamoro Development Plan 2022–2028 likewise", "2nd Bangsamoro Development Plan 2023–2028 likewise")
rep("The study will assess the readiness and challenges of randomly selected LGUs across the provinces and cities of the BARMM in pursuing PPP initiatives. The random selection is intended to provide a broader representation of LGUs across the region, while the assessment will focus",
    "The study assesses the readiness and challenges of selected LGUs and stakeholders reached through MTIT-BOI field activities (purposive/activity-based selection) across the provinces and cities of the BARMM in pursuing PPP initiatives. The selection was not random and is not intended to represent every LGU in the region; the assessment focuses")
rep("The study is limited to the randomly selected LGUs and identified sectors",
    "The study is limited to the LGUs and stakeholders reached through these field activities and the identified sectors")

# =========================================================================== Chapter 4 — sampling, scoring, comparison
rep("""The study covered selected LGUs and relevant public-sector and stakeholder respondents from the following BARMM areas:

- Basilan;
- Tawi-Tawi;
- Sulu;
- Maguindanao; and
- Lanao del Sur.""", """The study covered selected LGUs and relevant public-sector and stakeholder respondents from the following contracted survey areas:

- Basilan;
- Tawi-Tawi;
- Sulu (comparative survey area only; part of Region IX since Executive Order No. 91, s. 2025; see Annex A);
- Maguindanao (now Maguindanao del Norte, Maguindanao del Sur and the Special Geographic Area, reported combined); and
- Lanao del Sur (provisional; source heading “Lanao”).""")
rep("""| Sulu | 7 |
| Maguindanao | 57 |
| Lanao del Sur | 21 |
| Total | 98 |""", """| Sulu (comparative survey area; see Annex A) | 7 |
| Maguindanao del Norte, del Sur and SGA (combined) | 57 |
| Lanao del Sur (provisional; source heading “Lanao”) | 21 |
| Total | 98 |
| Current-BARMM subset (excludes Sulu) | 91 |""")
insert_before("## 4.4 Research Instruments", f"""The unit of analysis is the **respondent record**, not the LGU. The 98 records come from an as-yet-unreconciled number of LGUs and offices, and several respondents may come from the same LGU. “LGU readiness” in this report is a respondent's perception of their own LGU, not an institutional measurement. Once the respondent master list is retrieved from MTIT-BOI activity files (attendance sheets, registration forms and activity reports), the dataset can report distinct LGUs per area, use LGU-level medians where an LGU has several respondents, and flag any LGU that contributes more than a quarter of an area's records. This is re-analysis of existing records, not new data collection.""")
rep("""Blank or unrecorded responses were excluded from the calculation of the corresponding mean and were not treated as zero.""",
    """Blank or unrecorded responses were excluded from the calculation of the corresponding mean and were not treated as zero.

**Banding rule.** To interpret a mean consistently, this report uses four equal-width bands on the 1–4 scale: 1.00–1.75 *Not Ready*; 1.76–2.50 *A Little Ready*; 2.51–3.25 *Ready*; 3.26–4.00 *Very Much Ready*. Because a mean can hide very different distributions, each mean is also reported with its valid n and, where useful, with the share of valid respondents who rated 3 or 4 (“Ready or better”).""")
rep("""<!-- noindent -->Given the unequal number of respondents across areas, comparisons are interpreted descriptively rather than as statistical tests of provincial differences.""",
    f"""<!-- noindent -->Given the unequal number of respondents across areas, comparisons are interpreted descriptively rather than as statistical tests of provincial differences.

**Small-sample reporting rule.** No verbal interpretation is attached to an area statistic whose valid n is below 10. Such figures are printed with the marker {IND} (“indicative only”). This applies to Basilan (9 records) and Tawi-Tawi (4 records), and to the Sulu comparative records (7). Areas are listed alphabetically, not by score.""")
rep("Readiness indicators were compared across Basilan, Tawi-Tawi, Sulu, Maguindanao, and Lanao del Sur to identify differences in:",
    "Readiness indicators were compared across Basilan, Lanao del Sur, Maguindanao (combined) and Tawi-Tawi, with Sulu reported separately as a comparative survey area, to identify differences in:")

# =========================================================================== Chapter 6 — area profiles
rep("""| Respondent readiness mean | 2.11 |
| LGU readiness mean | 2.38 |""", f"""| Respondent readiness mean | 2.11 {IND} (n = 9) |
| LGU readiness mean | 2.38 {IND} (n = 8) |""")
rep("Basilan's respondent-readiness mean of 2.11 places the area close to the “A Little Ready” category, while the LGU-readiness mean of 2.38 indicates a somewhat stronger perception of institutional readiness. The difference suggests that respondents may perceive their LGU as having a greater potential institutional base for PPP participation than their own individual level of preparedness.",
    f"Basilan's figures rest on nine records and are marked {IND}. Under the small-sample rule they are reported but not interpreted on their own: the means (2.11 and 2.38) and the awareness pattern are consistent with the regional picture, but they cannot by themselves distinguish Basilan from other areas.")
rep("""| Respondent readiness mean | 1.50 |
| LGU readiness mean | 1.50 |""", f"""| Respondent readiness mean | 1.50 {IND} (n = 4) |
| LGU readiness mean | 1.50 {IND} (n = 4) |""")
rep("Tawi-Tawi presents one of the most analytically significant patterns in the dataset because it demonstrates a clear distinction between PPP awareness and actual readiness. All four respondents",
    f"Tawi-Tawi contributes only four records, so every figure below is marked {IND}. All four respondents")
rep("More importantly, the readiness means remain at the midpoint between “Not Ready” and “A Little Ready.”",
    "Both readiness means are 1.50, which falls in the *Not Ready* band (1.00–1.75) under the banding rule in Section {S:Readiness Scoring}.")
rep("Tawi-Tawi therefore represents a knowledge-to-capability conversion challenge.",
    "The four records are consistent with a knowledge-to-capability conversion challenge.")
rep("Given the very small sample size of four respondents, the results should not be generalized to all LGUs in Tawi-Tawi. Nevertheless, the internal consistency of the pattern— 100% general awareness combined with low readiness—makes it a useful diagnostic signal for further investigation.",
    "With four respondents, a 4-of-4 awareness result has a 95% interval of roughly 51% to 100%, so the results cannot be generalized to LGUs in Tawi-Tawi and cannot serve as independent evidence for the study's central thesis. They are consistent with the pooled pattern described in Section {S:Awareness, Knowledge and Information}.")
rep("Assessment: Tawi-Tawi demonstrates high basic awareness but low perceived implementation readiness, indicating a strong need for practical and project-based capacity development.",
    f"Assessment {IND}: the Tawi-Tawi records show high basic awareness alongside low perceived readiness, consistent with the regional pattern; program decisions for Tawi-Tawi LGUs should rest on the administrative evidence described in Section {{S:Embedded Readiness Evidence Register}}.")

# move Sulu section to Annex A
m = re.search(r"(?m)^## 6\.5 Sulu\n.*?(?=^## 6\.6 )", s, re.S)
assert m
sulu_body = m.group(0)
s = s[:m.start()] + s[m.end():]
sulu_body = sulu_body.replace("## 6.5 Sulu\n", "")
sulu_body = sulu_body.replace("Instead, it identifies a data-validation and diagnostic priority. Additional LGU-specific assessment is needed to determine whether the relatively high readiness scores represent genuine institutional capacity or are influenced by the composition and small size of the respondent group.",
                              "Sulu records are retained as a contractual comparative survey area. Because Sulu is part of Region IX under Executive Order No. 91, s. 2025, no BARMM program targeting is based on these records; any follow-up is for Region IX institutions.")
sulu_body = sulu_body.replace("Assessment: Sulu shows a high recorded readiness signal but weak recorded PPP knowledge, creating an internal inconsistency that warrants validation before policy conclusions are generalized.",
                              f"Assessment {IND}: the Sulu records show weak recorded PPP knowledge alongside comparatively high self-rated readiness. The inconsistency is flagged in the dataset and the records are treated as indicative only; they are not used for BARMM prioritization.")
sulu_body = sulu_body.replace("| Respondent readiness mean | 2.83 |", f"| Respondent readiness mean | 2.83 {IND} (n = 6) |").replace("| LGU readiness mean | 2.50 |", f"| LGU readiness mean | 2.50 {IND} (n = 6) |")
ANNEX = f"""<!-- style size=12 color=000000 -->

# ANNEX A: COMPARATIVE SURVEY AREA – SULU (REGION IX SINCE EO 91, S. 2025)

## A.1 Status of the Sulu Records

The Supreme Court ruled on 9 September 2024 that the Province of Sulu is not part of BARMM and denied all motions for reconsideration on 26 November 2024, making the ruling final and immediately executory. Executive Order No. 91, s. 2025 declared Sulu part of Region IX (Zamboanga Peninsula), and the PSA has recoded the province accordingly. Executive Order No. 91 also records that decisions and actions taken in reliance on Sulu's former status are not summarily nullified, which supports retaining these records rather than deleting them.

The seven Sulu records were collected under the study's contractual terms and are kept as a deliverable. They are excluded from all BARMM aggregates in this report. Whether the Sulu data were collected before or after 9 September 2024 should be confirmed from the field reports and attendance sheets; if after, the report should say so plainly.

## A.2 Sulu Record Profile

{sulu_body.strip()}

"""
insert_before("<!-- style size=11 color=000000 -->\n\n<p align=\"center\"><strong>REFERENCES</strong></p>", ANNEX)

rep("## 6.6 Maguindanao (Including Special Geographic Area)", "## 6.6 Maguindanao del Norte, Maguindanao del Sur and Special Geographic Area (Combined)")
rep("Maguindanao contributes the largest share of the integrated dataset, accounting for 57 of 98 respondents (58.16%). Consequently, its results exert substantial influence on the overall regional descriptive profile.",
    "The 57 records under the source heading “Maguindanao” come from what are now Maguindanao del Norte, Maguindanao del Sur and possibly the Special Geographic Area; they cannot be split until the respondent master list is retrieved. They are 57 of the 91 current-BARMM records (62.6%), so their results strongly influence every regional aggregate.")
rep("""| Heard of PPP — Yes | 31 (54.39%) |
| Heard of PPP — No | 25 (43.86%) |
| No recorded Yes/No response | 1 (1.75%) |""", """| Heard of PPP — Yes | 31 of 56 valid (55.4%) |
| Heard of PPP — No | 25 of 56 valid (44.6%) |
| No recorded Yes/No response | 1 (excluded from the denominator) |""")
rep("""| Respondent readiness mean | 2.14 |
| LGU readiness mean | 2.32 |""", """| Respondent readiness mean | 2.14 (n = 51) |
| LGU readiness mean | 2.32 (n = 47) |""")
rep("Slightly more than half of respondents (54.39%) reported having heard of PPP, while 43.86% reported otherwise. Only one response was not recorded. This provides a more complete awareness picture than Sulu and gives",
    "Of the 56 respondents with a recorded answer, 31 (55.4%) reported having heard of PPP and 25 (44.6%) reported otherwise; one record had no response and is excluded. The near-complete response gives")
rep("both fall within the emerging-readiness range.", "both fall in the *A Little Ready* band (1.76–2.50).")
rep("Lanao del Sur presents the strongest institutional-readiness signal among the five study areas based on the supplied quantitative results. Sixteen of 21 respondents (76.19%)",
    "The 21 records under the source heading “Lanao” are reported as Lanao del Sur, provisionally, until the respondent master list confirms that none came from the BARMM-affiliated municipalities of Lanao del Norte. Lanao del Sur has the highest recorded LGU-readiness mean among areas with at least 20 records. Sixteen of 21 respondents (76.2%)")
rep("""| Respondent readiness mean | 2.45 |
| LGU readiness mean | 2.82 |""", """| Respondent readiness mean | 2.45 (n = 20) |
| LGU readiness mean | 2.82 (n = 17) |""")
rep("The latter is the highest LGU-readiness mean among the five study areas and approaches the “Ready” category on the four-point scale.",
    "The latter falls in the *Ready* band (2.51–3.25) and is the highest recorded LGU-readiness mean among areas with at least 20 records; 11 of the 17 valid LGU ratings (65%) were 3 or 4.")
rep("Thus, even the strongest area profile contains a substantial group requiring additional capability development.",
    "Thus, even this profile contains a substantial group requiring additional capability development.")
rep("The difference between respondent readiness (2.45) and LGU readiness (2.82) is also notable. It suggests that respondents perceive their LGU's institutional environment as comparatively more prepared than their own individual capacity. This may indicate an opportunity",
    "The two means are computed on different respondent sets (20 and 17 valid answers), so their difference is not interpreted as evidence on its own. Taken with the higher share of “Ready or better” LGU ratings, it may indicate an opportunity")
rep("Assessment: Lanao del Sur demonstrates the strongest emerging institutional-readiness signal, although further project-level assessment is required before characterizing any LGU as fully PPP-ready.",
    "Assessment: Lanao del Sur shows the highest recorded readiness means among areas with at least 20 records. No LGU can be characterized as PPP-ready from survey perceptions; that requires the documentary evidence described in Section {S:Embedded Readiness Evidence Register}.")

# 6.8 cross-area table
rep("The five area profiles demonstrate that PPP readiness in BARMM is heterogeneous rather than uniform.",
    f"The four current-BARMM area profiles indicate that PPP readiness is heterogeneous rather than uniform. Areas are listed alphabetically; figures marked {IND} have valid n below 10 and are indicative only.")
m = re.search(r"<!-- table widths=77,77,88,71,137 -->\n\| Area \|.*?\n\n", s, re.S)
assert m
s = s[:m.start()] + f"""<!-- table widths=95,52,85,73,73,73 -->
| Area | Records | Heard of PPP — Yes (of valid n) | Respondent readiness mean (n) | LGU readiness mean (n) | LGU rated “Ready” or better |
|:---|:---:|:---:|:---:|:---:|:---:|
| Basilan | 9 | 5 of 9 (55.6%) {IND} | 2.11 (9) {IND} | 2.38 (8) {IND} | 2 of 8 {IND} |
| Lanao del Sur (provisional) | 21 | 16 of 21 (76.2%) | 2.45 (20) | 2.82 (17) | 11 of 17 (64.7%) |
| Maguindanao del Norte/del Sur/SGA (combined) | 57 | 31 of 56 (55.4%) | 2.14 (51) | 2.32 (47) | 19 of 47 (40.4%) |
| Tawi-Tawi | 4 | 4 of 4 (100%) {IND} | 1.50 (4) {IND} | 1.50 (4) {IND} | 0 of 4 {IND} |
| **Current-BARMM subset** | **91** | **56 of 90 (62.2%)** | **2.18 (84)** | **2.39 (76)** | **32 of 76 (42.1%)** |

""" + s[m.end():]
rep("The Sulu figure should not be interpreted as zero overall awareness because three of seven respondents had no recorded Yes/No response.",
    "Sulu's seven records are reported in Annex A as a comparative survey area and are not included in this table or in the current-BARMM subset.")
rep("First, awareness does not necessarily predict readiness. Tawi-Tawi records the highest general-awareness rate but the lowest readiness means. This demonstrates that familiarity with the PPP concept is insufficient to establish transaction-level capability.",
    "First, awareness does not necessarily predict readiness. Across the current-BARMM subset, 62.2% of respondents have heard of PPP, yet only 3 of 82 rate their awareness as High, 30.0% report any PPP participation and 31.0% rate themselves “Ready” or better. Familiarity with the PPP concept is therefore insufficient to establish transaction-level capability. The Tawi-Tawi records are consistent with this pattern but are too few to serve as independent evidence.")
rep("Second, institutional readiness may exceed individual readiness. In Basilan, Maguindanao, and particularly Lanao del Sur, LGU readiness means are higher than respondent-readiness means. This may indicate that respondents recognize institutional structures or potential resources within their LGUs even when individual technical confidence remains limited.",
    "Second, perceived LGU readiness is similar to, or slightly above, self-rated readiness. Among the 76 current-BARMM respondents who answered both items, the LGU rating was higher in 18 cases, the same in 51 and lower in 7; the mean paired difference is 0.17 points (95% bootstrap interval 0.04 to 0.32). The difference is small and is not used to support any recommendation on its own.")

# 6.9 provisional hypotheses
rep("## 6.9 Area-Specific Readiness Classification for Program Targeting", "## 6.9 Provisional Program-Entry Hypotheses")
rep("For purposes of policy programming, the findings may be organized into three broad intervention profiles. These are programmatic categories rather than formal certifications of PPP readiness.",
    "For purposes of policy programming, the findings may be organized into two provisional program-entry hypotheses. They are starting points for program design, not certifications of PPP readiness. An area moves between profiles only when the administrative evidence described in Section {S:Embedded Readiness Evidence Register} shows it.")
rep("| Diagnostic / Validation Priority | Sulu | LGU-specific validation, respondent clarification, knowledge assessment, institutional capacity verification |\n", "")
rep("This classification provides a more useful policy interpretation than simply ranking areas from “highest” to “lowest.”",
    "Sulu is a comparative record only and is not used for BARMM targeting (Annex A). This framing provides a more useful policy interpretation than ranking areas from “highest” to “lowest.”")

# 6.10
rep("Taken collectively, the five area profiles establish", "Taken collectively, the four current-BARMM area profiles indicate")
rep("Lanao del Sur provides the strongest evidence of a developing institutional base, while Tawi-Tawi demonstrates the clearest gap between conceptual awareness and operational readiness. Basilan and Maguindanao occupy intermediate positions characterized by moderate awareness and partial readiness. Sulu presents a distinctive profile in which the recorded readiness scores are relatively high despite weak recorded PPP knowledge, requiring further validation before drawing firm conclusions.",
    f"Lanao del Sur records the highest readiness means among areas with at least 20 records, and Maguindanao (combined) provides the broadest base. The Basilan and Tawi-Tawi figures are indicative only ({IND}). The Sulu records are reported separately in Annex A.")
rep("and subject anomalous or internally inconsistent results to targeted validation before using them for policy prioritization.",
    "and flag anomalous or internally inconsistent results in the dataset, without using them for prioritization until they are supported by administrative evidence (Section {S:Embedded Readiness Evidence Register}).")

# 6.11
rep("Of the 98 respondents, 56 (57.14%) reported having heard of PPP, while 57 (58.16%) provided at least one substantive entry in the designated knowledge fields.",
    "Of the 90 current-BARMM respondents with a recorded Yes/No answer, 56 (62.2%) reported having heard of PPP; one record had no response and is excluded, consistent with Section {S:Treatment of Missing Data}. For the contractual total of 98 records the figure is 56 of 94 valid responses (59.6%). Fifty-seven of the 98 records (58.2%) contain at least one substantive entry in the designated knowledge fields; because the coding protocol treats an empty knowledge field as “no entry”, this indicator uses all records.")
rep("Awareness varies considerably across areas. Tawi-Tawi recorded the highest reported awareness at 100%, followed by Lanao del Sur at 76.19%, Basilan at 55.56%, and Maguindanao at 54.39%. Sulu recorded no affirmative responses in the available Yes/No data; however, three of its seven records were blank, and therefore the result should be interpreted as limited recorded awareness rather than definitive absence of awareness.",
    f"Awareness varies across areas: Basilan 55.6% {IND}, Lanao del Sur 76.2%, Maguindanao (combined) 55.4% and Tawi-Tawi 100% {IND}. The Sulu comparative records are discussed in Annex A.")

# =========================================================================== Chapter 7
rep("The pooled respondent-readiness score is approximately 2.22, while perceived LGU readiness is approximately 2.40 on the four-point scale. These results place the participating LGUs between *“A Little Ready”* and *“Ready,”* indicating",
    "For the current-BARMM subset, the respondent-readiness mean is 2.18 (n = 84) and the perceived LGU-readiness mean is 2.39 (n = 76) on the four-point scale (2.22 and 2.40 for all 98 records). Both fall in the *A Little Ready* band, indicating")
rep("The clearest illustration of this gap is Tawi-Tawi. All four respondents reported having heard of PPP and recorded knowledge entries, yet both respondent and LGU readiness averaged only **1.50**, equivalent to *“A Little Ready.”* Awareness, therefore, does not automatically translate into implementation capability.",
    "The gap is visible in the pooled current-BARMM data: most respondents have heard of PPP (62.2%), but few rate their awareness as High (3 of 82), fewer than one in three report any PPP participation (30.0%), and only 31.0% rate themselves “Ready” or better. Awareness, therefore, does not automatically translate into implementation capability. The Tawi-Tawi records (n = 4; both means 1.50, in the *Not Ready* band) are consistent with this pattern but too few to serve as independent evidence.")
rep("A similar caution applies to Sulu, where the available awareness and knowledge fields contain substantial missingness while recorded readiness scores are relatively higher. This divergence should not be interpreted as proof of strong institutional capability; rather, it demonstrates the importance of validating self-assessed readiness against objective indicators of participation, staffing, project preparation, and actual transaction experience.",
    "The same caution applies wherever self-rated readiness and recorded knowledge diverge, as in the Sulu comparative records (Annex A). Self-assessed readiness should be read against documentary indicators of participation, staffing, project preparation and transaction experience, which Section {S:Embedded Readiness Evidence Register} captures through routine workflows.")

PART = """## 7.4.1 Participation as a Behavioural Indicator

Reported participation in PPP-related activities is the closest thing in the dataset to a behavioural indicator, so it anchors any claim that a respondent has moved beyond awareness. In the current-BARMM subset, 24 of 80 valid respondents (30.0%; 95% interval roughly 21% to 41%) reported participating. The cross-tabulation below uses the 80 records that answered both items.

<!-- table widths=150,75,75,75,76 -->
| Heard of PPP × participated | Records | Share of 80 | Mean self-readiness (n) | Reading |
|:---|:---:|:---:|:---:|:---|
| Heard — participated | 15 | 18.8% | 2.57 (14) | Awareness converted into some practice |
| Heard — did not participate | 36 | 45.0% | 2.03 (33) | Awareness without practice; the largest group |
| Not heard — participated | 9 | 11.3% | 3.00 (7) | Logically inconsistent; flagged in the dataset |
| Not heard — did not participate | 20 | 25.0% | 1.85 (20) | Entry-level group |

The largest group has heard of PPP but has not taken part in any PPP-related activity, which supports the study's knowledge-to-implementation finding more directly than any area comparison. Nine records report participation without having heard of PPP; this is flagged as a logical inconsistency under the study's validation rules and is not interpreted further.

"""
insert_before("## 7.5 Nature of Existing Experience", PART)

rep("For BARMM LGUs, the principal challenge is therefore not the absence of a national PPP framework,",
    "LGU PPPs in BARMM proceed under RA No. 11966. The implementing rules of the Bangsamoro Local Governance Code (BAA No. 49) provide that constituent LGUs may enter into PPPs pursuant to RA No. 11966, and the Code itself bars PPP or joint-venture guidelines, codes or ordinances that are not issued in accordance with it. The regional PPP bills (BTA Bill Nos. 243 and 329) were not enacted before the Bangsamoro Transition Authority Parliament closed in October 2026; statements that the PPP Code “does not currently include BARMM” concern the regional government's own PPPs and do not bar LGU PPPs. This reading should be confirmed by MTIT legal counsel.\n\nFor BARMM LGUs, the principal challenge is therefore not the absence of a national PPP framework,")

rep("The integrated dataset contains 98 respondent records from Basilan, Sulu, Tawi-Tawi, Lanao del Sur, and Maguindanao. Of these, 56 respondents (57.14%) reported having heard of PPP, while 57 respondents (58.16%) had at least one substantive knowledge entry. However, only 3 of 85 recorded awareness-rate responses were classified as High, compared with 46 Low and 36 Medium. The pooled respondent-readiness mean was approximately 2.22, while the LGU-readiness mean was approximately 2.40 on the four-point scale.",
    "The integrated dataset contains 98 respondent records; the 91 current-BARMM records come from Basilan, Lanao del Sur, Maguindanao (combined) and Tawi-Tawi, with Sulu reported in Annex A. Of the 90 current-BARMM respondents with a recorded answer, 56 (62.2%) reported having heard of PPP. However, only 3 of 82 recorded awareness-rate responses were High, compared with 43 Low and 36 Medium, and 24 of 80 (30.0%) reported any PPP participation. The respondent-readiness mean was 2.18 (n = 84) and the LGU-readiness mean 2.39 (n = 76), both in the *A Little Ready* band.")
rep("## 7.16 Institutional Readiness Is Higher Than Individual Readiness", "## 7.16 Perceived LGU Readiness Is Similar to, or Slightly Above, Self-Rated Readiness")
rep("The integrated results show a respondent-readiness mean of approximately 2.22, compared with approximately 2.40 for LGU readiness. This difference suggests that respondents perceive their organizations as somewhat more capable of supporting PPP activity than they perceive their own individual preparedness.\n\nThis creates an important institutional opportunity.",
    "The current-BARMM means are 2.18 for respondents (n = 84) and 2.39 for LGU readiness (n = 76). Because these are computed on different respondent sets, the comparison was repeated for the 76 respondents who answered both items. The LGU rating was higher in 18 cases, equal in 51 and lower in 7; the mean paired difference is 0.17 points (95% bootstrap interval 0.04 to 0.32). Respondents rated their LGUs slightly higher than themselves on average, but the difference is small and is not relied on for any recommendation.\n\nThe case for a focal mechanism rests instead on documentary evidence: the absence of assigned PPP responsibility in most LGUs.")
rep("**Lanao del Sur** demonstrates the strongest overall readiness signal among the supplied datasets, suggesting",
    "**Lanao del Sur** has the highest recorded readiness means among areas with at least 20 records, suggesting")
rep("**Basilan** and **Tawi-Tawi** require interventions that combine technical capacity-building with institutional, connectivity, market-access, and investor-engagement considerations. Tawi-Tawi is particularly important analytically because its reported awareness was high while its readiness score remained low, demonstrating that awareness alone is insufficient.",
    f"**Basilan** and **Tawi-Tawi** {IND} require interventions that combine technical capacity-building with institutional, connectivity, market-access, and investor-engagement considerations. Their survey figures rest on nine and four records respectively and are indicative only.")
rep("**Sulu** requires more cautious interpretation because of missing awareness and knowledge entries and the mixed composition of the respondent group. Its relatively high readiness score should therefore be subjected to further validation rather than interpreted as definitive evidence of superior institutional capability.",
    "**Sulu** records are treated as indicative only and are excluded from BARMM aggregates (Annex A).")
rep("Instead, it provides a programmatic framework for future assessment and monitoring.",
    "Instead, it provides a programmatic framework for recording documentary evidence of progress through routine administrative workflows (Section {S:Embedded Readiness Evidence Register}).")
rep("**Interpretation A: Promising Readiness.** More than half of respondents reported awareness of PPP, substantive knowledge entries were recorded in 57 cases, and the LGU-readiness mean of 2.40 approaches the “Ready” category.",
    "**Interpretation A: Promising Readiness.** Most current-BARMM respondents reported awareness of PPP (62.2%), substantive knowledge entries were recorded in 57 of 98 records, and 42.1% rated their LGU “Ready” or better.")
rep("A positive interpretation is supported by the fact that 56 of 98 respondents (57.14%) reported having heard of PPP, while 57 respondents (58.16%) had at least one substantive knowledge entry.",
    "A positive interpretation is supported by the fact that 56 of 90 current-BARMM respondents with a recorded answer (62.2%) reported having heard of PPP, while 57 of the 98 records (58.2%) had at least one substantive knowledge entry.")
rep("The institutional-readiness mean of approximately 2.40 is also relatively stronger than the individual respondent-readiness mean of approximately 2.22. This may indicate",
    "Respondents also rated their LGUs slightly higher than themselves (a mean paired difference of 0.17 points on 76 current-BARMM pairs). This may indicate")
rep("Among the 85 recorded awareness-rate responses, only three were classified as High, compared with 46 Low and 36 Medium. The readiness averages also remain between “A little ready” and “Ready” on the four-point instrument.",
    "Among the 82 current-BARMM awareness-rate responses, only three were High, compared with 43 Low and 36 Medium. The readiness means (2.18 and 2.39) fall in the *A Little Ready* band.")
rep("The Tawi-Tawi results provide a particularly useful illustration: the available respondents recorded 100% awareness, yet the area-level respondent and LGU readiness means were both 1.50. This indicates that awareness and operational capability can diverge substantially.",
    "The pooled current-BARMM results show the divergence: 62.2% have heard of PPP, but only 30.0% report any participation and 31.0% rate themselves “Ready” or better. The Tawi-Tawi records (n = 4) point the same way but are indicative only.")
rep("The study therefore treats readiness scores as diagnostic indicators of perceived capability, not as objective certifications of institutional competence.",
    "The study therefore treats readiness scores as diagnostic indicators of perceived capability, not as objective certifications of institutional competence. Verification of actual capability comes from documents that LGUs already have to produce, recorded in the Embedded Readiness Evidence Register (Section {S:Embedded Readiness Evidence Register}); it does not require a further survey.")
rep("The integrated dataset contains 98 records, but the sample was generated through the study's field activities",
    "The integrated dataset contains 98 respondent records (91 current-BARMM), drawn from an as-yet-unreconciled number of LGUs and offices. The sample was generated through the study's field activities")
rep("The geographic distribution is also uneven, with 57 respondents from Maguindanao, compared with 21 from Lanao del Sur, 9 from Basilan, 7 from Sulu, and 4 from Tawi-Tawi.",
    "The geographic distribution is also uneven, with 57 records from Maguindanao (combined), compared with 21 from Lanao del Sur, 9 from Basilan and 4 from Tawi-Tawi, plus 7 comparative records from Sulu.")
rep("The Sulu dataset requires particular caution because the respondent group is not composed exclusively of LGU personnel. It includes participants associated with other institutions, including TESDA and cooperative-related respondents. Its results should therefore not be interpreted as a definitive province-wide measure of LGU readiness.",
    "The Sulu records include TESDA and cooperative-related respondents as well as LGU personnel, and Sulu is no longer part of BARMM; they are reported in Annex A only.")
rep("For example, the Sulu awareness data contain three blank responses. These cannot appropriately be treated as “No” responses.",
    "For example, four records have no recorded answer to the basic awareness item. These cannot appropriately be treated as “No” responses.")
rep("Future monitoring should examine whether participating LGUs can establish",
    "The Evidence Register will record, as documents are issued, whether participating LGUs establish")
rep("produce technically screened project concepts, complete pre-feasibility and feasibility studies, secure required approvals, attract qualified private-sector interest, and progress suitable projects toward procurement and implementation.",
    "produce technically screened project concepts, complete pre-feasibility and feasibility studies, secure required approvals, attract qualified private-sector interest, and progress suitable projects toward procurement and implementation.", count=1)

# =========================================================================== Chapter 8
rep("Of the 98 respondents, 56 (57.14%) reported having heard of PPP, while 57 (58.16%) had at least one recorded knowledge entry based on the study's coding protocol.",
    "Of the 90 current-BARMM respondents with a recorded answer, 56 (62.2%) reported having heard of PPP (59.6% of 94 valid answers across all 98 records), while 57 of the 98 records (58.2%) had at least one recorded knowledge entry based on the study's coding protocol.")
rep("with only 3 of 85 recorded responses classified as High. More importantly, the relationship between awareness and readiness was not consistently proportional. Tawi-Tawi, for example, recorded 100% reported awareness among its four respondents, yet its respondent and LGU readiness means were both only 1.50. Conversely, Lanao del Sur demonstrated a stronger overall readiness signal despite having a lower absolute number of respondents.",
    "with only 3 of 82 current-BARMM responses classified as High. More importantly, awareness did not translate proportionally into practice or readiness: only 30.0% of respondents reported any PPP participation and 31.0% rated themselves “Ready” or better.")
rep("The pooled readiness assessment produced an approximate mean of 2.22 out of 4.00 for respondents and 2.40 out of 4.00 for LGU-level readiness among recorded responses. These results position the participating LGUs generally between *A Little Ready* and *Ready*,",
    "For the current-BARMM subset, the readiness means are 2.18 out of 4.00 for respondents (n = 84) and 2.39 out of 4.00 for LGU-level readiness (n = 76). Both fall in the *A Little Ready* band,")
rep("## 8.3 The Participating LGUs Demonstrate Emerging Institutional Readiness, but Not Yet Consistent Transaction Capability",
    "## 8.3 The Participating LGUs Demonstrate Emerging Institutional Readiness, but Not Yet Consistent Transaction Capability")
rep("The slightly higher LGU-level readiness compared with individual respondent readiness is nevertheless significant. It suggests that respondents perceive their institutions as possessing a somewhat stronger foundation than their own individual technical preparedness. This may reflect",
    "Respondents rated their LGUs slightly higher than themselves on average (a mean paired difference of 0.17 points on 76 pairs), but the difference is small and not established as reliable. If it holds, it may reflect")
rep("Basilan recorded 5 YES responses out of 9 on basic PPP awareness (55.56%), with respondent readiness at approximately 2.11 and LGU readiness at approximately 2.38. This suggests an emerging foundation but a continuing need for both awareness-building and applied technical support.",
    f"Basilan {IND} recorded 5 YES responses out of 9 on basic PPP awareness, with respondent readiness of 2.11 and LGU readiness of 2.38. With nine records these figures are indicative only.")
rep("Tawi-Tawi recorded 4 YES responses out of 4 (100%) on basic awareness, yet both respondent and LGU readiness averaged approximately 1.50. This is the clearest empirical illustration of the study's central awareness-readiness gap: **high reported awareness does not necessarily produce high institutional capability**.",
    f"Tawi-Tawi {IND} recorded 4 YES responses out of 4 on basic awareness, with both readiness means at 1.50. The pattern is consistent with the study's central awareness-readiness gap, which rests on the pooled data: **high reported awareness does not necessarily produce high institutional capability**.")
rep("Maguindanao, which contributed the largest number of respondents (57), recorded 31 YES responses out of 57 on basic awareness (54.39%), respondent readiness of approximately 2.14, and LGU readiness of approximately 2.32.",
    "Maguindanao del Norte, del Sur and SGA (combined), which contributed the largest number of records (57), recorded 31 YES responses out of 56 valid answers on basic awareness (55.4%), respondent readiness of 2.14 (n = 51) and LGU readiness of 2.32 (n = 47).")
rep("Lanao del Sur produced the strongest readiness signal among the areas assessed, with 16 of 21 respondents (76.19%) reporting awareness, a respondent readiness mean of approximately 2.45, and an LGU readiness mean of approximately 2.82.",
    "Lanao del Sur produced the highest recorded readiness means among areas with at least 20 records, with 16 of 21 respondents (76.2%) reporting awareness, a respondent readiness mean of 2.45 (n = 20) and an LGU readiness mean of 2.82 (n = 17).")
rep("Sulu requires particularly careful interpretation. The dataset contains three unrecorded responses for the basic awareness question, four recorded NO responses, and no recorded YES responses. Its recorded readiness means—approximately 2.83 for respondents and 2.50 for LGU readiness—also appear comparatively stronger than its awareness and knowledge entries would suggest. Moreover, the respondent group includes LGU and TESDA/cooperative-related participants and therefore should not be interpreted as a pure LGU-wide provincial sample.",
    "The Sulu records are reported in Annex A as a comparative survey area; Sulu has been part of Region IX since Executive Order No. 91, s. 2025.")
rep("These conditions make province-to-province comparisons useful",
    "These conditions make area comparisons useful")
rep("Objective assessment of readiness would require documentary validation, review of existing project-development processes, personnel qualifications, institutional mandates, project documents, financial capacity, and other administrative evidence.",
    "Objective assessment of readiness would require documentary validation, review of existing project-development processes, personnel qualifications, institutional mandates, project documents, financial capacity, and other administrative evidence. These documents are captured through existing legal and administrative workflows (Recommendation 14, revised), not through further research.")
rep("Furthermore, some variables contain missing responses, and the Sulu dataset includes respondents from LGU and TESDA/cooperative-related contexts.",
    "Furthermore, some variables contain missing responses, the unit of analysis is the respondent record rather than the LGU, and the Sulu records (now Region IX) are reported separately.")
rep("The sample consists of 98 respondents and is unevenly distributed across the participating areas. Maguindanao accounts for the largest share of respondents, while Tawi-Tawi has only four respondents.",
    "The sample consists of 98 respondent records (91 current-BARMM) and is unevenly distributed across the participating areas. Maguindanao (combined) accounts for the largest share, while Tawi-Tawi has only four records.")

# =========================================================================== Chapter 9
rep("""12. Affordability/value-for-money considerations.""", """12. Affordability/value-for-money considerations; and
13. Shari'ah-compliance consideration (Yes / No / Unknown), so that availability-payment and lease-type structures can be flagged early for MTIT and Bangsamoro Board of Investments advisory input. The survey did not measure Islamic-finance readiness, and this field does not imply that it did.""")
rep("11. Environmental and social considerations; and", "11. Environmental and social considerations;")
rep("""### Sulu

<!-- noindent -->Because of the missing awareness/knowledge responses and the mixed composition of the respondent group, the immediate priority should include:

- data validation;
- LGU-specific readiness assessment;
- institutional profiling;
- project validation; and
- targeted capacity development.
""", """### Sulu (comparative record only)

<!-- noindent -->Sulu has been part of Region IX since Executive Order No. 91, s. 2025. No BARMM technical assistance is programmed on the basis of the Sulu records, which are reported in Annex A; any follow-up is for Region IX institutions.
""")
section("Recommendation 14", """<!-- noindent -->MTIT-BOI will not undertake further readiness surveys or periodic assessments. LGU PPP readiness will instead be evidenced through documents that LGUs and BARMM offices already produce or are legally required to produce:

- PPP Unit or focal-person designations (RA No. 11966, Sec. 28);
- Lists of PPP Projects and their updates (RA No. 11966, Sec. 6 and its IRR);
- Local Development Council confirmations and Sanggunian approvals (RA No. 11966, Sec. 7);
- PPP-tagged entries in the Local Development Investment Program and Annual Investment Program (BAA No. 49, Sec. 118);
- Project Information Sheets and screening outputs from routine PPP Center, MinDA or MTIT capacity-building;
- PDMF applications; and
- monitoring submissions to the PPP Center.

<!-- noindent -->MTIT-BOI will maintain an **Embedded Readiness Evidence Register**, keyed to PSGC codes, that records each document's existence, date and issuing office. An LGU's maturity level is updated only when a qualifying document is on file. Fiscal data (BLGF Statements of Receipts and Expenditures, COA annual audit reports) and governance data (CMCI, past SGLG results) that are already published are attached as context. The Register is updated at each administrative trigger and summarized annually in MTIT-BOI's regular accomplishment report.

<!-- noindent -->This moves the evidence base from **perceived readiness** toward **demonstrated readiness** without any new data collection. The instruments, triggers and maturity mapping are set out in Section {S:Embedded Readiness Evidence Register}.""",
        new_heading="Recommendation 14: Maintain an Embedded Readiness Evidence Register")
rep("| Research/Data | Validate existing dataset | Conduct periodic readiness assessments | Improved policy evidence |",
    "| Research/Data | Reconcile existing records to LGUs and PSGC codes | Maintain the Embedded Readiness Evidence Register | Documentary, not perceived, readiness evidence |")
rep("6. Conduct periodic PPP readiness assessments.", "6. Update the Embedded Readiness Evidence Register at each administrative trigger.")
rep("**11. Conduct periodic readiness assessments using both self-reported and documentary evidence.**",
    "**11. Maintain the Embedded Readiness Evidence Register, recording legally mandated PPP documents as LGUs issue them.**")

# =========================================================================== Chapter 10
rep("- preparation of periodic regional PPP readiness reports.", "- preparation of the annual Evidence Register summary within MTIT-BOI's regular accomplishment report.")
rep("8. Conduct periodic readiness reassessments.", "8. Update the Evidence Register at each administrative trigger (List of PPP Projects update, LDC/Sanggunian action, AIP approval, SRE posting, CMCI submission).")
rep("""| Mean respondent readiness score | Repeat four-point readiness assessment |
| Mean LGU readiness score | Repeat institutional readiness assessment |
| Percentage of respondents with High awareness-rate classification | Repeat survey |""",
    """| LGUs with at least one verified artifact at maturity Levels 2, 3 and 4 | Evidence Register count by level |
| Median days from Project Information Sheet to LDC confirmation | Evidence Register dates |
| LGUs with a PPP Unit or focal-person order on file | Evidence Register (RA No. 11966, Sec. 28) |""")
rep("The existing study's readiness scores—approximately **2.22 for respondents and 2.40 for LGU-level readiness**—should serve as the baseline for subsequent reassessment, subject to validation and consistent application of the study's coding methodology.",
    "The study's self-rated readiness means—**2.18 for respondents and 2.39 for LGU-level readiness** in the current-BARMM subset—remain a one-time baseline of perceptions. They will not be re-measured by survey; progress is tracked through the documentary indicators above.")

REGISTER = """## 10.10.1 Embedded Readiness Evidence Register

<!-- noindent -->**Principle.** Readiness is evidenced by dated, signed documents that LGUs, BARMM ministries or national agencies already produce. MTIT-BOI's only new act is to record each document's existence and date in an Evidence Register, kept as a tab of the existing workbook and keyed to PSGC codes. No surveys, focus group discussions, field validation or periodic assessments are involved.

<!-- noindent -->Dimension codes: AK = awareness/knowledge; IN = institutional; TE = technical; FI = financial/fiscal; EE = enabling environment; PO = project opportunity. Levels refer to the capability maturity model in Section {S:A Regional Capability Maturity Model}.

<!-- table widths=30,90,84,70,90,87 -->
| No. | Routine instrument | Legal or administrative basis | Owner | Evidence produced (dimension) | Maturity signal and frequency |
|:---:|:---|:---|:---|:---|:---|
| B1 | List of PPP Projects and updates | RA 11966 Sec. 6 and IRR; updates submitted within 7 days of approval | Planning and Development Coordinator or PPP focal person; LCE approves | List exists (PO, IN); entries with concept notes (TE); inclusion in LDIP/AIP (EE) | List → Level 2; screened concepts → Level 3; on each update |
| B2 | LDC confirmation and Sanggunian approval | RA 11966 Sec. 7 (LDC 30 days, deemed approved on inaction; approving body 120 days) | LDC secretariat; Sanggunian secretary | Resolutions and minutes (IN, EE); outcome indicators (TE) | LDC confirmation → Level 3; Sanggunian approval → Level 4; event-driven |
| B3 | PPP Unit or focal-person designation | RA 11966 Sec. 28 | Local Chief Executive | Executive or office order naming members (IN) | Level 2; on issuance and after any change in the order |
| B4 | CDP / LDIP / AIP cycle | BAA No. 49 Secs. 118, 121, 126 and IRR | LDC; Sanggunian; MTIT provincial offices | PPP-candidate PAP in LDIP/AIP (PO); funded preparation line (FI); investment promotion unit (IN) | PPP candidates in approved LDIP → Level 2; budgeted preparation → Level 3; annual |
| B5 | BEDC Annual Investment Program and BDIP | 2nd BDP 2023–2028 investment programming | BPDA as BEDC secretariat; MTIT as member | LGU PAPs flagged with a PPP modality (PO, EE) | Context; annual (template change proposed through MTIT's BEDC seat) |
| B6 | BLGF Statement of Receipts and Expenditures | BLGF reporting through the LIFT system | LGU treasurer; BLGF publishes | Local-source revenue share, NTA dependency, economic-enterprise receipts (FI) | Context only; quarterly/annual |
| B7 | COA annual audit report | RA 11966 Sec. 31; COA audit cycle | COA; LGU | Audit opinion; asset and land-record findings (FI, IN, PO) | Context only; annual |
| B8 | CMCI data submission | DTI CMCI, co-implemented in BARMM by MTIT | MTIT provincial offices; LGU CMCI focal persons | Pillar scores; submission completeness (EE, FI, IN) | Context only; annual |
| B9 | SGLG results (past cycles) | RA 11292; MILG assessment in BARMM | MILG | Pass/fail and governance-area results (IN, FI, EE) | Context only; historical results, no dependence on a new cycle |
| B10 | PPP Center monitoring and PDMF records | RA 11966 Secs. 15, 16 and 26 | LGU PPP Unit; PPP Center | PDMF application (TE, FI); contract-management plan or monitoring report | PDMF → Level 3–4; monitoring report → Level 5; event-driven |
| B11 | Training outputs | PPP Center, MinDA and MTIT training calendars | MTIT-BOI training focal | Project Information Sheet or MCA screening output filed after training (TE, PO) | Attendance → Level 1; PIS → Level 2; MCA output → Level 3; every training |
| B12 | Coordination platforms | BPDA–PPP Center Memorandum of Cooperation (18 Nov 2025); MinDA–PPP Center Mindanao PPP Desk (23 Sep 2025) | MTIT-BOI | Screening review memos (TE) | Logged as issued |

<!-- noindent -->**Minimum documentary evidence by maturity level.**

<!-- table widths=120,221,110 -->
| Maturity level | Minimum documentary evidence (any one unless noted) | Instruments |
|:---|:---|:---|
| Level 0 – No/limited awareness | No PPP artifact on file | — |
| Level 1 – Awareness | Attendance at a PPP Center, MinDA or MTIT orientation | B11 |
| Level 2 – Emerging capability | PPP Unit or focal order, and a List of PPP Projects or Project Information Sheet | B1, B3, B11 |
| Level 3 – Project-preparation capability | MCA/screening output, LDC confirmation, or budgeted preparation funds | B2, B4, B11 |
| Level 4 – Transaction capability | Sanggunian approval, PDMF application, or procurement notice | B2, B10 |
| Level 5 – Institutionalized capability | Contract-management plan or monitoring report to the PPP Center | B10 |

<!-- noindent -->Fiscal context (B6, B7) and governance context (B8, B9) never move an LGU up a level. They are recorded alongside the level so that self-ratings are not read in isolation. Where self-rated readiness and documentary evidence diverge, the documentary evidence governs programming decisions.

## 10.10.2 Remediation and Evidence Register Implementation Schedule

<!-- table widths=22,120,70,95,72,72 -->
| No. | Action | Owner | Existing instrument or trigger | Timing | Cost |
|:---:|:---|:---|:---|:---|:---|
| 1 | Retrieve respondent master list, attendance sheets and activity reports; assign PSGC codes | MTIT-BOI records officer | Workbook “Data Clarifications” sheet; MTIT activity files | Within 2 weeks | About zero |
| 2 | Re-base all percentages on valid n; show valid n in tables | Study analyst | Existing workbook | Within 2 weeks | About zero |
| 3 | Report Sulu in Annex A; recompute current-BARMM aggregates (91 records) | Study analyst | Supreme Court ruling (final 26 Nov 2024); EO No. 91, s. 2025 | Within 2 weeks | About zero |
| 4 | Correct geography labels | Study analyst | PSA PSGC | Within 2 weeks | About zero |
| 5 | Apply small-sample rule, banding rule, paired test and participation cross-tabulation | Study analyst | Existing workbook | Within 3 weeks | About zero |
| 6 | Renumber sections; correct sampling wording; add legal paragraph | Analyst and editor | — | Within 3 weeks | About zero |
| 7 | Replace research-dependent recommendations | Analyst; BOI Director approval | — | Within 3 weeks | About zero |
| 8 | Create the Evidence Register tab (PSGC × instrument × date × level) | MTIT-BOI | Existing workbook | Within 1 month | About zero |
| 9 | Memo asking LGUs to copy MTIT-BOI on List of PPP Projects submissions and PPP Unit orders | MTIT Minister or BOI Director | RA 11966 Secs. 6 and 28; IRR 7-day rule | Next quarter | Low |
| 10 | Require post-training filing of Project Information Sheets or MCA outputs | MTIT-BOI training focal | PPP Center and MinDA calendars; BPDA–PPP Center MoC | Every training | About zero |
| 11 | Propose a “PPP candidate” modality field in AIP/LDIP templates | MTIT through its BEDC seat; BPDA | BEDC AIP cycle; BAA No. 49 Sec. 118 | Next AIP call | About zero |
| 12 | Attach BLGF SRE ratios, COA opinion, CMCI pillars and past SGLG results to reconciled records | Study analyst | Published BLGF, COA, DTI and MILG data | After action 1 | About zero |
| 13 | Route screening reviews through the BPDA–PPP Center MoC and the Mindanao PPP Desk; log review memos | MTIT-BOI | Existing MoC and Desk | Ongoing | About zero |
| 14 | Summarize the Register annually in the MTIT accomplishment report | MTIT-BOI | Regular annual reporting | Annually | About zero |

<!-- noindent -->If the respondent master list cannot be found, the study reports at area level only and says so; respondent identities are not reconstructed by contacting respondents.

"""
m = re.search(r"(?m)^## 10\. 11 Monitoring Frequency and Reporting", s)
assert m
s = s[:m.start()] + REGISTER + s[m.start():]

# =========================================================================== Chapter 11
rep("# CHAPTER 11: RESEARCH GOVERNANCE, VALIDATION AND DATA QUALITY", "# CHAPTER 11: DATA STEWARDSHIP, EVIDENCE GOVERNANCE AND DATA QUALITY")
section("Validation of the Sulu Dataset", """The Sulu records require particular interpretive caution, and since Executive Order No. 91, s. 2025 they describe a province of Region IX.

<!-- noindent -->The records contain:

- seven respondents;
- four recorded NO responses to the basic awareness item;
- three unrecorded responses;
- no recorded YES responses;
- no recorded knowledge entries; and
- comparatively higher recorded readiness means.

The respondent group includes LGU and TESDA/cooperative-related participants and is not a homogeneous sample of LGU personnel. The study does not interpret the Sulu data as establishing that “0% of Sulu LGUs are aware of PPP.”

The records are retained as a contractual comparative survey area (Annex A), flagged as internally inconsistent in the dataset and excluded from BARMM aggregates. No further BARMM validation work is programmed for them.

This treatment demonstrates an important research-governance principle: an anomalous result should be flagged and explained rather than automatically corrected or discarded.""", new_heading="Treatment of the Sulu Records")
section("Future Validation Strategy", """<!-- noindent -->The findings of this study are a baseline of perceptions. They will not be re-validated through new fieldwork. Continuity of evidence will come from three routine sources:

1. retrieval of existing MTIT-BOI records (respondent master list, attendance sheets, activity reports) to reconcile respondents to LGUs and PSGC codes;
2. linkage of the reconciled dataset to published administrative data (BLGF Statements of Receipts and Expenditures, COA annual audit reports, DTI-MTIT CMCI, past SGLG results, PSA PSGC); and
3. the Embedded Readiness Evidence Register (Recommendation 14), which records legally mandated PPP documents as LGUs issue them.

<!-- noindent -->Where self-rated readiness and documentary evidence diverge, the documentary evidence governs programming decisions.""", new_heading="Evidence Continuity Strategy")
rep("Data Governance for Future Monitoring", "Data Governance for the Evidence Register")
rep("Future monitoring should therefore maintain a centralized PPP readiness and pipeline database containing, at minimum:",
    "MTIT-BOI should therefore maintain a centralized PPP readiness and pipeline database, built on the Evidence Register, containing, at minimum:")
rep("This database should be updated periodically and used as the primary management instrument",
    "This database should be updated at each administrative trigger and used as the primary management instrument")

rep("Future validation should supplement these scores with observable evidence, including:",
    "These scores are read alongside observable documentary evidence, recorded in the Evidence Register as LGUs produce it, including:")
rep("This would permit future studies to compare:", "This permits MTIT-BOI to compare, without further survey work:")
rep("- identifying areas requiring additional validation; and\n- generating hypotheses for subsequent research.",
    "- identifying records that need documentary support before they inform programming; and\n- framing hypotheses that the Evidence Register can confirm or refute over time.")
rep("### REASSESS\n\n<!-- noindent -->↓ Use the baseline for future institutional and project-level validation.",
    "### RECONCILE\n\n<!-- noindent -->↓ Compare the baseline with documentary evidence as it enters the Evidence Register.")
rep("whether future data collections are suitable for policy", "whether administrative data drawn into the Evidence Register are suitable for policy")

rep("- **Unpublished Research Materials**", """- **Sources added in the remediated edition**
- Bangsamoro Parliament. (2023). *Bangsamoro Autonomy Act No. 49: Bangsamoro Local Governance Code*. https://parliament.bangsamoro.gov.ph/wp-content/uploads/2024/01/BAA-No.-49-BLGC-For-Publication.pdf
- Congress of the Philippines. (2021). *Republic Act No. 11550: An act dividing the Province of Maguindanao into the Province of Maguindanao del Norte and the Province of Maguindanao del Sur*.
- Office of the President of the Philippines. (2025). *Executive Order No. 91, s. 2025* (placing the Province of Sulu in Region IX).
- Philippine Statistics Authority. (2024). *Eight new municipalities in the Bangsamoro Autonomous Region in Muslim Mindanao*. https://psa.gov.ph/content/eight-new-municipalities-bangsamoro-autonomous-region-muslim-mindanao
- Philippine Statistics Authority. (2025). *Province of Sulu officially transferred to Region IX (Zamboanga Peninsula)*. https://psa.gov.ph/content/province-sulu-officially-transferred-region-ix-zamboanga-peninsula
- Public-Private Partnership Center. (2025). *2025 capacity-building activities*. https://ppp.gov.ph/2025-capacity-building-activities/
- Supreme Court of the Philippines. (2024). Decision of 9 September 2024 and Resolution of 26 November 2024 on the exclusion of the Province of Sulu from the BARMM.
- United Nations Economic and Social Commission for Asia and the Pacific. (n.d.). *PPP readiness self-assessment*. https://www.unescap.org/resources/ppp-readiness-self-assessment
- **Unpublished Research Materials**""")

# =========================================================================== A12 renumbering
lines = s.split("\n")
chap = None
counter = {}
newnum = {}
for i, ln in enumerate(lines):
    mc = re.match(r"^# CHAPTER (\d+)", ln)
    if mc:
        chap = int(mc.group(1)); counter = {"sec": 0, "sub": 0}
        continue
    if ln.startswith("# ANNEX"):
        chap = None
        continue
    if chap is None:
        continue
    mh = re.match(r"^## (\d+)\.\s?(\d+)(\.(\d+))?\s+(.*)$", ln)
    if mh:
        title = mh.group(5)
        if mh.group(3):  # inserted sub-section (x.y.z)
            counter["sub"] += 1
            num = f"{chap}.{counter['sec']}.{counter['sub']}"
            lines[i] = f"### {num} {title}"
        else:
            counter["sec"] += 1; counter["sub"] = 0
            num = f"{chap}.{counter['sec']}"
            lines[i] = f"## {num} {title}"
        newnum[title] = num
s = "\n".join(lines)
for m in re.finditer(r"(?m)^## (A\.\d+) (.*)$", s):
    newnum[m.group(2)] = m.group(1)


def resolve(mo):
    key = mo.group(1)
    hits = [n for t, n in newnum.items() if t.startswith(key)]
    assert hits, f"unresolved section ref {key}"
    return hits[0]


s = re.sub(r"\{S:([^}]+)\}", resolve, s)
s = s.replace("{{", "{").replace("}}", "}")
leftover = re.findall(r"\{S:[^}]+\}", s)
assert not leftover, leftover

# guard: no research-dependent recommendation remains
for bad in ("Conduct periodic", "follow-up assessment should be conducted", "Repeat survey", "Additional LGU-specific assessment",
            "more comprehensive validation exercise", "randomly selected", "57.14%"):
    assert bad not in s[s.index("# CHAPTER 1:"):], f"residual text: {bad}"
open(OUT, "w", encoding="utf-8").write(s)
print("remediated:", len(LOG), "edits;", len(newnum), "sections numbered")
