"""Domain knowledge documents for the Aquamitra groundwater chatbot.

Provides rich Document objects for the VectorStoreIndex glossary covering:
- Groundwater status categories
- Water quality parameters & standards
- Regional water quality issues in India
- Aquifer types and characteristics
- Well types
- Trend analysis interpretation
"""

from __future__ import annotations

from llama_index.core import Document


def get_all_documents() -> list[Document]:
    """Return all domain knowledge documents for the vector index."""
    return (
        _groundwater_status_docs()
        + _water_quality_docs()
        + _aquifer_docs()
        + _well_docs()
        + _trend_docs()
        + _dataset_docs()
    )


# ---------------------------------------------------------------------------
# 1. Groundwater Status Categories
# ---------------------------------------------------------------------------
def _groundwater_status_docs() -> list[Document]:
    return [
        Document(text=(
            "Groundwater Status Categories used in India's CGWB assessments:\n\n"
            "- 'safe': Groundwater extraction is well within the recharge capacity (Stage of Development < 70%). "
            "The area has sustainable groundwater use with no immediate risk.\n"
            "- 'semi_critical': Groundwater extraction is approaching the recharge limit "
            "(Stage of Development 70-90%). Needs careful monitoring and demand management.\n"
            "- 'critical': Groundwater extraction is 90-100% of recharge (Stage of Development 90-100%). "
            "High risk of depletion. Immediate intervention recommended.\n"
            "- 'over_exploited': Groundwater extraction exceeds recharge (Stage of Development > 100%). "
            "Water table is declining year after year. Urgent conservation action needed.\n"
            "- 'hilly area' / 'Hilly Area': Mountainous/hilly terrain where standard groundwater "
            "assessment methods are not applicable due to topography.\n"
            "- 'salinity': Area affected by saline or brackish groundwater. Water is not suitable "
            "for direct use without desalination treatment.\n\n"
            "Stage of Groundwater Development = (Annual Extraction / Annual Recharge) x 100%.\n"
            "This is the key metric used by CGWB to classify each block's groundwater condition."
        )),
    ]


