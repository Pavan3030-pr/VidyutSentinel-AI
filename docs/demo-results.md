# What the demo verifies

[Open the planner](https://vidyutsentinel.vercel.app/planner.html) · [Recalculation](../backend/audit_demo.py) · [Browser checks](../backend/browser_test.py)

The question for a supervisor is which units deserve a visit within a fixed budget. The following results use generated data only. The test fleet has no confirmed future failure labels, so these are checks of the software and ranking arithmetic. They cannot establish predictive accuracy, avoided outages or savings.

## Recalculated results

The fixture uses seed 42 and 1,151 generated transformers. The first 329 are candidates. The independent check reconstructs loading ratios and peer medians, fits the same 128-tree Isolation Forest with scikit-learn, calculates tie-aware percentiles by counting comparisons and rebuilds the bounded adjustment. It imports no application scoring functions. It checks the returned values within 0.000000001 and requires every candidate in the expected order. This verifies the implementation against the specified formula, not the choice of model.

All 329 positions matched. 300 candidates had readings and 29 entered data review. Of the 300 scored units, 46 exceeded their rating. The top unit, DEMO-0276, had peak demand at 185% of rating, a base score of 62.57 and a 5.60 adjustment, giving 68.17 priority points.

| Slots | Selected | Above rating | Also in base list | Unfilled | Workdays |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 | 0 | 1 |
| 5 | 5 | 5 | 5 | 0 | 1 |
| 10 | 10 | 10 | 9 | 0 | 1 |
| 15 | 15 | 15 | 15 | 0 | 2 |
| 20 | 20 | 20 | 18 | 0 | 2 |
| 50 | 50 | 46 | 50 | 0 | 5 |
| 329 | 300 | 46 | 300 | 29 | 30 |

Workdays assume two crews and five equal-length visits per crew each day. The base list uses engineering scores alone. At 20 slots, two units enter and two leave. Eight selected units change position, including the two new picks. Differences show the model's influence, not an improvement in failure detection.

## Walk through the decision

1. Open **Compare rankings** at the default 20 slots. Select DEMO-0134 to inspect why it moved into the plan.
2. Open **Data review**. DEMO-0011 has no reading and takes no slot.
3. Open **Review plan**. Each of the two crews has ten visits over two days. The crew selector filters the preview. CSV and print include both crews.
4. Open **Pilot economics**. At ₹600 per visit a 20-unit round costs ₹12,000. Twelve rounds plus ₹48,000 support cost ₹192,000 per year. At the illustrative one prevented event per 100 visits and ₹80,000 per event, gross annual benefit also equals ₹192,000. There is no annual surplus to recover the ₹150,000 setup cost. The three-year NPV is therefore **−₹150,000**. Undiscounted break-even needs at least **1.27 events per 100 visits** at two-decimal precision.

## Reproduce

Start both services as described in the [README](../README.md). From the project root run the following in the Python environment with the ML requirements and Playwright installed. Set CHROME to a Chromium executable if needed.

```sh
python backend/audit_demo.py
python backend/smoke.py
node --test backend/scenario.test.js
python backend/browser_test.py
python backend/capture_demo.py
```

The screenshot script is limited to loopback and checks for synthetic mode. The gallery was captured in Chromium using the local public frontend and Vercel handlers with the hosted synthetic snapshot. The automated browser suite also exercises the Spring service and offline HTML. The schedule regression covers all 329 slot counts across four crew configurations.

## Screens from the application

![Landing page and transformer illustration](screenshots/home.png)

![Ranked inspection queue and evidence panel](screenshots/planner.png)

![Effect of the anomaly adjustment on the top 20](screenshots/comparison.png)

![Missing readings routed to review](screenshots/review.png)

![Crew assignment preview and exports](screenshots/crews.png)

<img src="screenshots/mobile.png" width="360" alt="Mobile planner with a three-crew, fifteen-visit shift">
