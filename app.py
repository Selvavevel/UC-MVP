"""
HomeCare Next-Step Companion — Deployable AI-Native MVP (Part 5)
----------------------------------------------------------------
Run locally or deploy to Streamlit Community Cloud / Hugging Face Spaces in <2 mins:
    pip install streamlit
    streamlit run app.py

Strict Guardrails Enforced:
- Works ONLY from customer-provided inputs + general public maintenance intervals.
- Does NOT book services, message Urban Company or professionals, access accounts, or scrape UC.
- Explicitly recommends 'HOLD OFF / NO SERVICE NEEDED YET' when within safe upkeep windows.
"""

import streamlit as st

st.set_page_config(page_title="HomeCare Next-Step Companion", page_icon="🏠", layout="centered")

st.title("🏠 HomeCare Next-Step Companion")
st.caption("Post-Service Upkeep Timing & Scope Planner · Planning Aid Only (Does not book, quote live prices, or access accounts)")

with st.expander("How this assistant works & privacy boundaries", expanded=False):
    st.markdown("""
    - **Customer-Side Planning Aid:** Helps you decide whether a household task needs attention now or can safely wait, and prepares a clear scope checklist before you open the Urban Company app.
    - **Zero Account Access / Zero Booking:** Does not read your account, scrape listings, message professionals, or place orders.
    """)

MAINTENANCE_BENCHMARKS = {
    "AC Service / Wet Jet Wash": {"min_weeks": 12, "ideal_weeks": 16, "tips": "Clean indoor mesh filters every 3–4 weeks yourself; schedule professional coil/drain wash every 3–4 months or before peak summer/monsoon."},
    "Bathroom / Kitchen Deep Cleaning": {"min_weeks": 8, "ideal_weeks": 12, "tips": "Daily squeegee + weekly descaling extends professional deep-clean intervals to 8–12 weeks."},
    "Full Home Deep Cleaning": {"min_weeks": 16, "ideal_weeks": 24, "tips": "Typically needed every 4–6 months or ahead of major festivals/guest stays."},
    "Plumbing / Electrical Minor Fix": {"min_weeks": 24, "ideal_weeks": 52, "tips": "No routine repeat needed unless new leaks, water-heater scaling before winter, or earthing checks arise."},
    "Salon / Grooming at Home": {"min_weeks": 3, "ideal_weeks": 5, "tips": "Typical personal care cycle is 3–5 weeks depending on preference and upcoming events."},
    "Sofa / Carpet / Mattress Cleaning": {"min_weeks": 16, "ideal_weeks": 24, "tips": "Recommended every 4–6 months, or earlier only for accidental spills/allergies."}
}

def tool_hold_off_evaluator(service: str, weeks_ago: int, has_active_issue: bool) -> dict:
    bench = MAINTENANCE_BENCHMARKS[service]
    if not has_active_issue and weeks_ago < bench["min_weeks"]:
        wait_weeks = bench["min_weeks"] - weeks_ago
        return {
            "tool_selected": "HoldOff_NoAction_Evaluator",
            "verdict": "HOLD OFF · NO SERVICE NEEDED YET",
            "summary": f"Your {service} was done {weeks_ago} week(s) ago. Standard upkeep window is {bench['min_weeks']}–{bench['ideal_weeks']} weeks—re-check in ~{wait_weeks} week(s).",
            "diy_tip": bench["tips"]
        }
    return None

def tool_timing_and_scope_planner(service: str, weeks_ago: int, home_type: str, city: str, upcoming_need: str) -> dict:
    bench = MAINTENANCE_BENCHMARKS[service]
    checklist = []
    need_lower = upcoming_need.lower()

    if "ac" in need_lower or "cooling" in need_lower or ("ac" in service.lower() and weeks_ago >= bench["min_weeks"]):
        checklist.append("Indoor/outdoor coil jet wash + drain tray flush (check if gas pressure check is needed only if cooling dropped)")
    if "kitchen" in need_lower or "chimney" in need_lower or "grease" in need_lower:
        checklist.append("Kitchen degreasing scope: chimney baffle filter + hob burners + backsplash tiles + cabinet exteriors")
    if "bath" in need_lower or "hard water" in need_lower or "stain" in need_lower:
        checklist.append("Bathroom deep clean scope: hard-water descaling on glass/faucets + tile grout scrub + exhaust fan dust wipe")
    if "plumb" in need_lower or "leak" in need_lower or "tap" in need_lower or "geyser" in need_lower:
        checklist.append("Plumbing scope note: specify exact fixture count (taps/flush/geyser valve) & note whether spare washers/cartridges may be billed separately on inspection")
    if "guest" in need_lower or "festival" in need_lower or "sofa" in need_lower:
        checklist.append("Guest-ready scope: living room sofa shampoo (allow 4–5 hrs drying time) + high-touch surface sanitization")
    if not checklist:
        checklist.append(f"Standard {service} checkup: inspect wear points, confirm base package inclusions vs. spare-part add-ons before start")

    return {
        "tool_selected": "Maintenance_Timing_&_Scope_Builder",
        "verdict": "ACT NOW · READY FOR STRUCTURED BOOKING",
        "summary": f"Based on your {home_type} in {city} ({weeks_ago} weeks since last {service}) and your stated need, it is a good time to act.",
        "diy_tip": bench["tips"],
        "checklist": checklist
    }

st.subheader("1. Tell us about your recent service & current home need")
col1, col2 = st.columns(2)
with col1:
    last_service = st.selectbox("Last completed core service", list(MAINTENANCE_BENCHMARKS.keys()))
    weeks_since = st.slider("Weeks since that booking", min_value=1, max_value=36, value=6)
with col2:
    home_type = st.selectbox("Home setup", ["Apartment / Gated Society (1–2 BHK)", "Apartment / Gated Society (3+ BHK)", "Independent House / Villa"])
    city = st.text_input("City (for seasonal context)", value="Bengaluru")

upcoming_need = st.text_area(
    "Any active issue, upcoming event, or next household task? (Leave blank to just check if your last service needs follow-up)",
    placeholder="e.g., Hosting family in 2 weeks and kitchen chimney feels greasy, or leave blank..."
)

if st.button("Generate Honest Next-Step Plan", type="primary"):
    has_issue = len(upcoming_need.strip()) > 0
    hold_res = tool_hold_off_evaluator(last_service, weeks_since, has_issue)

    st.divider()
    if hold_res:
        st.success(f"**Verdict:** {hold_res['verdict']}")
        st.write(hold_res["summary"])
        st.info(f"**Care Tip Until Then:** {hold_res['diy_tip']}")
        st.caption(f"Agent Tool Executed: `{hold_res['tool_selected']}` · Zero unnecessary service nudged.")
    else:
        plan_res = tool_timing_and_scope_planner(last_service, weeks_since, home_type, city, upcoming_need)
        st.info(f"**Verdict:** {plan_res['verdict']}")
        st.write(plan_res["summary"])
        st.markdown("### Copy-Ready Scope Checklist (Use When Booking in App)")
        for idx, item in enumerate(plan_res["checklist"], 1):
            st.markdown(f"{idx}. {item}")
        st.warning("**Scope Boundary Reminder:** Check base package inclusions in the Urban Company app before checkout; spare parts or extra fixtures are quoted on inspection.")
        st.caption(f"Agent Tool Executed: `{plan_res['tool_selected']}`")