# ---------------------------------------------------------------------------
# 2. Water Quality Parameters & Standards
# ---------------------------------------------------------------------------
def _water_quality_docs() -> list[Document]:
    return [
        Document(text=(
            "Key Water Quality Parameters for Groundwater:\n\n"
            "1. pH: Measure of acidity/alkalinity. Safe range: 6.5-8.5 (BIS IS 10500).\n"
            "2. Total Dissolved Solids (TDS): Total mineral content. "
            "Desirable: <500 mg/L, Permissible: <2000 mg/L. High TDS makes water taste salty.\n"
            "3. Fluoride (F-): Desirable: <1.0 mg/L, Permissible: <1.5 mg/L (WHO/BIS). "
            "Excess causes dental and skeletal fluorosis.\n"
            "4. Arsenic (As): Safe limit: <0.01 mg/L (WHO), <0.05 mg/L (BIS). "
            "Chronic exposure causes skin lesions, cancer.\n"
            "5. Nitrate (NO3-): Safe limit: <45 mg/L (BIS). Excess causes methemoglobinemia "
            "(blue baby syndrome) in infants.\n"
            "6. Iron (Fe): Desirable: <0.3 mg/L. Excess causes staining, metallic taste, "
            "and promotes bacterial growth.\n"
            "7. Total Hardness: Desirable: <200 mg/L, Permissible: <600 mg/L. "
            "Hard water causes scaling in pipes and appliances.\n"
            "8. Chloride (Cl-): Desirable: <250 mg/L, Permissible: <1000 mg/L. "
            "High chloride indicates salinity or contamination.\n"
            "9. Electrical Conductivity (EC): Indicates total ionic content. "
            "Desirable: <750 µS/cm. Correlates with TDS.\n"
            "10. Biological Oxygen Demand (BOD): Indicates organic pollution. "
            "Safe: <3 mg/L for drinking water sources."
        )),
        Document(text=(
            "Indian Drinking Water Standards (BIS IS 10500:2012):\n\n"
            "| Parameter | Desirable Limit | Permissible Limit |\n"
            "|-----------|----------------|-------------------|\n"
            "| pH | 6.5-8.5 | No relaxation |\n"
            "| TDS | 500 mg/L | 2000 mg/L |\n"
            "| Fluoride | 1.0 mg/L | 1.5 mg/L |\n"
            "| Arsenic | 0.01 mg/L | 0.05 mg/L |\n"
            "| Nitrate | 45 mg/L | No relaxation |\n"
            "| Iron | 0.3 mg/L | No relaxation |\n"
            "| Hardness | 200 mg/L | 600 mg/L |\n"
            "| Chloride | 250 mg/L | 1000 mg/L |\n"
            "| Sulphate | 200 mg/L | 400 mg/L |\n"
            "| Alkalinity | 200 mg/L | 600 mg/L |\n\n"
            "WHO Guidelines (2022) are generally stricter:\n"
            "- Arsenic: 0.01 mg/L (no relaxation)\n"
            "- Fluoride: 1.5 mg/L\n"
            "- Nitrate: 50 mg/L (as NO3)\n"
            "- Lead: 0.01 mg/L\n"
            "These standards define what is safe for human consumption."
        )),
        Document(text=(
            "Known Regional Water Quality Issues in India:\n\n"
            "FLUORIDE CONTAMINATION:\n"
            "- Rajasthan: Severe fluoride problems in Jalore, Nagaur, Barmer, Jodhpur, Pali districts. "
            "Some areas have >10 mg/L fluoride.\n"
            "- Andhra Pradesh/Telangana: Nalgonda, Prakasam, Guntur districts affected.\n"
            "- Gujarat: Mehsana, Sabarkantha districts.\n"
            "- Madhya Pradesh: Dhar, Jhabua, Mandla districts.\n"
            "- Tamil Nadu: Dharmapuri, Vellore districts.\n\n"
            "ARSENIC CONTAMINATION:\n"
            "- West Bengal: Severe arsenic in Murshidabad, Nadia, North 24 Parganas. "
            "Affects millions of people.\n"
            "- Bihar: Bhojpur, Patna, Vaishali, Samastipur districts.\n"
            "- Uttar Pradesh: Ballia, Ghazipur districts.\n"
            "- Assam: Jorhat, Nagaon districts.\n\n"
            "SALINITY:\n"
            "- Coastal areas of Gujarat, Tamil Nadu, Andhra Pradesh, Kerala.\n"
            "- Rajasthan: Thar desert region (Barmer, Jaisalmer).\n"
            "- Haryana: Southern districts (Rewari, Mahendragarh).\n\n"
            "NITRATE:\n"
            "- Punjab and Haryana: Agricultural regions with heavy fertilizer use.\n"
            "- Maharashtra: Vidarbha region.\n"
            "- Rajasthan: Arid zones.\n\n"
            "IRON:\n"
            "- Northeastern states: Assam, Meghalaya, Tripura.\n"
            "- Odisha, Chhattisgarh: Laterite regions.\n"
            "- West Bengal: Some alluvial areas."
        )),
        Document(text=(
            "Relationship Between Groundwater Status and Water Quality:\n\n"
            "OVER-EXPLOITED AREAS tend to have:\n"
            "- Higher TDS (deeper water has more dissolved minerals)\n"
            "- Increased fluoride (concentrated due to less dilution)\n"
            "- Higher salinity in coastal areas (seawater intrusion)\n"
            "- More contamination from surface sources pulled deeper\n\n"
            "SAFE AREAS generally have:\n"
            "- Better natural water quality\n"
            "- Lower TDS due to regular recharge and dilution\n"
            "- Less risk of contaminant concentration\n\n"
            "SALINITY STATUS areas:\n"
            "- Water is brackish with high TDS (>2000 mg/L)\n"
            "- High chloride and sodium content\n"
            "- Often in coastal or arid regions\n"
            "- Requires desalination or blending for use\n\n"
            "NOTE: The dataset does not contain actual water quality measurements. "
            "The groundwater_status field is based on extraction vs recharge, not chemical analysis. "
            "For actual water quality data, refer to CGWB's National Aquifer Mapping (NAQUIM) program "
            "or state groundwater departments."
        )),
        Document(text=(
            "Water Quality Remediation and Treatment Methods:\n\n"
            "FLUORIDE REMOVAL:\n"
            "- Nalgonda technique (alum + lime coagulation)\n"
            "- Activated alumina filters\n"
            "- Bone char filters\n"
            "- Reverse osmosis (RO)\n\n"
            "ARSENIC REMOVAL:\n"
            "- Oxidation + coagulation-filtration\n"
            "- Iron-based adsorbents\n"
            "- Activated alumina\n"
            "- Reverse osmosis\n\n"
            "SALINITY / HIGH TDS:\n"
            "- Reverse osmosis (most common)\n"
            "- Electrodialysis\n"
            "- Solar desalination\n"
            "- Blending with fresh water\n\n"
            "NITRATE REMOVAL:\n"
            "- Ion exchange resins\n"
            "- Biological denitrification\n"
            "- Reverse osmosis\n\n"
            "IRON REMOVAL:\n"
            "- Aeration + sedimentation + filtration\n"
            "- Oxidation with chlorine or KMnO4\n"
            "- Iron removal filters\n\n"
            "GENERAL RECOMMENDATIONS:\n"
            "- Regular water testing (at least twice a year)\n"
            "- Rainwater harvesting to improve recharge\n"
            "- Reduce groundwater extraction in over-exploited areas\n"
            "- Artificial recharge structures (check dams, percolation tanks)\n"
            "- Community-level water treatment plants"
        )),
    ]


