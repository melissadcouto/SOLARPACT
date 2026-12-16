
import streamlit as st
import plotly.express as px
import pandas as pd
import calendar

def show_chart(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=12,r=12,t=55,b=12), font=dict(color="#244536"), title_font_size=17)
    fig.update_yaxes(gridcolor="#dce5dc")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})



def format_value(value, suffix=""):

    if value is None:
        return "N/A"

    if suffix.strip() == "INR":
        whole, fraction = f"{abs(value):.2f}".split(".")
        tail, head = whole[-3:], whole[:-3]
        while head:
            tail = head[-2:] + "," + tail
            head = head[:-2]
        return ("-" if value < 0 else "") + "₹" + tail + "." + fraction

    return f"{value:,.2f}{suffix}"


def render_solar(solar):

    st.header("Solar Energy Generation")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Annual Generation",
        format_value(
            solar["annual_generation_kwh"],
            " kWh"
        )
    )

    c2.metric(
        "Average Monthly Generation",
        format_value(
            solar["average_monthly_generation_kwh"],
            " kWh"
        )
    )

    c3.metric(
        "Annual Specific Yield",
        format_value(
            solar["annual_yield_kwh_per_kw"],
            " kWh/kW"
        )
    )

    monthly = solar["monthly_generation"].copy()
    monthly["Month"] = monthly["month"].map(lambda m: calendar.month_abbr[int(m)])

    fig = px.bar(
        monthly,
        x="Month",
        y="generation_kwh",
        labels={"generation_kwh": "Solar generation (kWh)"},
        title="Monthly Solar Generation",
        color_discrete_sequence=["#EAB308"]
    )

    show_chart(fig)


def render_finance(finance):

    st.header("Financial Feasibility")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Gross Installation Cost",
        format_value(finance["gross_cost_inr"], " INR")
    )

    c2.metric(
        "Net Investment",
        format_value(finance["net_cost_inr"], " INR")
    )

    c3.metric(
        "Payback Period",
        format_value(finance["payback_years"], " years")
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Annual Net Savings",
        format_value(
            finance["annual_net_savings_inr"],
            " INR"
        )
    )

    c5.metric(
        "Monthly Net Savings",
        format_value(
            finance["monthly_net_savings_inr"],
            " INR"
        )
    )

    c6.metric(
        "Annual Maintenance",
        format_value(
            finance["annual_maintenance_inr"],
            " INR"
        )
    )

    cash = pd.DataFrame({"Year": list(range(11)), "Cumulative net cash (INR)": [i * finance["annual_net_savings_inr"] - finance["net_cost_inr"] for i in range(11)]})
    fig = px.line(cash, x="Year", y="Cumulative net cash (INR)", markers=True, title="Illustrative 10-year cash recovery", color_discrete_sequence=["#28704D"])
    fig.add_hline(y=0, line_dash="dash", line_color="#A07825")
    show_chart(fig)
    st.caption("Constant annual savings; no discounting, escalation or degradation.")
    st.caption(
        "Financial estimates depend on tariff, costs, "
        "credit utilization and verified subsidy eligibility."
    )


def render_impact(impact):

    st.header("Environmental Impact")

    c1, c2 = st.columns(2)

    c1.metric(
        "Annual CO₂ Avoided",
        format_value(
            impact["annual_co2_avoided_kg"],
            " kg"
        )
    )

    c2.metric(
        "Annual CO₂ Avoided",
        format_value(
            impact["annual_co2_avoided_tonnes"],
            " tonnes"
        )
    )

    st.caption(
        "Estimated emissions avoided under the model's "
        "grid displacement assumptions."
    )


