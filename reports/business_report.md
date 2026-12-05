# Customer Churn: Business Report

## Summary

- **30.2% of our customers churned**: `18,127` out of `60,000`.
- Churn is most strongly linked to **how the customer is tied to us** (month-to-month contracts churn 9 times more than two-year contracts) and **how new they are** (more than half of first-year customers leave).
- The customers who left **more often had warning signs**: a drop in their usage, more support calls and more late payments.
- I built a model that gives every customer a **churn probability**. On customers the model never saw, it catches **3 out of 4 churners**, while the default logistic regression I started with caught fewer than 1 in 3.
- **3,188 current customers are at High risk** right now. They are listed in the dashboard so the retention team can contact them.

## The problem

The company is losing customers but doesn't know who is most likely to leave or why. The goal of this project was to:
1. find which customer characteristics are linked to churn
2. predict which current customers are most likely to leave, so the company can act before they do

The numbers in sections 1 and 3 below are for all `60,000` customers. The model results in section 2 are measured on `9,000` test customers that the model never saw during training (except the risk level chart, which uses all customers).

## 1. What is linked to churn

### The contract type is the strongest factor

![Churn rate by contract type](figures/churn_by_contract.png)

- Month-to-month customers churn **45.9%**, compared with **15.9%** for one-year and only **5.1%** for two-year contracts.
- Month-to-month is also the most common contract (`54.8%` of customers), so this is where most of the churn comes from: `15,109` of the `18,127` churners (`83%`).

### New customers churn the most

![Churn rate by tenure year](figures/churn_by_tenure_year.png)

- **52.1%** of the customers in their first year churned. The churn rate then goes down every year, to **3.8%** after 5 years (60 to 72 months).
- The first year is the riskiest time in the customer relationship.

### Warning signs

| Sign | Churn rate |
|---|---|
| Usage dropped in the last 3 months | **35.2%** (vs 25.3% when it didn't drop) |
| Support calls in the last 6 months | from **21.0%** with no calls to **50.0%** with 4 calls (and higher with 5 or more, but few customers make that many) |
| Late payments in the last 12 months | from **27.9%** with none to **41.3%** with 4 |

### Other factors

- **Plan:** Premium customers churn the most (**39.8%**) and Basic customers the least (**24.7%**). Inside each plan, the customers who left paid about the same as the ones who stayed, so the price alone doesn't explain it.
- **Promotions:** customers with a promo churn less (**25.9%** vs **32.5%**). This is a link, not a proof that the promo keeps them (see the recommendations).
- **Age:** older customers churn a little less (**32.9%** up to 30 years old vs **26.5%** over 60).
- **No effect:** gender, region (every region is between 29.7% and 30.7%), having a partner and having dependents make almost no difference.

## 2. The churn model

The model looks at a customer's details and gives a **churn probability** between 0% and 100%. If it's **35% or more**, the customer is flagged as likely to churn. I chose 35% instead of the usual 50% because it gave the highest F1 score, a score that balances catching churners and raising false alarms.

### How well it works

On `9,000` test customers that the model never saw:
- `2,719` customers actually churned, and the model caught **`2,047` of them (75%)**. The 2 simple models I started with (the benchmark) caught only `780` (logistic regression) and `1,318` (decision tree).
- The price of catching more churners is **false alarms**: about half of the customers the model flags (`1,951` out of `3,998`) would have stayed anyway.
- If a retention offer costs less than losing a customer, these extra false alarms are worth it. The data doesn't include these costs, so the 35% cutoff should be reviewed once they are known.

I compared a logistic regression and a decision tree, and the logistic regression was slightly better. I also tried a few stronger, more complex models, and none of them did clearly better, so I kept the simple model, which is also easy to explain.

### Risk levels

Each customer also gets a risk level: **Low** (below 35%), **Medium** (35% to 60%) and **High** (60% or more).

![Actual churn rate by risk level](figures/churn_by_risk_level.png)

The risk levels match reality well: **66.9%** of the High-risk customers actually churned, compared with **12.7%** of the Low-risk ones. This chart uses all `60,000` customers, including the ones the model learned from, so it's a bit optimistic.

## 3. Who to contact now

- **3,188 current customers are at High risk** (they haven't left yet). Almost all of them (`3,170`) have a month-to-month contract. Together they pay about **996,000 per month** in monthly charges.
- Another **9,557 current customers are at Medium risk**.
- The **dashboard** lists the High-risk customers, sorted from the highest risk, and can be filtered by region and contract type. The **Gradio app** can check the risk of any single customer.

## 4. Recommendations

1. **Focus on the first year.** Most churn happens early, so invest in a better welcome for new customers, for example a check-in call in the first months and a first-year offer.
2. **Move customers to longer contracts.** Offer month-to-month customers a discount or a benefit to switch to a one or two year contract.
3. **Act on the warning signs.** When a customer's usage drops, or they make several support calls or pay late, contact them before they leave.
4. **Test the promotions before using them widely.** Customers with a promo churn less, but this doesn't prove the promo keeps them. Give a promo to a group of high-risk customers and compare their churn with a similar group without it.
5. **Use the high-risk list every month.** Start with the High-risk customers in the dashboard, then the Medium-risk ones.
6. **Collect more information.** A more complex model alone is unlikely to help much, as the ones I tried didn't do clearly better. Customer satisfaction, the reasons for complaints, competitor offers, contract end dates and the date each customer left would help predict churn better and show how churn changes over time.

## 5. Limitations

- **No dates:** the data has no dates, so the "trend" is shown over the customer's tenure, not over calendar time.
- **Unknown costs:** the cost of a retention offer and of losing a customer are not in the data, so the 35% cutoff was chosen to balance catching churners and false alarms, not to save the most money.
- **Links, not causes:** the factors above are linked to churn, but that doesn't prove they cause it. Testing actions (like the promo test) is the way to know what works.
- **Scores of known customers:** the model learned from part of these customers, so their scores are slightly optimistic. The honest performance is the test result in section 2.
