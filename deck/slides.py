"""The deck, defined once. Every format (HTML, PNG, PDF, PowerPoint) is generated from SLIDES, so they cannot disagree.

Each slide: headline (a full sentence), body (about 25 words at most), visual (a key in deck.visuals, or None),
columns (for the verdict slide), solid (how firm the answer is), notes (what to say, in the first person).
All numbers come from deck.numbers.N.
"""

from .numbers import N

o = N["odds"]
r2, r5, r10 = N["ratios"][2], N["ratios"][5], N["ratios"][10]
w = N["woman"]
ab = N["age_bands"]
M = N["m"]
reb = M["m5"]["rebalancing"]
rule, cur = M["glucose_140_rule"], M["current"]["vs_glucose_rule"]
inter = M["m3"]["comparison"]["Age x glucose interaction"]["auc"]

SLIDES = [
    dict(
        id="s1",
        visual="s1",
        headline="Can six routine measurements tell us who should get a diabetes test?",
        body="A screening question: who to test first, not who has diabetes. I rebuilt a college project from the ground up to answer it honestly.",
        solid=None,
        notes=f"This is a screening question. The tool does not diagnose anyone; it ranks women so that limited tests go to the people most likely to need them. "
        f"The picture is one woman: her six measurements give a risk of {w['risk_pct']}%, and the green band is the range that risk could really be in. "
        f"I started from a college project and rebuilt it with fair testing, honest limits and an outside check.",
    ),
    dict(
        id="s2",
        visual="s2",
        headline=f"The data: {N['n']} women from one community, and {N['share']}% were diagnosed within five years",
        body="Pima women near Phoenix, aged 21 and over, published in 1988. Eight measurements each. Diabetes is far more common here than in most populations.",
        solid=None,
        notes=f"{N['n']} women of Pima heritage, measured once, then followed for five years: {N['cases']} were diagnosed. "
        f"That is a much higher rate than most populations, which matters at the end of the talk.",
    ),
    dict(
        id="s3",
        visual="s3",
        headline=f"The {N['lucky_orig']}% accuracy in the original was a lucky split",
        body=f"Testing once is like judging a student on one quiz. Tested 200 times, the same method averages {N['lucky_mean']}%, and the original split beat {N['lucky_below']}% of the others.",
        solid="firm",
        notes=f"The original notebook split the women once and got {N['lucky_orig']}%. I repeated the split 200 ways with the same method: results run from {N['lucky_min']}% to {N['lucky_max']}%, "
        f"average {N['lucky_mean']}%. The original happened to land better than {N['lucky_below']}% of them. Everything after this uses 50 repeated tests, never one.",
    ),
    dict(
        id="s4",
        visual="s4",
        headline="Half the insulin readings were never taken, so the model does without them",
        body="The file writes a zero where nothing was measured. Filling the gaps seven ways made no difference, so insulin and skinfold were dropped.",
        solid="firm",
        notes=f"A zero for insulin means 'not measured': {N['miss_insulin_n']} women ({N['miss_insulin']}%) have none, and {N['miss_skin_n']} ({N['miss_skin']}%) have no skinfold reading. "
        f"I tried seven ways to fill the gaps and none helped; even using the real readings added nothing. So the model has six inputs, not eight.",
    ),
    dict(
        id="s5",
        visual="s5",
        headline=f"Per 100 women like these, it catches {N['caught']} of the {N['will_be_diagnosed']} who will be diagnosed",
        body=f"The price of catching almost everyone is {N['false_alarm']} healthy women sent for a test they did not need. That trade is a choice, covered on slide 8.",
        solid="firm",
        notes=f"At the cut-off I chose, {N['caught']} of the {N['will_be_diagnosed']} women who will be diagnosed are flagged and {N['missed']} are missed. The cost is {N['false_alarm']} false alarms. "
        f"The ranking quality score (AUC) is {N['auc']:.2f}, where 0.5 is a coin flip. For comparison, flagging everyone with glucose 140 or more catches {rule['tp']} cases with {rule['fp']} false alarms; "
        f"the model, set to about the same {cur['fp']} false alarms, catches {cur['tp']}: {cur['tp'] - rule['tp']} more.",
    ),
    dict(
        id="s6",
        visual="s6",
        headline="Blood sugar matters most; weight and age follow",
        body=f"From a low to a high glucose reading the odds multiply ×{o['Glucose'][0]:.1f}. Risk rises with age to about 50, then falls. These are patterns, not causes.",
        solid="firm for glucose, likely for age",
        notes=f"Moving glucose from {o['Glucose'][1]:.0f} to {o['Glucose'][2]:.0f} multiplies the odds by {o['Glucose'][0]:.1f}; BMI {o['BMI'][1]:.0f} to {o['BMI'][2]:.0f} by {o['BMI'][0]:.1f}; "
        f"age {o['Age'][1]:.0f} to {o['Age'][2]:.0f} by {o['Age'][0]:.1f}. The small chart shows the share diagnosed by age band: it rises, peaks in the early fifties, then falls. "
        f"These are patterns in the data, not proof of cause.",
    ),
    dict(
        id="s7",
        visual="s7",
        headline="Ten models were given a fair, tuned contest. A simple one won",
        body=f"Neural networks, boosted trees and blends did not beat a model that lets three measurements curve. With {N['n']} women, the limit is the information in the data.",
        solid="likely",
        notes=f"Every model was tuned the same way and scored on women it had never seen. The {N['n_rivals']} rivals score between {N['rival_lo']:.2f} and {N['rival_hi']:.2f}; their ranges overlap the published model's. "
        f"The honest reading is that none is clearly better, so I kept the simplest one, which I can explain exactly.",
    ),
    dict(
        id="s8",
        visual="s8",
        headline="Where to draw the line is a decision about costs, not a fact in the data",
        body=f"A miss that costs 5 times an unnecessary test sets the cut-off at {N['cut_default'] * 100:.0f}%; 2 times gives {r2['cutoff'] * 100:.0f}%, 10 times {r10['cutoff'] * 100:.0f}%. The page lets you move it.",
        solid="firm",
        notes=f"The model gives a risk; the cut-off turns it into 'send for a test'. That depends on how bad a miss is compared with an unnecessary test. At 2 times: cut-off {r2['cutoff'] * 100:.0f}%, "
        f"catching {r2['tp']} of {N['will_be_diagnosed']}. At 5 times: {r5['cutoff'] * 100:.0f}%, catching {r5['tp']}. At 10 times: {r10['cutoff'] * 100:.0f}%, catching {r10['tp']}. "
        f"I chose 5 times as the default and say so; the page lets a reader change it.",
    ),
    dict(
        id="s9",
        visual="s9",
        headline="It serves some women less well, and we say so",
        body="Half of the women 45 and over have diabetes, so any shared cut-off flags most of them, and the model separates them less well.",
        solid="likely",
        notes=f"AUC is {ab[0]['auc']:.2f} for women 21 to 29, {ab[1]['auc']:.2f} for 30 to 44 and {ab[2]['auc']:.2f} for 45 and over. In the two older bands about half have diabetes ({ab[1]['prev']}% and {ab[2]['prev']}%), "
        f"against {ab[0]['prev']}% under 30, so a shared cut-off flags most of them. Women under 30 were losing out under my first cut-off; choosing it from costs fixed that. "
        f"Only 133 women are 45 and over, so this is likely rather than certain.",
    ),
    dict(
        id="s10",
        visual="s10",
        headline='It also says how sure it is, including "too uncertain to call"',
        body=f"Every risk comes with a range, typically {N['width_med']} points wide. A separate rule can decline to call about a third of women.",
        solid="firm",
        notes=f"The model was fitted on only {N['n']} women, so every risk could move: a typical range is {N['width_med']} points ({N['width_p10']} for the most certain tenth of women, {N['width_p90']} for the least). "
        f"The example woman's range is {w['lo_pct']}% to {w['hi_pct']}%. A second rule sorts women into confident no ({N['zone_no']}%), too uncertain ({N['zone_unsure']}%) and confident yes ({N['zone_yes']}%). "
        f"The ranges held the true risk {N['coverage']}% of the time in a simulation, so they are slightly too narrow.",
    ),
    dict(
        id="s11",
        visual="s11",
        headline="On women outside the data, the ranking holds but the percentages do not",
        body=f"The finished model, unchanged, on {N['out_n']} US women: it still ranks them well, but its risks ran over {int(N['out_times'])} times too high. The page now warns about unusual inputs.",
        solid="likely for the ranking (few cases); firm for the risks",
        notes=f"I ran the frozen model on {N['out_n']} women from a US national survey, aged 21 and over. Only {N['out_cases']} ({N['out_prev']}%) have diabetes, against {N['share']}% of the Pima women. "
        f"The ranking holds: AUC {N['out_auc']:.2f} against {N['pima_auc']:.2f}. The percentages do not: average predicted risk {N['out_pred']}%, actual {N['out_obs']}%, about {N['out_times']:.1f} times too high. "
        f"At the chosen cut-off it would flag {N['out_flagged']}% of these women ({N['pima_flagged']}% on the Pima women). With {N['out_cases']} cases the ranking evidence is weak; the miscalibration is not.",
    ),
    dict(
        id="s12",
        visual=None,
        headline="The verdict: a good ranking tool for this population, not a medical tool",
        columns=[
            (
                "Trust it for",
                [
                    "Ranking women from more to less likely to be diagnosed, within a population like the Pima women.",
                    "Showing how sure it is, and when it is too uncertain to call.",
                ],
            ),
            (
                "Do not trust it for",
                [
                    f"Quoting a woman her risk outside this population: it ran over {int(N['out_times'])} times too high on US women.",
                    "Diagnosis. It is not a medical tool.",
                ],
            ),
            (
                "What would change that",
                [
                    "Outcomes from another population, checked the same way.",
                    "Men, children and present-day patients are not covered.",
                ],
            ),
        ],
        body="",
        solid=None,
        notes="Good at ranking within this kind of population and honest about its range. It was never validated on other groups and it is not a diagnosis. "
        "The next step would be outcomes from another population, checked the same way. The whole project, including every test and the reasons for each decision, is on the project page.",
    ),
]