# ---------------------------------------------------------------------------
# 3. Aquifer Types in India
# ---------------------------------------------------------------------------
def _aquifer_docs() -> list[Document]:
    return [
        Document(text=(
            "Types of Aquifers in India:\n\n"
            "1. ALLUVIAL AQUIFERS:\n"
            "   - Location: Indo-Gangetic plains (Punjab, Haryana, UP, Bihar), river deltas\n"
            "   - Characteristics: Unconsolidated sand, silt, gravel. High porosity, high yield.\n"
            "   - Depth: 10-300 meters. Multiple aquifer layers possible.\n"
            "   - Recharge: Very good — rainfall and river seepage replenish easily.\n"
            "   - Risk: Over-exploitation in Punjab, Haryana. Arsenic in West Bengal, Bihar.\n"
            "   - Covers ~30% of India's area but holds ~60% of groundwater.\n\n"
            "2. BASALTIC (DECCAN TRAP) AQUIFERS:\n"
            "   - Location: Maharashtra, Karnataka, Madhya Pradesh, Gujarat (Deccan Plateau)\n"
            "   - Characteristics: Hard rock with water in fractures and weathered zones. Low storage.\n"
            "   - Depth: 5-50 meters in weathered zone, 50-200m in fractured zone.\n"
            "   - Recharge: Moderate — depends on fracture connectivity.\n"
            "   - Risk: Low yield, seasonal fluctuation, drought-prone areas.\n\n"
            "3. CRYSTALLINE (HARD ROCK) AQUIFERS:\n"
            "   - Location: Peninsular India — Andhra Pradesh, Telangana, Tamil Nadu, Karnataka, Odisha\n"
            "   - Characteristics: Granite, gneiss. Water only in weathered and fractured zones.\n"
            "   - Depth: 5-30m weathered zone, fractures up to 150m.\n"
            "   - Recharge: Poor — limited storage capacity.\n"
            "   - Risk: Highly variable yield, difficult to sustain pumping.\n\n"
            "4. LATERITE AQUIFERS:\n"
            "   - Location: Kerala, Goa, coastal Karnataka, parts of Odisha\n"
            "   - Characteristics: Iron-rich weathered rock. Moderate porosity.\n"
            "   - Depth: 5-20 meters.\n"
            "   - Recharge: Good in high rainfall areas.\n"
            "   - Risk: High iron content in water.\n\n"
            "5. SANDSTONE AQUIFERS:\n"
            "   - Location: Rajasthan (Jodhpur, Jaisalmer), parts of Gujarat\n"
            "   - Characteristics: Consolidated sedimentary rock. Moderate yield.\n"
            "   - Depth: 50-500 meters.\n"
            "   - Recharge: Very slow — deep aquifers may contain fossil water.\n"
            "   - Risk: High fluoride, limited recharge in arid zones.\n\n"
            "6. LIMESTONE/KARST AQUIFERS:\n"
            "   - Location: Parts of Madhya Pradesh, Chhattisgarh, Andhra Pradesh\n"
            "   - Characteristics: Dissolved channels and caves. Very high yield but unpredictable.\n"
            "   - Risk: Vulnerable to contamination through sinkholes."
        )),
        Document(text=(
            "Regional Aquifer Distribution in India:\n\n"
            "NORTHERN INDIA (Punjab, Haryana, UP, Bihar):\n"
            "- Primarily alluvial aquifers. High groundwater availability.\n"
            "- Punjab/Haryana: Most over-exploited region due to rice-wheat cultivation.\n"
            "- Average well depth: 20-100m (tube wells).\n\n"
            "WESTERN INDIA (Rajasthan, Gujarat):\n"
            "- Mix of sandstone (Thar desert), alluvial (Gujarat plains), basalt (Saurashtra).\n"
            "- Rajasthan: Extreme water scarcity, deep wells (50-200m), fluoride contamination.\n"
            "- Gujarat: Coastal salinity, industrial contamination in some areas.\n\n"
            "CENTRAL INDIA (MP, Chhattisgarh, Maharashtra):\n"
            "- Dominated by Deccan basalt traps. Low groundwater storage.\n"
            "- Maharashtra: Drought-prone Vidarbha and Marathwada regions.\n"
            "- Limited well yield, seasonal dependency.\n\n"
            "SOUTHERN INDIA (Karnataka, Tamil Nadu, Kerala, AP, Telangana):\n"
            "- Mostly crystalline hard rock. Low to moderate yield.\n"
            "- Tamil Nadu: Significant over-exploitation near Chennai and Coimbatore.\n"
            "- Kerala: Laterite aquifers with good rainfall but limited storage.\n\n"
            "EASTERN INDIA (West Bengal, Odisha, Jharkhand):\n"
            "- Mix of alluvial (Bengal delta) and crystalline (Chhotanagpur plateau).\n"
            "- West Bengal: Arsenic contamination in shallow aquifers.\n\n"
            "NORTHEASTERN INDIA (Assam, Meghalaya, etc.):\n"
            "- Alluvial in Brahmaputra valley, crystalline/laterite in hills.\n"
            "- High rainfall, generally safe groundwater but high iron content."
        )),
    ]


