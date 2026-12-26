"""Full-study findings displayed above the dashboard filters."""
from src.analysis import FX, INR, N50, N500, USD, returns


def correlation_card(pair, value, frequency, count, badge, description, highlight=False):
    tone = "negative" if value < 0 else "positive" if value > 0 else "neutral"
    # Draw each bar from zero on the same fixed scale of -1 to +1.
    width = 50 * min(abs(value), 1)
    return f"""
    <article class="link-card {tone}{' lead' if highlight else ''}">
        <div class="link-heading"><span>{pair}</span><span class="link-badge">{badge}</span></div>
        <div class="link-stat"><strong>{value:+.4f}</strong><span>{frequency} · {count:,} returns</span></div>
        <div class="link-scale" aria-hidden="true"><span style="width:{width:.3f}%"></span></div>
        <div class="link-description">{description}</div>
    </article>"""


def overview_html(prices, daily, risk):
    monthly = returns(prices, "Monthly")
    daily_links = daily[[FX, USD, INR]].corrwith(daily[N50])
    index_link = monthly[N50].corr(monthly[N500])
    magnitude = daily_links.abs()
    leaders = magnitude[magnitude == magnitude.max()].index
    if list(leaders) == [FX]:
        title = "The rupee had a stronger daily link to the Nifty 50 than crude oil did."
    else:
        title = "How closely did the Nifty 50 move with the rupee and crude oil?"

    fx_direction = "fall" if daily_links[FX] < 0 else "rise"
    oil_direction = "opposite directions" if daily_links[USD] < 0 else "the same direction"
    comparison = "weaker" if magnitude[INR] < magnitude[USD] else "stronger"
    descriptions = {
        FX: f"When the rupee weakened, the Nifty 50 tended to {fx_direction} on the same day.",
        USD: f"Brent in dollars and the index tended to move in {oil_direction}."
             if magnitude[USD] >= 0.1 else "Daily changes in dollar-priced oil had little linear connection to the index.",
        INR: f"The link was {comparison} for oil priced in rupees than for oil priced in dollars.",
    }
    cards = []
    for driver, value in daily_links.items():
        lead = driver in leaders
        cards.append(correlation_card(
            f"{driver} ↔ {N50}", value, "Daily", len(daily),
            "Top daily" if lead else "Context", descriptions[driver], lead,
        ))
    cards.append(correlation_card(
        f"{N50} ↔ {N500}", index_link, "Monthly", len(monthly), "Index pair",
        "The two indices share many stocks. Their monthly returns moved closely together."
        if index_link >= 0.9 else "The two indices share many stocks. This comparison uses completed months.",
    ))
    return f"""
    <section class="study-overview" aria-label="Full study overview">
        <div class="study-label">
            <span>India &nbsp; / &nbsp; Investment committee</span>
            <span>{prices.index[0]:%d %b %Y} – {prices.index[-1]:%d %b %Y}</span>
        </div>
        <h1>{risk['Risk %']:.1f}% vs {risk['Other %']:.1f}% - large Nifty 50 losses were more common after sharp rupee declines</h1>
        <div class="study-intro">When USD/INR rose at least 0.5%, the Nifty 50 fell at least 1% in the next
            matched interval in <b>{int(risk['Losses'])} of {int(risk['Signals'])}</b> cases.
            On other dates that happened in <b>{int(risk['Other losses'])} of {int(risk['Other']):,}</b> cases.
            This full-sample comparison uses the Fed’s New York rate. The gap is smaller with Indian
            reference rates on shared sessions and the Indian interval includes zero.</div>
        <div class="study-intro"><b>{title}</b> The first three cards show signed correlations. The largest absolute value is highlighted.</div>
        <div class="link-grid">{''.join(cards)}</div>
        <div class="study-risk"><strong>Next matched interval</strong>
            The gap was <b>{risk['Gap pp']:.1f} percentage points</b>.
            Some matched intervals span multiple trading sessions. See Committee review for the single-session check.</div>
    </section>"""