def render_fairshare(fairshare):

    st.header("FairShare Energy Allocation")

    if fairshare.empty:
        st.info("No household data available.")
        return

    st.caption("Smart FairShare blends equal access with demand-based allocation. Allocated energy is not necessarily fully usable.")
    a, b, c = st.columns(3)
    a.metric("Households served", int((fairshare["utilized_kwh"] > 0).sum()))
    b.metric("Monthly energy utilized", format_value(fairshare["utilized_kwh"].sum(), " kWh"))
    c.metric("Monthly household bill savings", format_value(fairshare["monthly_savings_inr"].sum(), " INR"))
    allocated = fairshare["allocated_kwh"].sum()
    utilized = fairshare["utilized_kwh"].sum()
    demand = fairshare["monthly_consumption_kwh"].sum()
    a, b = st.columns(2)
    a.metric("Allocation utilization", format_value(100 * utilized / allocated if allocated else 0, "%"))
    b.metric("Community demand covered", format_value(100 * utilized / demand if demand else 0, "%"))
    st.caption("Bill savings exclude system maintenance. Equal access and demand weighting are adjustable in the sidebar.")
    coverage = px.bar(fairshare, x="household_id", y="demand_coverage_pct", title="Electricity demand covered by solar", labels={"household_id":"Household","demand_coverage_pct":"Demand covered (%)"}, color_discrete_sequence=["#28704D"])
    coverage.update_yaxes(range=[0,100])
    show_chart(coverage)
    with st.expander("Household allocation details"):
        st.dataframe(fairshare, hide_index=True, width="stretch")

    fig = px.bar(
        fairshare,
        x="household_id",
        y="allocated_kwh",
        color_discrete_sequence=["#28704D"],
        labels={"household_id":"Household","allocated_kwh":"Allocated energy (kWh)"},
        title="Energy Allocation by Household"
    )

    show_chart(fig)

    fig = px.bar(
        fairshare,
        x="household_id",
        y="monthly_savings_inr",
        title="Monthly Household Savings",
        color_discrete_sequence=["#22C55E"]
    )

    show_chart(fig)


def render_community(community):

    st.header("Shared vs Individual Solar")

    st.metric(
        "Participating Households",
        community["household_count"]
    )

    c1, c2 = st.columns(2)

    for column, key, title in [
        (c1, "shared", "Shared Solar"),
        (c2, "individual", "Individual Solar")
    ]:

        with column:

            st.subheader(title)

            data = community.get(key)

            if data is None:
                st.info("Comparison unavailable.")
                continue

            st.metric("Capacity per household", format_value(data["capacity_per_household_kw"], " kWp"))
            st.metric("Cost per equivalent kWp", format_value(data["cost_per_equivalent_kw_inr"], " INR"))
            st.metric(
                "Investment per Household",
                format_value(
                    data["investment_per_household_inr"],
                    " INR"
                )
            )

            st.metric(
                "Monthly Net Savings",
                format_value(
                    data["monthly_net_savings_per_household_inr"],
                    " INR"
                )
            )

            st.metric(
                "Payback Period",
                format_value(
                    data["payback_years"],
                    " years"
                )
            )

    st.caption("Upfront costs may reflect different capacities per household; compare cost per equivalent kWp for a capacity-normalized view.")
    st.metric(
        "Upfront Investment Reduction",
        format_value(
            community.get("upfront_reduction_pct"),
            "%"
        )
    )


def render_optimization(optimization):

    st.header("Solar Budget Optimizer")

    c1, c2, c3 = st.columns(3)

    for column, key, title in [
        (c1, "budget_first", "Budget First"),
        (c2, "savings_first", "Savings First"),
        (c3, "climate_first", "Climate First")
    ]:

        with column, st.container(border=True):

            st.subheader(title)
            st.caption({"budget_first":"Lowest cost meeting your energy target.", "savings_first":"Highest modeled net benefit over your planning horizon.", "climate_first":"Maximum feasible clean energy generation."}[key])

            candidate = optimization.get(key)

            if candidate is None:
                st.info("No feasible option.")
            else:
                st.metric("System capacity", format_value(candidate["capacity_kw"], " kWp"))
                for label, field, unit in [
                    ("Upfront investment", "investment_inr", " INR"),
                    ("Annual generation", "annual_generation_kwh", " kWh"),
                    ("Annual net savings", "annual_net_savings_inr", " INR"),
                    ("Horizon net benefit", "horizon_net_benefit_inr", " INR"),
                    ("Simple payback", "payback_years", " years"),
                ]:
                    st.markdown(f"**{label}**  \\n{format_value(candidate[field], unit)}")

    savings = optimization.get("savings_first")
    climate = optimization.get("climate_first")
    if savings is not None and climate is not None and savings["capacity_kw"] == climate["capacity_kw"]:
        st.info("Savings First and Climate First coincide: the maximum feasible capacity also maximizes modeled net benefit under these assumptions.")
    st.caption("Optimizer comparisons use pooled demand before household allocation constraints and exclude subsidies.")

    candidates = optimization.get("candidates")

    if candidates is not None and len(candidates) > 0:

        with st.expander("All Feasible Options"):

            st.dataframe(
                candidates,
                width="stretch"
            )

    for warning in optimization.get("warnings", []):
        st.warning(warning)


def render_extended_results(results):

    sections = {
        "solar": render_solar,
        "finance": render_finance,
        "impact": render_impact,
        "fairshare": render_fairshare,
        "community": render_community,
        "optimization": render_optimization
    }

    for key, renderer in sections.items():

        if key in results and results[key] is not None:

            st.divider()

            renderer(results[key])