# ---------------------------------------------------------------------------
# 4. Well Types
# ---------------------------------------------------------------------------
def _well_docs() -> list[Document]:
    return [
        Document(text=(
            "Types of Wells Used in India:\n\n"
            "1. DUG WELLS (Open Wells):\n"
            "   - Construction: Manually dug, brick/stone lined. Diameter: 1-5 meters.\n"
            "   - Depth: 5-20 meters (shallow, taps weathered zone only).\n"
            "   - Yield: Low (1-5 liters/second). Seasonal — may dry up in summer.\n"
            "   - Usage: Traditional, used for domestic supply and small-scale irrigation.\n"
            "   - Aquifer: Weathered zone of any rock type.\n"
            "   - Cost: Low (₹20,000-₹1,00,000).\n\n"
            "2. TUBE WELLS (Shallow):\n"
            "   - Construction: Machine-drilled, 100-150mm diameter PVC/steel casing.\n"
            "   - Depth: 30-100 meters.\n"
            "   - Yield: Moderate (5-20 liters/second in alluvial, 1-5 in hard rock).\n"
            "   - Usage: Irrigation and rural water supply.\n"
            "   - Aquifer: Alluvial sand/gravel layers.\n"
            "   - Cost: ₹50,000-₹3,00,000.\n\n"
            "3. BOREWELLS (Deep):\n"
            "   - Construction: Machine-drilled, 100-200mm diameter, steel casing.\n"
            "   - Depth: 100-500 meters (can go deeper in hard rock).\n"
            "   - Yield: Variable (0.5-30 liters/second depending on fractures).\n"
            "   - Usage: Urban water supply, commercial, large-scale irrigation.\n"
            "   - Aquifer: Fractured hard rock, deep alluvial, sandstone.\n"
            "   - Cost: ₹1,00,000-₹10,00,000+.\n"
            "   - Risk: Expensive, no guarantee of yield in hard rock. Failure rate 20-40%.\n\n"
            "4. HAND PUMPS (India Mark II/III):\n"
            "   - Depth: 30-60 meters.\n"
            "   - Yield: 0.2-0.5 liters/second (manual pumping).\n"
            "   - Usage: Rural drinking water — millions installed under government schemes.\n\n"
            "The choice of well type depends on:\n"
            "- Aquifer type and depth to water table\n"
            "- Required water quantity\n"
            "- Budget and maintenance capacity\n"
            "- Geology of the area"
        )),
    ]


