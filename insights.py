def build_insights(k):
    findings, actions = [], []
    months = k["monthly_trend"]
    countries = k["top_countries"]
    total = k["summary"][0]["total_revenue"]
    rate = k["repeat_rate"][0]["repeat_rate_pct"]

    top = countries[0]
    findings.append(f"{top['country']} brings in {top['share_pct']}% of revenue.")
    if top["share_pct"] > 60 and len(countries) > 1:
        names = ", ".join(c["country"] for c in countries[1:4])
        actions.append(f"Reduce dependence on {top['country']} by testing campaigns in {names}.")

    # Leave out an incomplete last month
    if len(months) > 1 and months[-1]["growth_pct"] is None:
        months = months[:-1]

    if len(months) >= 6:
        recent = sum(m["revenue"] for m in months[-3:]) / 3
        earlier = sum(m["revenue"] for m in months[:-3]) / (len(months) - 3)
        change = 100 * (recent - earlier) / earlier
        word = "higher" if change >= 0 else "lower"
        findings.append(f"Average monthly revenue from {months[-3]['month']} to "
                        f"{months[-1]['month']} was {abs(change):.0f}% {word} than in earlier months.")
        if change > 20:
            actions.append("Plan stock and marketing ahead of this peak period.")

    if rate is not None:
        findings.append(f"{rate}% of identified customers ordered more than once.")
        actions.append(f"Send follow-up offers to the {100 - rate:.1f}% who ordered only once.")

    share = 100 * sum(p["revenue"] for p in k["top_products"]) / total
    findings.append(f"The top {len(k['top_products'])} products make up {share:.1f}% of revenue.")

    return {"findings": findings, "recommendations": actions}