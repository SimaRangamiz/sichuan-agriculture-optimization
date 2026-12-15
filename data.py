"""Source data transcribed from Fan (2025), Tables 1-3 and Section 3."""
CROPS = ["Grains", "Tubers", "Beans"]

# Table 2: unit output (tons per km^2)
YIELD_TON_PER_KM2 = [314.5, 418.7, 231.1]

# Table 2: minimum demand (tons).
# The paper reports 16053.36, 2833.62 and 610.08 thousand tons;
# converted to tons for consistency with yield * area.
DEMAND_TON = [16_053_360, 2_833_620, 610_080]

# Table 2 / Section 3: resource parameters
PESTICIDE_COST_YUAN_PER_TON = 40_800
PESTICIDE_USAGE_TON_PER_KM2 = 0.5961
PESTICIDE_AMOUNT_TON = 56_880
PESTICIDE_BUDGET_YUAN = (
    PESTICIDE_COST_YUAN_PER_TON * PESTICIDE_AMOUNT_TON
)

FERTILIZER_COST_YUAN_PER_TON = 2_628
FERTILIZER_USAGE_TON_PER_KM2 = 24.9832
FERTILIZER_AMOUNT_TON = 2_383_900
FERTILIZER_BUDGET_YUAN = (
    FERTILIZER_COST_YUAN_PER_TON * FERTILIZER_AMOUNT_TON
)

# Table 2: total sown area for the three food-crop groups (km^2)
TOTAL_SOWN_AREA_KM2 = 62_934

SOURCE = (
    "Kaiquan Fan (2025), Agriculture Optimization Based on Linear "
    "Programming and Python Algorithm: Take Sichuan Province as an Example, "
    "EMITI 2025, pp. 157-161, Tables 1-4 and Sections 2-3. "
    "https://doi.org/10.5220/001432400004718"
)