# ---------------------------------------------------------------------------
# 5. Trend Analysis Explanations
# ---------------------------------------------------------------------------
def _trend_docs() -> list[Document]:
    return [
        Document(text=(
            "Understanding Groundwater Trend Analysis:\n\n"
            "The system calculates trends for each place by analyzing data across years (2021-2024).\n\n"
            "TREND METRICS:\n"
            "- Extraction Slope: How groundwater extraction is changing per year (ham/year). "
            "Positive slope = increasing extraction (bad). Negative = decreasing (good).\n"
            "- Recharge Slope: How groundwater recharge is changing per year (ham/year). "
            "Positive slope = increasing recharge (good). Negative = decreasing (bad).\n"
            "- Rainfall Slope: How rainfall is changing per year (mm/year).\n"
            "- Projected Deficit: Estimated gap between extraction and recharge for the next year.\n\n"
            "TREND DIRECTION CATEGORIES:\n"
            "- 'improving': Extraction is decreasing OR recharge is increasing significantly. "
            "The gap between extraction and recharge is narrowing.\n"
            "- 'stable': No significant change in extraction or recharge patterns.\n"
            "- 'declining': Extraction is increasing OR recharge is decreasing. "
            "The gap is widening moderately.\n"
            "- 'rapidly_declining': Extraction is increasing fast AND/OR recharge is dropping. "
            "Severe risk of groundwater depletion.\n\n"
            "HOW TO INTERPRET:\n"
            "- A place with trend_direction='rapidly_declining' needs urgent intervention.\n"
            "- Places with high extraction_slope (>100 ham/year increase) are concerning.\n"
            "- Places with negative recharge_slope may be affected by changing rainfall patterns.\n"
            "- The projected_deficit gives a simple forecast: if deficit is growing, "
            "the place may shift to a worse groundwater status category."
        )),
    ]


# ---------------------------------------------------------------------------
# 6. Dataset Information
# ---------------------------------------------------------------------------
def _dataset_docs() -> list[Document]:
    return [
        Document(text=(
            "About the AquaMitra Groundwater Dataset:\n\n"
            "- Source: India's Central Ground Water Board (CGWB) assessments.\n"
            "- Covers years 2021 to 2024.\n"
            "- 21,142 total records across 7,134 unique places (blocks/taluks).\n"
            "- Each row represents one place's groundwater assessment for one year.\n"
            "- Data includes: place name, state, district, rainfall, groundwater recharge, "
            "groundwater extraction, groundwater status, and land area information.\n"
            "- The data can be used to identify water-stressed areas, compare recharge vs extraction, "
            "track groundwater trends over years, and analyze state/district level patterns.\n\n"
            "DATA LIMITATIONS:\n"
            "- No actual water quality measurements (pH, TDS, contaminants) — only status category.\n"
            "- 2024 data is limited (only 1,880 rows vs 6,700 in other years).\n"
            "- Some places may have inconsistent naming across years.\n"
            "- State/district mapping was generated via AI and may have minor inaccuracies.\n"
            "- Trend analysis requires at least 2 years of data for meaningful results."
        )),
    ]