APPENDIX = [
    dict(
        id="a1",
        visual="a1",
        headline="Why the model gave her this number: glucose first, then weight and age",
        body="Scrambling glucose costs the most score. A second method and a boosted-tree model rank the inputs in the same order.",
        solid="firm",
        notes="Permutation importance: scramble one measurement and see how much the score falls. FINDINGS section 11 has the SHAP check and the BMI plateau.",
    ),
    dict(
        id="a2",
        visual="a2",
        headline="Nothing is hiding in the data: no clusters, and odd records change nothing",
        body=f"The maps show one continuous cloud. Removing the {M['m9']['n_removed']} most unusual women changed the score by less than 0.001.",
        solid="firm",
        notes="Milestone 9. The best clustering is barely above chance and does not hold steady; extra inputs from the maps do not help the model.",
    ),
    dict(
        id="a3",
        visual=None,
        headline="What did not work",
        bullets=[
            f"Rebalancing the groups (class weights, SMOTE): AUC {reb['Class weights']['auc']:.3f} and {reb['SMOTE']['auc']:.3f}, against {reb['Published model']['auc']:.3f} without.",
            f"Interaction between age and glucose: AUC {inter:.3f}, no better than straight lines.",
            f"Tuned rivals: nine models between {N['rival_lo']:.2f} and {N['rival_hi']:.2f}, none clearly above the published one.",
            "Separate cut-offs by age band: one cost-based cut-off did as well or better.",
            "Filling the missing insulin and skinfold readings: seven ways, no gain.",
        ],
        body="",
        solid=None,
        notes="From FINDINGS, 'What didn't work'. Each of these was tested on the same 50 splits.",
    ),
    dict(
        id="a4",
        visual=None,
        headline="How it is built to be checked",
        bullets=[
            "Every preparation step lives in a pipeline, so test women never leak into training.",
            "Every score comes from the same 50 splits (5 parts, repeated 10 times), on women the model had not seen.",
            "Automatic tests, including one that checks the web page's maths equals scikit-learn's.",
            "GitHub Actions runs the tests and builds the page on every push.",
            "MLflow records each evaluation run; a model card states what the model is for and where it breaks.",
            "A disaster-recovery runbook rebuilds the whole project from nothing.",
        ],
        body="",
        solid=None,
        notes="Milestones 10 and the recovery runbook. Everything is in the project repository.",
    ),
    dict(
        id="a5",
        visual=None,
        headline="Words used in this talk",
        glossary=[
            (
                "AUC",
                "How well the model ranks people: the chance it gives a woman who developed diabetes a higher risk than one who did not. 0.5 is a coin flip.",
            ),
            (
                "Cut-off",
                "The risk at which someone is flagged for a test. A judgment about costs, not something the data decides.",
            ),
            ("False alarm", "A healthy woman flagged for a test she did not need."),
            (
                "Calibration",
                "Whether the risks mean what they say: a model that says 30% should be right about 30 times in 100.",
            ),
            (
                "Cross-validation",
                "Training on most of the women and testing on the rest, rotating so everyone is tested once. Here repeated 10 times.",
            ),
            (
                "NHANES",
                "A US national health survey run by the CDC; the outside group the finished model was tested on.",
            ),
        ],
        body="",
        solid=None,
        notes="The full glossary is on the project page.",
    ),
]

ALL = SLIDES + APPENDIX
