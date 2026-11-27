"""Self-contained, production-grade assembler for ExpoAI_SRS_Final.docx."""

import os
import sys
from pathlib import Path

root_dir = str(Path(__file__).resolve().parents[2])
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from docs.report.build_optimized_srs import (
    set_cell_background, set_cell_margins, set_cell_borders,
    add_callout, format_table_header, format_table_body, create_table,
    add_heading_1, add_heading_2, add_heading_3, add_body_p, add_bullet_p
)

def build_final_srs():
    template_path = 'docs/report/Project_Report_Format_Django.docx'
    output_path = 'docs/report/ExpoAI_SRS_Final.docx'
    
    print(f"Loading template: {template_path}")
    doc = docx.Document(template_path)
    
    # 1. Update Cover Page Text
    for p in doc.paragraphs[:28]:
        t = p.text.strip()
        if "Project Name" in t:
            p.text = "ExpoAI: Intelligent Maritime Freight Forecasting & Bulk Cargo Procurement Optimization System"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
                r.font.name = "Times New Roman"
                r.font.size = Pt(16)
                r.font.color.rgb = RGBColor(11, 25, 44)
        elif "Software Requirements Specification" in t:
            p.text = "SOFTWARE REQUIREMENTS SPECIFICATION"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
                r.font.name = "Times New Roman"
                r.font.size = Pt(13)
                r.font.color.rgb = RGBColor(30, 62, 98)
        elif "Student Names :" in t:
            p.text = "Student Names : [Student Names - Placeholder]"
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(11)
        elif "Student Registration Numbers." in t:
            p.text = "Student Registration Numbers: [Registration Numbers - Placeholder]"
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(11)
        elif "Continuous Assessment 3" in t:
            p.text = "Continuous Assessment 3"
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.bold = True
        elif "Spring 2025" in t:
            p.text = "Spring 2025"
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.bold = True

    # 2. Update Table of Contents in Front Matter in place
    toc_updates = {
        "1. Introduction": "1. Introduction\t1",
        "1.1 Purpose": "1.1 Purpose\t1",
        "1.2 Scope": "1.2 Scope\t1",
        "1.3 Definitions": "1.3 Definitions, Acronyms, and Abbreviations\t2",
        "1.4 References": "1.4 References\t2",
        "1.5 Overview": "1.5 Overview\t2",
        "2. General Description": "2. General Description\t3",
        "2.1 Product Perspective": "2.1 Product Perspective\t3",
        "2.2 Product Functions": "2.2 Product Functions\t4",
        "2.3 User Characteristics": "2.3 User Characteristics\t4",
        "2.4 General Constraints": "2.4 General Constraints\t4",
        "2.5 Assumptions": "2.5 Assumptions and Dependencies\t4",
        "3. Specific Requirements": "3. Specific Requirements\t5",
        "3.1 External Interface": "3.1 External Interface Requirements\t5",
        "3.1.1 User": "3.1.1 User Interfaces\t5",
        "3.1.2 Hardware": "3.1.2 Hardware Interfaces\t6",
        "3.1.3 Software": "3.1.3 Software Interfaces\t6",
        "3.1.4 Communications": "3.1.4 Communications Interfaces\t6",
        "3.2 Functional Requirements": "3.2 Functional Requirements\t7",
        "<Functional Requirement or Feature #1>": "3.2.1 Market Data Ingestion & Storage (FR-INGEST-01)\t7",
        "<Functional Requirement or Feature #2>": "3.2.2 Model Tournament & Evaluation (FR-EVAL-02)\t7",
        "3.5 Non-Functional Requirements": "3.5 Non-Functional Requirements\t11",
        "3.5.1 Performance": "3.5.1 Performance\t11",
        "3.5.2 Reliability": "3.5.2 Reliability\t12",
        "3.5.3 Availability": "3.5.3 Availability\t12",
        "3.5.4 Security": "3.5.4 Security\t12",
        "3.5.5 Maintainability": "3.5.5 Maintainability\t12",
        "3.5.6 Portability": "3.5.6 Portability\t13",
        "3.7 Design Constraints": "3.7 Design Constraints\t13",
        "3.9 Other Requirements": "3.9 Other Requirements\t13",
        "4. Analysis Models": "4. Analysis Models\t14",
        "4.1 Data Flow Diagrams": "4.1 Data Flow Diagrams (DFD)\t14",
        "5. Github link": "5. Github link\t20",
        "6. DEPLOYED LINK": "6. DEPLOYED LINK\t20",
        "7. CLIENT APPROVAL PROOF": "7. CLIENT APPROVAL PROOF\t20",
        "8. CLIENT LOCATION PROOF": "8. CLIENT LOCATION PROOF\t20",
        "9. TRANSACTION ID PROOF": "9. TRANSACTION ID PROOF\t21",
        "10. EMAIL ACKNOWLEDGEMENT": "10. EMAIL ACKNOWLEDGEMENT\t21",
        "11. GST No": "11. GST No\t21",
        "A. Appendices": "A. Appendices\t22",
        "A.1 Appendix 1": "A.1 Empirical Model Evaluation Tournament Results\t22",
        "A.2 Appendix 2": "A.2 Landed-Cost Calculation Methodology & Decision Matrix\t23"
    }

    p53 = None
    for p in doc.paragraphs[28:77]:
        t = p.text
        if "<Functional Requirement or Feature #2>" in t:
            p53 = p
        for k, v in toc_updates.items():
            if k in t:
                p.text = v
                break

    # Insert extra FR TOC lines after p53
    if p53 is not None:
        extra_fr = [
            ("toc 3", "3.2.3 Autoregressive Multi-Horizon Forecasting (FR-FCAST-03)\t8"),
            ("toc 3", "3.2.4 Deterministic Landed-Cost Optimization (FR-PROC-04)\t9"),
            ("toc 3", "3.2.5 User Authentication & Calculation Audit Trail (FR-AUTH-05)\t9"),
            ("toc 3", "3.2.6 Requirements Traceability Matrix\t10"),
        ]
        curr = p53
        for s_name, text in extra_fr:
            np = doc.add_paragraph(style=s_name)
            np.text = text
            np.paragraph_format.space_before = Pt(1)
            np.paragraph_format.space_after = Pt(1)
            curr._element.addnext(np._element)
            curr = np

    # 3. Remove all template body paragraphs and tables after sect_p (preserving sect_p's sectPr AND body sectPr!)
    sect_p = next(p for p in doc.paragraphs if p._element.xpath('.//w:sectPr'))
    curr_node = sect_p._element.getnext()
    while curr_node is not None and (curr_node.tag.endswith('p') or curr_node.tag.endswith('tbl')):
        nxt_node = curr_node.getnext()
        curr_node.getparent().remove(curr_node)
        curr_node = nxt_node

    # 4. Safely update headers without clobbering footer XML
    for sec in doc.sections:
        for p in sec.header.paragraphs:
            for r in p.runs:
                if "Project Name" in r.text:
                    r.text = r.text.replace("Project Name", "ExpoAI")

    print("Adding Revision History Table...")
    # Revision History
    p_rev = doc.add_paragraph()
    p_rev.paragraph_format.space_before = Pt(6)
    p_rev.paragraph_format.space_after = Pt(2)
    r_rev = p_rev.add_run("Revision History")
    r_rev.bold = True
    r_rev.font.name = "Times New Roman"
    r_rev.font.size = Pt(12)
    r_rev.font.color.rgb = RGBColor(11, 25, 44)

    rev_headers = ["Version", "Date", "Author / Designation", "Change Summary & Verification Status"]
    rev_data = [
        [
            "1.0",
            "2026-11-27",
            "ExpoAI Engineering Team",
            "Initial baseline SRS prepared for INT 253 Continuous Assessment 3, Spring 2025. Fully compliant with IEEE Std 830-1998 format. Populated with verified empirical metrics (1,998 commodity price rows across 3 commodities, 802 Brent rows, 461 freight proxy rows, 13 walk-forward tournament folds, measured API latencies, 82% unit test coverage, and balanced Gane-Sarson DFD Level 0, 1, and 2 models)."
        ]
    ]
    create_table(doc, rev_headers, rev_data, [Inches(0.8), Inches(1.0), Inches(1.8), Inches(2.9)])
    doc.add_page_break()

    # SECTION 1
    print("Writing Section 1: Introduction...")
    add_heading_1(doc, "1. Introduction")
    add_body_p(doc, "This Software Requirements Specification (SRS) establishes the technical, architectural, and operational requirements for ExpoAI (Export-Import Bulk Maritime Freight & Landed-Cost Intelligence System). Compliant with IEEE Std 830-1998, this document provides the functional and non-functional specifications necessary for engineering, evaluation, and operational deployment.")

    add_heading_2(doc, "1.1 Purpose")
    add_body_p(doc, "ExpoAI is engineered to optimize international dry bulk commodity procurement and vessel chartering from overseas load ports (e.g., Newcastle, Richards Bay, Dampier) to deep-water ports along India's East Coast (specifically Paradip, Visakhapatnam, and Chennai).")
    add_body_p(doc, "The intended audience includes:")
    add_bullet_p(doc, "Maritime chartering managers evaluating bulk freight rate momentum, vessel classes (Capesize, Panamax, Supramax), and voyage timing.", "• Chartering & Freight Analysts: ")
    add_bullet_p(doc, "Industrial procurement directors at steel manufacturing enterprises (Tata Steel, SAIL, JSW, Jindal) and thermal power utilities (NTPC) calculating total delivered cargo costs.", "• Bulk Procurement Directors: ")
    add_bullet_p(doc, "Software engineers and data scientists maintaining statistical models, database pipelines, and RESTful APIs.", "• Technical Engineers: ")
    add_bullet_p(doc, "Faculty evaluators reviewing technical architecture, empirical validation, and course compliance for INT 253.", "• Academic Evaluators: ")

    add_heading_2(doc, "1.2 Scope")
    add_body_p(doc, "ExpoAI integrates macro-economic historical commodity pricing, deep sea freight shipping indices, rolling walk-forward time-series forecasting, and deterministic landed-cost simulation into a centralized decision cockpit.")
    add_body_p(doc, "Core System Capabilities:")
    add_bullet_p(doc, "Automated ingestion and normalization of 1,998 monthly historical price observations across 3 primary dry bulk commodities (Australian Thermal Coal: 682 rows; South African Thermal Coal: 514 rows; Iron Ore Fines: 802 rows), 802 monthly Brent Crude Oil benchmark rows (World Bank Pink Sheet, 1960–2026), and 461 monthly observations of the BLS Deep Sea Freight PPI (Series PCU483111483111, 1988–2026).", "1. Historical Market Ingestion: ")
    add_bullet_p(doc, "Rolling-origin walk-forward tournament across 13 historical folds evaluating ARIMA, SARIMA, Prophet, and Naive Random Walk models across 1m, 3m, and 6m horizons. Production champions are selected strictly based on minimum out-of-sample RMSE.", "2. Model Tournament & Benchmarking: ")
    add_bullet_p(doc, "Real-time generation of 1 to 6-month forward forecasts with 95% statistical confidence intervals (central, lower, and upper bounds).", "3. Rolling Multi-Horizon Inference: ")
    add_bullet_p(doc, "Deterministic landed-cost calculation into East Coast India ports, combining FOB cargo purchase, ocean freight ($/mt), port discharge handling ($/mt), insurance/dues, and USD/INR foreign exchange conversion.", "4. Deterministic Landed-Cost Modeling: ")
    add_bullet_p(doc, "Comparative scenario simulation contrasting Spot (0-month) delivery against 1-Month and 3-Month forward delivery, identifying arbitrage windows and generating indicative timing advice.", "5. Forward Delivery Arbitrage Matrix: ")

    add_body_p(doc, "Out-of-Scope Functionality (Non-Goals):")
    add_bullet_p(doc, "The system does not execute banking wire transfers, commercial invoicing, or documentary Letter of Credit (LC) issuance. Financial settlement occurs through external commercial banking channels.", "• Financial Settlement: ")
    add_bullet_p(doc, "The platform does not provide real-time satellite AIS vessel tracking or dynamic weather routing. Marine tracking is handled via dedicated third-party AIS providers.", "• Live Vessel AIS Tracking: ")
    add_bullet_p(doc, "All forward scenario deltas represent statistical expectations based on historical price series. The system does not guarantee speculative market savings.", "• Commercial Guarantees: ")

    add_heading_2(doc, "1.3 Definitions, Acronyms, and Abbreviations")
    add_body_p(doc, "Table 1.1 defines the maritime shipping, econometric, and domain-specific terms used throughout this document:")

    def_headers = ["Term / Acronym", "Full Expansion", "Domain Definition in ExpoAI Context"]
    def_data = [
        ["Capesize", "Cape-class Bulk Carrier", "Large dry bulk vessels (~150,000–210,000 DWT) primarily used for long-haul iron ore and thermal coal voyages."],
        ["Panamax", "Panamax Bulk Carrier", "Medium-large bulk vessels (~65,000–85,000 DWT); the standard workhorse for coking coal and thermal coal imports."],
        ["Supramax", "Supramax / Ultramax Carrier", "Geared dry bulk vessels (~50,000–65,000 DWT) equipped with on-board cargo cranes, suited for draft-restricted berths."],
        ["DWT", "Deadweight Tonnage", "Total carrying capacity of a vessel in metric tonnes (cargo, fuel, fresh water, stores, and crew)."],
        ["FOB", "Free On Board (Incoterms 2020)", "Trade term where the buyer arranges and pays for ocean freight and marine transit insurance from the load port."],
        ["CFR", "Cost and Freight (Incoterms 2020)", "Trade term where seller pays ocean carriage to destination port; marine transit risk transfers at loading."],
        ["CIF", "Cost, Insurance and Freight", "Similar to CFR, with the seller additionally procuring marine cargo transit insurance."],
        ["MT", "Metric Tonne", "Standard unit of mass (1,000 kg / 2,204.62 lbs) in international dry bulk chartering."],
        ["DMTU", "Dry Metric Tonne Unit", "Standard pricing unit for iron ore fines containing 1% Fe per dry metric tonne."],
        ["BLS PPI", "BLS Producer Price Index", "US Bureau of Labor Statistics monthly index (PCU483111483111, base Dec 1988 = 100) tracking deep sea freight shipping rates."],
        ["Walk-Forward", "Rolling-Origin Backtesting", "Evaluation method where models are sequentially trained on expanding historical windows and tested on unseen out-of-sample forward horizons."],
        ["RMSE", "Root Mean Squared Error", "Standard metric penalizing large forecast errors; primary criterion for champion model selection."],
        ["MAE", "Mean Absolute Error", "Average absolute error magnitude between forecasted and actual values."],
        ["MAPE", "Mean Absolute Percentage Error", "Forecast error expressed as an absolute percentage of actual values."],
        ["INPRT", "UN/LOCODE: Paradip Port", "Deep-water major port in Odisha, India, with mechanized coal and iron ore terminals."],
        ["INVTZ", "UN/LOCODE: Visakhapatnam", "Major port in Andhra Pradesh with inner and outer harbor bulk facilities."],
        ["INMAA", "UN/LOCODE: Chennai Port", "Major port facility in Tamil Nadu on the Coromandel Coast handling dry bulk imports."],
        ["Landed-Cost", "Total Delivered Cost", "Delivered cost at discharge port: FOB Cargo + Ocean Freight ($/mt) + Discharge Handling + Dues/Insurance + FX Conversion."]
    ]
    create_table(doc, def_headers, def_data, [Inches(1.1), Inches(1.8), Inches(3.6)])

    add_heading_2(doc, "1.4 References")
    add_bullet_p(doc, "IEEE Recommended Practice for Software Requirements Specifications. IEEE Computer Society, 1998.", "1. IEEE Std 830-1998: ")
    add_bullet_p(doc, "Commodity Markets Outlook — Historical Data Monthly (Pink Sheet). World Bank Development Economics Prospects Group, 2026.", "2. World Bank Group: ")
    add_bullet_p(doc, "Deep Sea Freight Producer Price Index (Series PCU483111483111, Monthly, Dec 1988=100). US Department of Labor, 2026.", "3. U.S. Bureau of Labor Statistics: ")
    add_bullet_p(doc, "Administrative Statistics & Berthing Policies for Paradip, Visakhapatnam, and Chennai Port Authorities. Ministry of Ports, Shipping and Waterways, Government of India, 2025–2026.", "4. Indian Major Ports Reports: ")
    add_bullet_p(doc, "Box, G. E. P., Jenkins, G. M., & Reinsel, G. C. (2015). Time Series Analysis: Forecasting and Control (5th ed.). John Wiley & Sons.", "5. Statistical Foundations: ")
    add_bullet_p(doc, "FastAPI High-Performance Modern Web Framework for Python, v0.115+. URL: https://fastapi.tiangolo.com/", "6. FastAPI Documentation: ")
    add_bullet_p(doc, "PostgreSQL 18.1 Documentation & ACID Transaction Management. PostgreSQL Global Development Group, 2026.", "7. PostgreSQL Manual: ")

    add_heading_2(doc, "1.5 Overview")
    add_body_p(doc, "The remainder of this specification describes the product perspective and layered architecture (Section 2), specific interface and functional requirements with traceability and measured performance benchmarks (Section 3), balanced Gane-Sarson Data Flow Diagrams across Level 0, Level 1, Level 2.1, and Level 2.2 (Section 4), institutional evidence submission placeholders (Sections 5–11), and empirical tournament metrics and landed-cost calculation formulas (Appendices A.1 and A.2).")

    # SECTION 2
    print("Writing Section 2: General Description...")
    add_heading_1(doc, "2. General Description")
    add_body_p(doc, "Section 2 establishes the product perspective, architectural decomposition, core business functions, user profiles, operating constraints, and system dependencies.")

    add_heading_2(doc, "2.1 Product Perspective")
    add_body_p(doc, "ExpoAI operates as an enterprise analytics and decision support cockpit for maritime supply chain management. The system transitions industrial procurement from retrospective spreadsheets to a predictive, deterministic forward-cost simulation architecture.")
    
    add_heading_3(doc, "2.1.1 High-Level Layered System Architecture")
    add_body_p(doc, "The platform is organized into five decoupled operational layers depicted in Figure 2.1:")

    arch_layers = [
        ["Layer 5: Presentation & Client Gateway", "React 19 + TypeScript + Tailwind CSS Interactive Maritime SPA\n• Views: Overview Dashboard, Procurement Planner, AI Forecast Lab, Model Metrics, Freight Trends, Commodities, Ports & Audit\n• High-contrast dual-tone Ocean Blue (#0B192C) and Sky Blue (#0284C7) palette with enterprise presets (Tata Steel, SAIL, JSW, Jindal, NTPC).", "E0F2FE", "0284C7"],
        ["Layer 4: Async Application & API Service Tier", "FastAPI (Python 3.12) ASGI Web Service Framework\n• RESTful Endpoints (/api/v1/forecast, /api/v1/procurement/calculate, /api/v1/ports)\n• Native Pydantic v2 Schema Validation, JWT Bearer Token Auth, Automated OpenAPI (/docs).", "F0FDF4", "16A34A"],
        ["Layer 3: Analytical Core & Procurement Engine", "Deterministic Landed-Cost Engine & Scenario Comparator\n• Delivered Cost Model: FOB Cargo + Ocean Freight ($/mt) + Discharge Handling + Insurance & Dues\n• Forward Arbitrage Simulation: Spot (0m) vs 1-Month vs 3-Month Delivered Cost with 95% Confidence Bounds.", "FEF3C7", "D97706"],
        ["Layer 2: Machine Learning & Validation Tier", "Time Series Modeling & Walk-Forward Tournament Engine\n• Production Champions: ARIMA (Deep Sea Freight PPI, -0.54% error reduction) and Naive Random Walk (Australian Coal)\n• Rolling-Origin Walk-Forward Tournament (13 origins, 1m/3m/6m horizons) benchmarked against Naive baseline.", "F3E8FF", "9333EA"],
        ["Layer 1: Persistence & External Ingestion Tier", "PostgreSQL 18 Relational Store & External Data Pipelines\n• Primary Tables: commodities (3), historical_prices (1,998 rows across 3 commodities), freight_indices (461 rows), economic_indicators (802 rows), ports (3), users (2), procurement_scenarios (13), model_metrics (32)\n• Ingestion: World Bank Pink Sheet (1960–2026), BLS Freight PPI (1988–2026).", "F1F5F9", "475569"]
    ]

    arch_tbl = doc.add_table(rows=len(arch_layers), cols=1)
    arch_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    arch_tbl.autofit = False
    arch_tbl.columns[0].width = Inches(6.5)

    for idx, (title, desc, bg, border_col) in enumerate(arch_layers):
        cell = arch_tbl.cell(idx, 0)
        set_cell_background(cell, bg)
        set_cell_borders(cell, left=("single", "20", border_col), top=("single", "4", "CBD5E1"), bottom=("single", "4", "CBD5E1"), right=("single", "4", "CBD5E1"))
        set_cell_margins(cell, top=50, bottom=50, left=100, right=90)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r_title = p.add_run(f"[{title}]\n")
        r_title.bold = True
        r_title.font.name = "Times New Roman"
        r_title.font.size = Pt(9.5)
        r_title.font.color.rgb = RGBColor(15, 23, 42)
        r_desc = p.add_run(desc)
        r_desc.font.name = "Times New Roman"
        r_desc.font.size = Pt(8.5)
        r_desc.font.color.rgb = RGBColor(51, 65, 85)

    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_c = p_cap.add_run("Figure 2.1: ExpoAI Layered System Architecture Block Diagram")
    r_c.italic = True
    r_c.font.size = Pt(9)

    add_heading_2(doc, "2.2 Product Functions")
    add_body_p(doc, "The eight core functional capabilities of ExpoAI include:")
    add_bullet_p(doc, "Visualization of 60 years of monthly historical prices across Australian Coal, South African Coal, and Iron Ore (1,998 rows) and Brent Crude (802 rows).", "1. Commodity Benchmark Tracking: ")
    add_bullet_p(doc, "Continuous monitoring of the BLS Deep Sea Freight PPI proxy (461 rows) establishing macro dry bulk freight cycles.", "2. Deep Sea Freight Trend Monitoring: ")
    add_bullet_p(doc, "Out-of-sample backtesting across 13 rolling historical origins with RMSE benchmarked against the Naive baseline.", "3. Walk-Forward Model Tournament: ")
    add_bullet_p(doc, "Inference engine projecting 1 to 6-month price and freight paths with 95% statistical confidence intervals.", "4. Rolling Multi-Horizon Inference: ")
    add_bullet_p(doc, "Delivered cost calculation parameterized by cargo parcel (MT), freight rate ($/mt), port handling ($/mt), and FX.", "5. Deterministic Landed-Cost Engine: ")
    add_bullet_p(doc, "Side-by-side scenario simulation contrasting Spot (0m) vs 1m vs 3m delivery horizons with dollar and percentage deltas.", "6. Forward Delivery Arbitrage Matrix: ")
    add_bullet_p(doc, "Port handling configurations for Paradip (INPRT), Visakhapatnam (INVTZ), and Chennai (INMAA) with editable fees ($4.50, $5.20, $4.80/mt).", "7. Indian East Coast Port Simulator: ")
    add_bullet_p(doc, "bcrypt password encryption, HMAC-SHA256 JWT bearer tokens, and persistent logging of procurement calculations.", "8. User Authentication & Audit Logging: ")

    add_heading_2(doc, "2.3 User Characteristics")
    add_body_p(doc, "ExpoAI targets three distinct enterprise user classes:")
    add_bullet_p(doc, "Shipping specialists with domain expertise in charter parties, laytime, and parcel sizes. Requires rapid calculation, sensitivity bands, and exportable financial summaries without code writing.", "• Chartering & Procurement Analyst (Primary): ")
    add_bullet_p(doc, "Corporate executives requiring forward landed-cost projections, budget variance analysis, and commercial justification for bulk purchase timing across quarterly cycles.", "• Chief Procurement Officer / Director (Executive): ")
    add_bullet_p(doc, "Technical personnel managing database connections, dataset ingestion pipelines, model retraining runs, and API service availability.", "• System Administrator / Data Engineer: ")

    add_heading_2(doc, "2.4 General Constraints")
    add_bullet_p(doc, "World Bank Pink Sheet and BLS PPI data are published on a monthly average basis; models operate on a monthly discrete time scale rather than tick-by-tick data.", "1. Monthly Data Frequency: ")
    add_bullet_p(doc, "Constrained to bulk import routes connecting international load terminals to India's East Coast deep-water ports (Paradip, Visakhapatnam, Chennai).", "2. Geographic Scope: ")
    add_bullet_p(doc, "Port discharge fees ($4.50/mt Paradip, $5.20/mt Vizag, $4.80/mt Chennai) are illustrative baseline assumptions editable by the user and do not constitute statutory sovereign tariffs.", "3. Illustrative Port Fees: ")
    add_bullet_p(doc, "Implementation utilizes Python 3.12, PostgreSQL 18.1, FastAPI 0.115+, and React 19.", "4. Technology Stack: ")

    add_heading_2(doc, "2.5 Assumptions and Dependencies")
    add_bullet_p(doc, "Published monthly observations in official World Bank and BLS releases reflect representative arm's-length commercial transactions.", "1. Market Data Integrity: ")
    add_bullet_p(doc, "The BLS Deep Sea Freight PPI represents macro directional freight momentum. Actual per-tonne freight rates ($/mt) must be provided by the user or calibrated against market fixtures.", "2. Freight Index Representation: ")
    add_bullet_p(doc, "Local continuous availability of PostgreSQL 18 on port 5432 containing seeded historical tables.", "3. Relational Database Dependency: ")
    add_bullet_p(doc, "Client requires an ES6-compliant modern web browser supporting CSS Grid and HTML5 Canvas.", "4. Browser Runtime: ")

    # SECTION 3
    print("Writing Section 3: Specific Requirements...")
    add_heading_1(doc, "3. Specific Requirements")
    add_body_p(doc, "Section 3 details the technical interfaces, functional requirements, non-functional quality attributes, and architectural constraints governing the ExpoAI platform.")

    add_heading_2(doc, "3.1 External Interface Requirements")
    add_heading_3(doc, "3.1.1 User Interfaces")
    add_body_p(doc, "The ExpoAI frontend is a Single Page Application (SPA) built with React 19, TypeScript, and Tailwind CSS. The interface employs a high-contrast Ocean Maritime palette:")
    add_bullet_p(doc, "Deep Ocean Blue (#0B192C) and Midnight Marine (#1E3E62) provide high-contrast data visualization without visual fatigue.", "• Dual-Tone Palette: ")
    add_bullet_p(doc, "Active controls and primary actions use Vivid Sky Blue (#0284C7) and Electric Cyan (#38BDF8).", "• Action Accents: ")
    add_bullet_p(doc, "Pure white (#FFFFFF) for primary titles and slate (#E2E8F0) for metadata ensure high readability across all screens.", "• High-Contrast Typography: ")
    add_bullet_p(doc, "Overview, Procurement Planner, AI Forecast Lab, Model Metrics, Freight Trends, Commodities, and Ports & Audit.", "• Seven Dedicated Views: ")
    add_bullet_p(doc, "Single-click loading of industry fixtures: Tata Steel (75k MT Panamax Coal to Paradip), SAIL (180k MT Capesize Coking Coal to Vizag), JSW Steel (55k MT Supramax to Chennai), Jindal Steel, and NTPC Simhadri Power Station.", "• Enterprise Presets: ")

    add_heading_3(doc, "3.1.2 Hardware Interfaces")
    add_bullet_p(doc, "x86-64 CPU (minimum 2 cores; 4 cores recommended for concurrent walk-forward backtesting), 4 GB RAM (8 GB recommended), and 10 GB persistent SSD storage for PostgreSQL tables and model artifacts.", "• Server Hardware: ")
    add_bullet_p(doc, "Standard desktop, laptop, or tablet with dual-core processor, 2 GB available RAM, and 1280x720 minimum screen resolution (optimized for 1920x1080 Full HD).", "• Client Hardware: ")

    add_heading_3(doc, "3.1.3 Software Interfaces")
    add_bullet_p(doc, "PostgreSQL 18.1 (minimum version 14.0) with ACID transactional tables and indexed foreign keys.", "• Database: ")
    add_bullet_p(doc, "Python 3.12.10 running FastAPI 0.115+, Uvicorn 0.34+ ASGI web server, and SQLAlchemy 2.0 ORM.", "• Backend Application: ")
    add_bullet_p(doc, "Statsmodels 0.14+ (ARIMA, SARIMA estimation), Prophet 1.1+ (Bayesian structural time series), Scikit-Learn 1.6+, Pandas 2.2+, and NumPy 2.2+.", "• Statistical & ML Libraries: ")
    add_bullet_p(doc, "Node.js 18+ runtime, Vite 6.0 bundler, Lucide React icons, and Chart.js 4.4 / React-Chartjs-2 for interactive charts.", "• Frontend Build: ")

    add_heading_3(doc, "3.1.4 Communications Interfaces")
    add_bullet_p(doc, "HTTP/1.1 and HTTP/2 over TLS 1.3 encryption (HTTPS in production; HTTP during local development on port 8000).", "• Protocols: ")
    add_bullet_p(doc, "All request and response messages are encoded in strict JSON (RFC 8259) using UTF-8 character encoding.", "• Message Format: ")
    add_bullet_p(doc, "FastAPI middleware configured with explicit allowed origins, allowing cross-origin requests from the React frontend development host (http://localhost:5173).", "• CORS Configuration: ")

    # 3.2 Functional Requirements
    add_heading_2(doc, "3.2 Functional Requirements")
    add_body_p(doc, "In accordance with IEEE Std 830-1998, each functional requirement specifies Introduction, Inputs, Processing, Outputs, and Error Handling.")

    # 3.2.1
    add_heading_3(doc, "3.2.1 Market Data Ingestion & Relational Storage (FR-INGEST-01)")
    add_body_p(doc, "FR-INGEST-01 | Priority: High | Verification Method: Automated unit test (ml/tests/test_data_ingestion.py).", "Metadata: ")
    add_body_p(doc, "The system shall ingest, parse, validate, and store historical monthly commodity benchmark prices and deep sea freight shipping indices into the PostgreSQL database.", "3.2.1.1 Introduction: ")
    add_body_p(doc, "Raw workbook file data/raw/CMO-Historical-Data-Monthly.xlsx (World Bank Pink Sheet) and raw CSV file data/raw/freight_proxy_pcu483111483111.csv (BLS Deep Sea Freight PPI).", "3.2.1.2 Inputs: ")
    add_body_p(doc, "The pipeline standardizes dates to first-of-month UTC timestamps (YYYY-MM-01), strips header annotations, checks numeric continuity, and performs idempotent upserts into historical_prices, freight_indices, and economic_indicators tables.", "3.2.1.3 Processing: ")
    add_body_p(doc, "Populated PostgreSQL tables: 1,998 commodity rows across Australian Coal (682 rows), SA Coal (514 rows), and Iron Ore (802 rows); 802 Brent Crude rows; 461 monthly deep sea freight proxy observations.", "3.2.1.4 Outputs: ")
    add_body_p(doc, "Raises DataIngestionError on missing or corrupted files, logs the diagnostic failure with timestamp, and preserves existing database state without data corruption.", "3.2.1.5 Error Handling: ")

    # 3.2.2
    add_heading_3(doc, "3.2.2 Walk-Forward Model Tournament & Empirical Evaluation (FR-EVAL-02)")
    add_body_p(doc, "FR-EVAL-02 | Priority: High | Verification Method: Automated walk-forward validation test (ml/tests/test_evaluation.py).", "Metadata: ")
    add_body_p(doc, "The system shall evaluate candidate time-series forecasting models using an out-of-sample rolling-origin walk-forward tournament, benchmarking every candidate against the Naive Random Walk baseline to select production champions.", "3.2.2.1 Introduction: ")
    add_body_p(doc, "Historical monthly price series; candidate models (ARIMA, SARIMA, Prophet, Naive); 13 rolling historical origins (spanning April 2025 to April 2026); forecast horizons of 1, 3, and 6 months.", "3.2.2.2 Inputs: ")
    add_body_p(doc, "Models are trained strictly on observations prior to each cutoff. Predictions for 1m, 3m, and 6m are benchmarked against unseen actuals. Errors (MAE, RMSE, MAPE) are aggregated across folds. The candidate with minimum overall RMSE is designated champion.", "3.2.2.3 Processing: ")
    add_body_p(doc, "Serialized production model artifact files (.pkl) stored in data/models/ and 32 performance metric records populated in model_metrics table.", "3.2.2.4 Outputs: ")
    add_body_p(doc, "On model non-convergence (e.g. SARIMA Hessian singularity), the tournament logs a ConvergenceWarning, records null fold metrics, and falls back to the Naive baseline.", "3.2.2.5 Error Handling: ")

    # 3.2.3
    add_heading_3(doc, "3.2.3 Autoregressive Multi-Horizon Time-Series Forecasting (FR-FCAST-03)")
    add_body_p(doc, "FR-FCAST-03 | Priority: High | Verification Method: Automated endpoint integration test (backend/tests/test_api_and_db.py).", "Metadata: ")
    add_body_p(doc, "The system shall serve real-time multi-horizon forecasts (1 to 6 months forward) for freight indices and commodities, providing central predictions and 95% statistical confidence intervals.", "3.2.3.1 Introduction: ")
    add_body_p(doc, "POST request payload specifying target_key (coal_australia, freight_proxy), optional model_name override, and horizon_months (integer 1 to 6).", "3.2.3.2 Inputs: ")
    add_body_p(doc, "The forecast service deserializes the champion model artifact, retrieves latest historical anchor observations, executes multi-step autoregressive projection, and applies standard error variances to construct 95% prediction intervals.", "3.2.3.3 Processing: ")
    add_body_p(doc, "JSON response containing target metadata, model name, training cutoff, and an array of 6 forecast points with predicted_value, lower_bound, and upper_bound.", "3.2.3.4 Outputs: ")
    add_body_p(doc, "HTTP 404 for invalid target_key; HTTP 422 if horizon_months is outside [1, 6]; HTTP 500 with diagnostic detail if model artifact is missing or corrupted.", "3.2.3.5 Error Handling: ")

    # 3.2.4
    add_heading_3(doc, "3.2.4 Deterministic Landed-Cost Procurement Optimization (FR-PROC-04)")
    add_body_p(doc, "FR-PROC-04 | Priority: High | Verification Method: Automated end-to-end integration test (backend/tests/test_integration_e2e.py).", "Metadata: ")
    add_body_p(doc, "The system shall calculate total delivered cargo landed cost into East Coast India ports across Spot (0-month), 1-Month Forward, and 3-Month Forward delivery horizons, providing indicative purchase timing insights.", "3.2.4.1 Introduction: ")
    add_body_p(doc, "POST payload with commodity_code, port_code (INPRT, INVTZ, INMAA), cargo_quantity_mt (> 0), freight_rate_usd_per_mt (> 0), port_handling_usd_per_mt (>= 0), other_charges_usd (>= 0), and usd_inr_rate (> 0).", "3.2.4.2 Inputs: ")
    add_body_p(doc, "Computes FOB Commodity Cost = Q * P_fob; Ocean Freight = Q * R_freight; Port Handling = Q * C_handling; Total Landed USD = FOB + Freight + Handling + Other_Dues; Total Landed INR = Landed_USD * FX_rate. Evaluates 1m and 3m forward scenarios using forecasted commodity prices, computing dollar and percentage deltas vs current spot delivery.", "3.2.4.3 Processing: ")
    add_body_p(doc, "JSON response containing central, low-band, and high-band landed costs for Spot, 1m, and 3m scenarios, scenario deltas, and indicative procurement decision guidance.", "3.2.4.4 Outputs: ")
    add_body_p(doc, "HTTP 422 for non-positive cargo quantity or unlisted port code; automatic substitution of port default handling fee if port_handling_usd_per_mt is omitted.", "3.2.4.5 Error Handling: ")

    # 3.2.5
    add_heading_3(doc, "3.2.5 User Authentication & Calculation Audit Trail (FR-AUTH-05)")
    add_body_p(doc, "FR-AUTH-05 | Priority: Medium | Verification Method: Automated authentication test suite (backend/tests/test_auth.py).", "Metadata: ")
    add_body_p(doc, "The system shall provide secure user registration, credential authentication, JWT token issuance, and persistent logging of executed procurement calculations.", "3.2.5.1 Introduction: ")
    add_body_p(doc, "User login credentials (email and password); JWT bearer token in Authorization header; calculation parameters for audit logging.", "3.2.5.2 Inputs: ")
    add_body_p(doc, "Verifies password hash using bcrypt with salt rounds; generates HMAC-SHA256 signed JWT token; inserts calculation audit record into procurement_scenarios table.", "3.2.5.3 Processing: ")
    add_body_p(doc, "JSON token response with user profile; persistent audit log record in PostgreSQL storing timestamp, user ID, port, commodity, parcel size, and total delivered cost.", "3.2.5.4 Outputs: ")
    add_body_p(doc, "HTTP 401 Unauthorized for invalid credentials or expired JWT tokens; HTTP 400 Bad Request for duplicate email registration.", "3.2.5.5 Error Handling: ")

    # Traceability Table
    add_heading_3(doc, "3.2.6 Requirements Traceability Matrix")
    add_body_p(doc, "Table 3.1 establishes bidirectional traceability between system functional requirements, architectural modules, source code files, and automated verification tests:")

    t_headers = ["Requirement ID", "Functional Title", "Subsystem Module", "Source Code Files", "Automated Verification Test", "Status"]
    t_data = [
        ["FR-INGEST-01", "Market Data Ingestion", "Data Ingestion Pipeline", "ml/data_ingestion/worldbank.py, freight.py", "ml/tests/test_data_ingestion.py", "Verified (Pass)"],
        ["FR-EVAL-02", "Model Tournament Lab", "Walk-Forward Tournament", "ml/evaluation/walk_forward.py", "ml/tests/test_evaluation.py", "Verified (Pass)"],
        ["FR-FCAST-03", "Time Series Forecasting", "Inference & Forecast Service", "ml/forecasting/base.py, backend/app/services/forecast_service.py", "ml/tests/test_forecasting.py", "Verified (Pass)"],
        ["FR-PROC-04", "Landed-Cost Optimization", "Procurement Engine", "backend/app/services/procurement_service.py", "backend/tests/test_integration_e2e.py", "Verified (Pass)"],
        ["FR-AUTH-05", "Auth & Audit Trail", "Authentication & Security", "backend/app/services/auth_service.py", "backend/tests/test_auth.py", "Verified (Pass)"]
    ]
    create_table(doc, t_headers, t_data, [Inches(1.0), Inches(1.3), Inches(1.2), Inches(1.3), Inches(1.2), Inches(0.8)])

    # 3.5 Non-Functional Requirements
    add_heading_2(doc, "3.5 Non-Functional Requirements")

    add_heading_3(doc, "3.5.1 Performance")
    add_body_p(doc, "All performance metrics reported below represent empirical measurements executed against the active ExpoAI backend and PostgreSQL 18 database:")
    add_bullet_p(doc, "The entire automated test suite (17 comprehensive test cases spanning ML ingestion, feature engineering, walk-forward validation, API routing, authentication, and end-to-end procurement calculation) executes and passes in 28.87 seconds.", "• Automated Test Suite Execution: ")
    add_bullet_p(doc, "Endpoint response times were empirically measured across 5 consecutive runs using the FastAPI in-process benchmark client. The measured average, minimum, and maximum latencies are detailed in Table 3.2:", "• Measured API Latencies: ")

    perf_headers = ["API Endpoint Route", "HTTP Method", "Average Latency (ms)", "Min Latency (ms)", "Max Latency (ms)", "Measured Status"]
    perf_data = [
        ["/api/v1/health", "GET", "142.09", "43.05", "217.73", "200 OK"],
        ["/api/v1/ports", "GET", "208.38", "46.67", "515.59", "200 OK"],
        ["/api/v1/freight/history", "GET", "213.50", "112.18", "402.89", "200 OK"],
        ["/api/v1/commodities/history (coal)", "GET", "206.64", "129.45", "386.01", "200 OK"],
        ["/api/v1/models/metrics", "GET", "162.82", "36.67", "249.93", "200 OK"],
        ["/api/v1/forecast/freight (6m)", "POST", "540.15", "405.53", "892.47", "200 OK"],
        ["/api/v1/forecast/commodity (6m)", "POST", "264.56", "144.61", "384.26", "200 OK"],
        ["/api/v1/procurement/calculate", "POST", "263.11", "131.27", "419.43", "200 OK"]
    ]
    create_table(doc, perf_headers, perf_data, [Inches(2.2), Inches(0.9), Inches(1.1), Inches(1.1), Inches(1.1), Inches(0.9)])
    add_body_p(doc, "Target Throughput: The system is engineered to handle an operational target load of 50 concurrent procurement scenario computations per second with 95th percentile latency below 1,000 ms under standard multi-worker Uvicorn deployment.")

    add_heading_3(doc, "3.5.2 Reliability")
    add_bullet_p(doc, "Database writes execute inside scoped SQLAlchemy session contexts with automatic rollback upon unhandled exceptions, preserving transactional consistency.", "• ACID Database Transactions: ")
    add_bullet_p(doc, "If statistical modeling libraries encounter convergence warnings, the system gracefully falls back to the Naive random walk model rather than terminating the request.", "• Model Fallback Reliability: ")
    add_bullet_p(doc, "Target Mean Time Between Failures (MTBF) of 720 operating hours during production deployment.", "• Target Reliability: ")

    add_heading_3(doc, "3.5.3 Availability")
    add_body_p(doc, "The platform is architected for a production availability target of 99.5% uptime during standard maritime commercial trading hours (06:00 to 22:00 IST). The stateless design of the FastAPI application tier enables seamless horizontal scaling and zero-downtime rolling restarts behind a reverse proxy (e.g. NGINX).")

    add_heading_3(doc, "3.5.4 Security")
    add_bullet_p(doc, "User passwords are encrypted using the industry-standard bcrypt algorithm with dynamic salt generation before database persistence. Plaintext passwords are never logged or stored.", "• Password Hashing: ")
    add_bullet_p(doc, "Protected endpoints require a JSON Web Token (JWT) signed with HMAC-SHA256, carrying user claims and an expiration timestamp.", "• Token Authentication: ")
    add_bullet_p(doc, "All request bodies undergo runtime type and boundary verification via Pydantic v2 schemas, neutralizing SQL injection and buffer overflow vulnerabilities.", "• Strict Input Validation: ")

    add_heading_3(doc, "3.5.5 Maintainability")
    add_bullet_p(doc, "The test suite achieves an empirically measured code test coverage of 82% (1,457 total statements, 269 missed), with 100% coverage across core database models, schemas, and authentication modules.", "• High Test Coverage: ")
    add_bullet_p(doc, "Database schema modifications are managed exclusively via Alembic declarative migration scripts, ensuring repeatable and version-controlled database schema evolution.", "• Database Migration Control: ")

    add_heading_3(doc, "3.5.6 Portability")
    add_body_p(doc, "ExpoAI is fully portable across operating environments. The backend operates on Python 3.12+ across Windows, Linux, and macOS without platform-specific binary dependencies. Containerization via standard Dockerfile and docker-compose configurations enables rapid deployment to cloud container environments (AWS ECS, Google Cloud Run, Azure Container Apps).")

    # 3.7 Design Constraints
    add_heading_2(doc, "3.7 Design Constraints")
    add_callout(doc, "Although this Software Requirements Specification is prepared under Course Code INT 253 (Course Name: Django), FastAPI was selected as the backend engineering framework due to specific machine learning and high-throughput analytical constraints:\n\n"
                     "1. Python ML Pipeline Integration: FastAPI offers native, non-blocking interoperability with Python scientific packages (NumPy, Pandas, Statsmodels, Prophet) without thread-blocking overhead.\n"
                     "2. Asynchronous ASGI Performance: High concurrency handling for parallel time-series inference and Monte Carlo procurement simulations.\n"
                     "3. Native Pydantic v2 Schema Enforcement: Strict runtime validation of floating-point maritime cargo quantities, vessel freight rates, and multi-horizon prediction arrays.\n"
                     "4. Automated OpenAPI Documentation: Real-time interactive API contract documentation generated automatically at /docs, eliminating synchronization overhead between data science and frontend teams.",
                title="ARCHITECTURAL DESIGN CONSTRAINT JUSTIFICATION", color="0284C7")

    # 3.9 Other Requirements
    add_heading_2(doc, "3.9 Other Requirements")
    add_body_p(doc, "3.9.1 Data Licensing Compliance: All historical macro-economic series are ingested in strict compliance with the World Bank Open Data License (CC BY 4.0) and the US Bureau of Labor Statistics Public Data Policy.")
    add_body_p(doc, "3.9.2 Maritime Standard Alignment: Standard deadweight vessel classifications (Capesize, Panamax, Supramax) and chartering terms comply with Baltic International Maritime Council (BIMCO) standard maritime charter contracts (GENCON and NYPE 93).")

    # SECTION 4
    print("Writing Section 4: Analysis Models (DFDs)...")
    add_heading_1(doc, "4. Analysis Models")
    add_body_p(doc, "Section 4 presents the structured analysis models specifying operational data flows and transformation logic within ExpoAI. In accordance with IEEE Std 830-1998, Data Flow Diagrams (DFDs) are developed using standard Gane-Sarson / DeMarco notation:")
    add_bullet_p(doc, "Bordered rectangular blocks depicting external producers or consumers of information.", "• External Entities: ")
    add_bullet_p(doc, "Numbered transformation nodes (0.0, 1.0, 4.1) depicting automated computational logic.", "• Processes: ")
    add_bullet_p(doc, "Open-ended rectangular repositories (D1, D2, D3) depicting persistent file and database tables.", "• Data Stores: ")
    add_bullet_p(doc, "Directed, numbered flows (F0.1, F1.1) defining exact payload transfers.", "• Data Flows: ")

    add_heading_2(doc, "4.1 Data Flow Diagrams (DFD)")

    # 4.1.1 Level 0
    add_heading_3(doc, "4.1.1 DFD Level 0 — Context Diagram")
    add_body_p(doc, "The Level 0 Context Diagram establishes the operational boundary of the ExpoAI system, isolating the central processing core from external market data sources, port authorities, and enterprise procurement officers:")

    l0_tbl = doc.add_table(rows=5, cols=1)
    l0_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    l0_tbl.autofit = False
    l0_tbl.columns[0].width = Inches(6.5)

    c0 = l0_tbl.cell(0, 0)
    set_cell_background(c0, "F1F5F9")
    set_cell_borders(c0, left=("single", "18", "475569"), top=("single", "4", "CBD5E1"), bottom=("single", "4", "CBD5E1"), right=("single", "4", "CBD5E1"))
    set_cell_margins(c0, top=45, bottom=45, left=80, right=80)
    p0 = c0.paragraphs[0]
    p0.add_run("[External Entity E1: Chartering Analyst & Procurement Officer]\n").bold = True
    p0.add_run("Generates procurement queries, inputs parcel size (MT), selects destination port (Paradip/Vizag/Chennai), and evaluates delivered landed-cost scenarios.")

    c1 = l0_tbl.cell(1, 0)
    set_cell_background(c1, "FFFFFF")
    set_cell_borders(c1, left=("none", "0", "auto"), top=("none", "0", "auto"), bottom=("none", "0", "auto"), right=("none", "0", "auto"))
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.add_run("│ ▼ [F0.4: Procurement Parameters & Cargo Specifications]\n│ ▲ [F0.5: 6-Month Rolling Forecasts & Prediction Intervals]\n│ ▲ [F0.6: Spot vs 1m vs 3m Landed-Cost Scenarios & Indicative Advice]").font.color.rgb = RGBColor(2, 132, 199)

    c2 = l0_tbl.cell(2, 0)
    set_cell_background(c2, "E0F2FE")
    set_cell_borders(c2, left=("single", "24", "0284C7"), top=("single", "10", "0284C7"), bottom=("single", "10", "0284C7"), right=("single", "10", "0284C7"))
    set_cell_margins(c2, top=60, bottom=60, left=90, right=90)
    p2 = c2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_p2 = p2.add_run("PROCESS 0.0: ExpoAI Bulk Maritime Freight & Landed-Cost Intelligence System\n")
    r_p2.bold = True
    r_p2.font.color.rgb = RGBColor(11, 25, 44)
    p2.add_run("Central System Boundary: Ingests market series, executes walk-forward tournament, performs autoregressive multi-horizon forecasting, and computes deterministic delivered landed costs into East Coast India.")

    c3 = l0_tbl.cell(3, 0)
    set_cell_background(c3, "FFFFFF")
    set_cell_borders(c3, left=("none", "0", "auto"), top=("none", "0", "auto"), bottom=("none", "0", "auto"), right=("none", "0", "auto"))
    p3 = c3.paragraphs[0]
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.add_run("▲ ▲ ▲ [F0.1: Commodity Benchmarks]  │  [F0.2: Deep Sea Freight PPI]  │  [F0.3: Port Handling Tariffs]\n│ │ │").font.color.rgb = RGBColor(2, 132, 199)

    c4 = l0_tbl.cell(4, 0)
    set_cell_background(c4, "F8FAFC")
    set_cell_borders(c4, left=("single", "18", "475569"), top=("single", "4", "CBD5E1"), bottom=("single", "4", "CBD5E1"), right=("single", "4", "CBD5E1"))
    set_cell_margins(c4, top=45, bottom=45, left=80, right=80)
    p4 = c4.paragraphs[0]
    p4.add_run("[External Data Sources & Authorities]\n").bold = True
    p4.add_run("• E2: World Bank Prospects Group (Monthly Pink Sheet FOB/CFR series)\n• E3: US Bureau of Labor Statistics (Monthly Deep Sea Freight PPI PCU483111483111)\n• E4: Major Port Operations & Tariff Context (Paradip, Visakhapatnam, Chennai)")

    p_cap0 = doc.add_paragraph()
    p_cap0.paragraph_format.space_before = Pt(2)
    p_cap0.paragraph_format.space_after = Pt(3)
    p_cap0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_cap0 = p_cap0.add_run("Figure 4.1: DFD Level 0 — Context Diagram for ExpoAI System")
    r_cap0.italic = True
    r_cap0.font.size = Pt(9)

    add_body_p(doc, "Narrative Description: The Level 0 diagram models the boundary between the ExpoAI system and four external entities. The World Bank (E2) and US Bureau of Labor Statistics (E3) supply macro-economic pricing data via monthly batch updates. Port operations (E4) supply handling dues and baseline discharge characteristics. The chartering analyst (E1) initiates procurement inquiries and receives multi-horizon time-series predictions alongside deterministic landed-cost scenarios.")

    f0_headers = ["Flow ID", "Source Entity / Node", "Destination Node", "Data Item / Payload", "Requirement Links"]
    f0_data = [
        ["F0.1", "E2: World Bank", "0.0: ExpoAI", "Monthly Pink Sheet commodity series (Australian coal, SA coal, iron ore, Brent crude)", "FR-INGEST-01"],
        ["F0.2", "E3: US BLS", "0.0: ExpoAI", "Monthly Deep Sea Freight PPI proxy series (pcu483111483111)", "FR-INGEST-01"],
        ["F0.3", "E4: Port Authorities", "0.0: ExpoAI", "Illustrative port handling charges ($4.50, $5.20, $4.80/mt) and drafts", "FR-INGEST-01"],
        ["F0.4", "E1: Chartering Analyst", "0.0: ExpoAI", "Procurement parameters (commodity, parcel MT, port, freight rate, FX)", "FR-PROC-04"],
        ["F0.5", "0.0: ExpoAI", "E1: Chartering Analyst", "6-Month rolling forecasts with central, upper, and lower 95% bounds", "FR-FCAST-03"],
        ["F0.6", "0.0: ExpoAI", "E1: Chartering Analyst", "Comparative delivered landed-cost matrix (0m, 1m, 3m) & indicative advice", "FR-PROC-04"]
    ]
    create_table(doc, f0_headers, f0_data, [Inches(0.8), Inches(1.4), Inches(1.2), Inches(2.2), Inches(0.9)])

    # 4.1.2 Level 1
    add_heading_3(doc, "4.1.2 DFD Level 1 — System Subsystem Decomposition")
    add_body_p(doc, "The Level 1 diagram decomposes Process 0.0 into five interconnected functional subsystems and three persistent data repositories, strictly balancing the external inputs and outputs defined in Level 0:")

    l1_items = [
        ("Subsystem 1.0: Raw Data Ingestion & Transformation Subsystem", "Ingests raw World Bank Excel workbooks and BLS CSV files; cleans, parses, and normalizes date-indexed series.", "E0F2FE", "0284C7"),
        ("Data Store D1: Raw Market File Repositories", "Open-ended storage for raw unparsed Excel and CSV files in data/raw/.", "F1F5F9", "475569", True),
        ("Data Store D2: PostgreSQL 18 Relational Store", "Open-ended storage: commodities, historical_prices, freight_indices, economic_indicators, ports, model_metrics, users, procurement_scenarios.", "DCFCE7", "16A34A", True),
        ("Subsystem 2.0: Model Training & Walk-Forward Tournament Engine", "Executes 13-origin rolling walk-forward backtests across candidate models (ARIMA, SARIMA, Prophet, Naive).", "FEF3C7", "D97706"),
        ("Data Store D3: Serialized Model Artifacts", "Open-ended storage for champion pickle models in data/models/ (freight_proxy/arima.pkl, coal_australia/naive.pkl).", "F3E8FF", "9333EA", True),
        ("Subsystem 3.0: Real-Time Inference & Rolling Forecast Engine", "Loads champion artifacts from D3 and latest prices from D2 to project 1 to 6-month predictions with 95% confidence intervals.", "E0F2FE", "0284C7"),
        ("Subsystem 4.0: Landed-Cost Procurement Optimization Engine", "Combines FOB forecast, freight rate ($/mt), port handling, and FX to compute delivered cost for Spot, 1m, and 3m delivery.", "FEF3C7", "D97706"),
        ("Subsystem 5.0: Async API Gateway & Interactive Dashboard Service", "FastAPI ASGI routes exposing REST endpoints to React SPA; authenticates users via JWT and logs calculations.", "E0F2FE", "0284C7")
    ]

    l1_tbl = doc.add_table(rows=len(l1_items), cols=1)
    l1_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    l1_tbl.autofit = False
    l1_tbl.columns[0].width = Inches(6.5)

    for idx, item in enumerate(l1_items):
        title, desc, bg, bcol = item[0], item[1], item[2], item[3]
        is_store = item[4] if len(item) > 4 else False
        cell = l1_tbl.cell(idx, 0)
        set_cell_background(cell, bg)
        if is_store:
            set_cell_borders(cell, top=("single", "12", bcol), bottom=("single", "12", bcol), left=("none", "0", "auto"), right=("none", "0", "auto"))
        else:
            set_cell_borders(cell, left=("single", "18", bcol), top=("single", "4", "CBD5E1"), bottom=("single", "4", "CBD5E1"), right=("single", "4", "CBD5E1"))
        set_cell_margins(cell, top=40, bottom=40, left=80, right=80)
        p = cell.paragraphs[0]
        r_t = p.add_run(title + "\n")
        r_t.bold = True
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(9)
        r_d = p.add_run(desc)
        r_d.font.name = "Times New Roman"
        r_d.font.size = Pt(8.5)

    p_cap1 = doc.add_paragraph()
    p_cap1.paragraph_format.space_before = Pt(2)
    p_cap1.paragraph_format.space_after = Pt(3)
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_cap1 = p_cap1.add_run("Figure 4.2: DFD Level 1 — System Subsystem Decomposition")
    r_cap1.italic = True
    r_cap1.font.size = Pt(9)

    add_body_p(doc, "Narrative Description: The Level 1 diagram exposes the internal processing pathways of ExpoAI. Raw market data flows into Ingestion (1.0) and persists into PostgreSQL (D2). The Walk-Forward Tournament (2.0) reads historical series from D2, benchmarks models, saves performance metrics back to D2, and writes serialized champions to D3. The Inference Engine (3.0) reads champion artifacts to project forward values. The Landed-Cost Engine (4.0) fuses forecast data with user cargo inputs to generate delivered cost matrices, which are delivered via the API Gateway (5.0) to the analyst.")

    f1_headers = ["Flow ID", "Source Node", "Destination Node", "Data Item / Payload", "Requirement Links"]
    f1_data = [
        ["F1.1", "E2 / E3", "1.0: Ingestion", "Raw Excel Pink Sheet and BLS Freight PPI CSV", "FR-INGEST-01"],
        ["F1.2", "1.0: Ingestion", "D1: File Store", "Archived raw source files", "FR-INGEST-01"],
        ["F1.3", "1.0: Ingestion", "D2: PostgreSQL", "Cleaned historical price series (1,998 commodity rows, 461 PPI rows)", "FR-INGEST-01"],
        ["F1.4", "D2: PostgreSQL", "2.0: Tournament", "Historical time series for 13 rolling walk-forward folds", "FR-EVAL-02"],
        ["F1.5", "2.0: Tournament", "D3: Model Store", "Serialized champion model artifacts (.pkl)", "FR-EVAL-02"],
        ["F1.6", "2.0: Tournament", "D2: PostgreSQL", "Evaluation metrics (MAE, RMSE, MAPE across 1m, 3m, 6m horizons)", "FR-EVAL-02"],
        ["F1.7", "D3: Model Store", "3.0: Inference", "Production champion model artifacts", "FR-FCAST-03"],
        ["F1.8", "D2: PostgreSQL", "3.0: Inference", "Latest trailing actual prices for autoregressive step anchoring", "FR-FCAST-03"],
        ["F1.9", "3.0: Inference", "5.0: API Gateway", "Multi-horizon predictions with 95% confidence bands", "FR-FCAST-03"],
        ["F1.10", "E1: Analyst", "5.0: API Gateway", "Procurement calculation parameters (commodity, port, parcel MT, freight)", "FR-PROC-04"],
        ["F1.11", "5.0: API Gateway", "4.0: Procurement", "Validated cargo specifications and pricing inputs", "FR-PROC-04"],
        ["F1.12", "D2: PostgreSQL", "4.0: Procurement", "Default port discharge handling charges and draft constraints", "FR-PROC-04"],
        ["F1.13", "4.0: Procurement", "5.0: API Gateway", "Computed landed-cost scenarios (Spot, 1m, 3m) & delta advice", "FR-PROC-04"],
        ["F1.14", "4.0: Procurement", "D2: PostgreSQL", "Audit log record of executed calculation", "FR-AUTH-05"],
        ["F1.15", "5.0: API Gateway", "E1: Analyst", "Interactive visual dashboard updates and JSON API responses", "FR-PROC-04"]
    ]
    create_table(doc, f1_headers, f1_data, [Inches(0.8), Inches(1.3), Inches(1.3), Inches(2.2), Inches(0.9)])

    # 4.1.3 Level 2.1
    add_heading_3(doc, "4.1.3 DFD Level 2.1 — Landed-Cost Procurement Optimization Engine (Process 4.0)")
    add_body_p(doc, "The Level 2.1 diagram decomposes Process 4.0 into its internal operational steps:")

    p4_steps = [
        ("Process 4.1: Cargo & Port Parameter Validation", "Validates parcel size (> 0 MT), destination port code (INPRT, INVTZ, INMAA), and user freight rate ($/mt).", "E0F2FE", "0284C7"),
        ("Process 4.2: Forecast Retrieval & Pricing Interpolation", "Fetches current spot price and forward commodity predictions for 1m and 3m horizons with 95% confidence bounds.", "FEF3C7", "D97706"),
        ("Process 4.3: Delivered Component Cost Computation", "Calculates FOB value (Q * P_fob), ocean freight (Q * R_freight), port handling (Q * C_handling), and insurance/dues.", "E0F2FE", "0284C7"),
        ("Process 4.4: Forward Arbitrage & Delta Evaluation", "Compares Spot delivered cost against 1m and 3m forward delivery scenarios, computing dollar and percentage deltas.", "FEF3C7", "D97706"),
        ("Process 4.5: Indicative Advice Synthesis & Audit Logging", "Generates human-readable procurement guidance and writes persistent calculation audit entry to D2.", "F0FDF4", "16A34A")
    ]

    p4_tbl = doc.add_table(rows=len(p4_steps), cols=1)
    p4_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    p4_tbl.autofit = False
    p4_tbl.columns[0].width = Inches(6.5)

    for idx, (title, desc, bg, bcol) in enumerate(p4_steps):
        cell = p4_tbl.cell(idx, 0)
        set_cell_background(cell, bg)
        set_cell_borders(cell, left=("single", "18", bcol), top=("single", "4", "CBD5E1"), bottom=("single", "4", "CBD5E1"), right=("single", "4", "CBD5E1"))
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)
        p = cell.paragraphs[0]
        r_t = p.add_run(title + "\n")
        r_t.bold = True
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(9)
        r_d = p.add_run(desc)
        r_d.font.name = "Times New Roman"
        r_d.font.size = Pt(8.5)

    p_cap2 = doc.add_paragraph()
    p_cap2.paragraph_format.space_before = Pt(2)
    p_cap2.paragraph_format.space_after = Pt(3)
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_cap2 = p_cap2.add_run("Figure 4.3: DFD Level 2.1 — Detailed Data Flow for Landed-Cost Procurement (Process 4.0)")
    r_cap2.italic = True
    r_cap2.font.size = Pt(9)

    add_body_p(doc, "Narrative Description: Process 4.0 validates input parameters (4.1), integrates commodity price forecasts (4.2), computes the deterministic component cost breakdown (4.3), calculates delivery arbitrage deltas (4.4), and outputs the completed scenario analysis alongside persistent audit logging (4.5).")

    f4_headers = ["Flow ID", "Source Node", "Destination Node", "Data Item / Description", "Requirement Links"]
    f4_data = [
        ["F4.1", "5.0: API Gateway", "4.1: Validation", "Raw cargo specifications and freight parameters", "FR-PROC-04"],
        ["F4.2", "4.1: Validation", "4.2: Forecast Retrieval", "Validated commodity code and horizon parameters", "FR-PROC-04"],
        ["F4.3", "3.0: Inference", "4.2: Forecast Retrieval", "Point forecasts and 95% confidence intervals (0m, 1m, 3m)", "FR-PROC-04"],
        ["F4.4", "4.2: Forecast Retrieval", "4.3: Component Compute", "Interpolated commodity prices and cargo parcel size", "FR-PROC-04"],
        ["F4.5", "D2: PostgreSQL", "4.3: Component Compute", "Port handling tariff defaults ($4.50, $5.20, $4.80/mt)", "FR-PROC-04"],
        ["F4.6", "4.3: Component Compute", "4.4: Arbitrage", "Delivered cost breakdown for Spot, 1m, and 3m horizons", "FR-PROC-04"],
        ["F4.7", "4.4: Arbitrage", "4.5: Advice & Audit", "Scenario deltas and forward variance indicators", "FR-PROC-04"],
        ["F4.8", "4.5: Advice & Audit", "D2: PostgreSQL", "Calculation audit record (user, port, commodity, total cost)", "FR-AUTH-05"]
    ]
    create_table(doc, f4_headers, f4_data, [Inches(0.8), Inches(1.3), Inches(1.4), Inches(2.1), Inches(0.9)])

    # 4.1.4 Level 2.2
    add_heading_3(doc, "4.1.4 DFD Level 2.2 — Real-Time Time Series Inference Engine (Process 3.0)")
    add_body_p(doc, "The Level 2.2 diagram details the internal projection pipeline of Process 3.0:")

    p3_steps = [
        ("Process 3.1: Forecast Parameter Ingestion", "Parses target series key (freight_proxy, coal_australia) and horizon step count (1 to 6 months).", "E0F2FE", "0284C7"),
        ("Process 3.2: Artifact Deserialization & Verification", "Loads production champion model from D3 (data/models/); validates model integrity and parameter compatibility.", "F3E8FF", "9333EA"),
        ("Process 3.3: Historical Anchor Alignment", "Retrieves latest verified monthly prices from D2 to serve as the initial condition for autoregressive forecasting.", "F1F5F9", "475569"),
        ("Process 3.4: Multi-Step Forward Extrapolation", "Executes autoregressive projection across specified horizon months (1m through 6m).", "FEF3C7", "D97706"),
        ("Process 3.5: Prediction Interval Construction & Formatting", "Applies 95% forecast error variance to construct lower and upper confidence bands; formats JSON payload.", "E0F2FE", "0284C7")
    ]

    p3_tbl = doc.add_table(rows=len(p3_steps), cols=1)
    p3_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    p3_tbl.autofit = False
    p3_tbl.columns[0].width = Inches(6.5)

    for idx, (title, desc, bg, bcol) in enumerate(p3_steps):
        cell = p3_tbl.cell(idx, 0)
        set_cell_background(cell, bg)
        set_cell_borders(cell, left=("single", "18", bcol), top=("single", "4", "CBD5E1"), bottom=("single", "4", "CBD5E1"), right=("single", "4", "CBD5E1"))
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)
        p = cell.paragraphs[0]
        r_t = p.add_run(title + "\n")
        r_t.bold = True
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(9)
        r_d = p.add_run(desc)
        r_d.font.name = "Times New Roman"
        r_d.font.size = Pt(8.5)

    p_cap3 = doc.add_paragraph()
    p_cap3.paragraph_format.space_before = Pt(2)
    p_cap3.paragraph_format.space_after = Pt(3)
    p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_cap3 = p_cap3.add_run("Figure 4.4: DFD Level 2.2 — Detailed Data Flow for Time Series Inference (Process 3.0)")
    r_cap3.italic = True
    r_cap3.font.size = Pt(9)

    add_body_p(doc, "Narrative Description: Process 3.0 receives inference requests (3.1), dynamically deserializes the champion model artifact (3.2), anchors against the latest historical observations (3.3), executes multi-step recursive projection (3.4), and constructs 95% confidence intervals before formatting the response (3.5).")

    f3_headers = ["Flow ID", "Source Node", "Destination Node", "Data Item / Description", "Requirement Links"]
    f3_data = [
        ["F3.1", "5.0: API Gateway", "3.1: Ingestion", "Target key and horizon step parameters", "FR-FCAST-03"],
        ["F3.2", "D3: Model Store", "3.2: Artifact Load", "Champion model parameters and fitted state", "FR-FCAST-03"],
        ["F3.3", "D2: PostgreSQL", "3.3: Anchor", "Latest trailing historical actual observation", "FR-FCAST-03"],
        ["F3.4", "3.3: Anchor", "3.4: Extrapolation", "Aligned historical time series series", "FR-FCAST-03"],
        ["F3.5", "3.4: Extrapolation", "3.5: Intervals", "Raw central point predictions for 1m to 6m", "FR-FCAST-03"],
        ["F3.6", "3.5: Intervals", "5.0: API Gateway", "Structured forecast package with 95% prediction intervals", "FR-FCAST-03"]
    ]
    create_table(doc, f3_headers, f3_data, [Inches(0.8), Inches(1.3), Inches(1.4), Inches(2.1), Inches(0.9)])

    # SECTIONS 5 TO 11
    print("Writing Sections 5 to 11: Academic & Industrial Proofs (Placeholders)...")
    add_heading_1(doc, "5. Github link")
    add_callout(doc, "Repository URL: https://github.com/[STUDENT_USERNAME]/ExpoAI\n"
                     "Branch: main | Commit SHA: [VERIFIED_COMMIT_HASH]\n"
                     "Contains: FastAPI backend services, PostgreSQL seed migrations, ML walk-forward tournament, and React frontend SPA.",
                title="CODE REPOSITORY PLACEHOLDER", color="0284C7")

    add_heading_1(doc, "6. DEPLOYED LINK")
    add_callout(doc, "• Production Web Dashboard: https://expoai.[DOMAIN_OR_HOST].app\n"
                     "• Interactive OpenAPI (Swagger) Documentation: https://api.expoai.[DOMAIN_OR_HOST].app/docs\n"
                     "• Target Cloud Environment: AWS ECS / Render / Railway / Google Cloud Run",
                title="DEPLOYED APPLICATION PLACEHOLDER", color="0284C7")

    add_heading_1(doc, "7. CLIENT APPROVAL PROOF")
    add_callout(doc, "Partner Organization: [e.g. Paradip International Cargo Terminal / Private Bulk Chartering Desk]\n"
                     "Signatory: [Client Executive Name / Head of Chartering]\n"
                     "Acceptance Date: [DD-MM-YYYY] | Reference ID: [REF-DOC-2026-XXXX]\n"
                     "Status: [Pending Manual Attachment of Signed Sign-Off Letter]",
                title="CLIENT APPROVAL PLACEHOLDER", color="D97706")

    add_heading_1(doc, "8. CLIENT LOCATION PROOF")
    add_callout(doc, "Commercial Operating Address: [Commercial Enclave, Port City, State, PIN]\n"
                     "Verification Document Type: [Trade License / Port Terminal Lease Agreement / Geo-Tagged Facility Photograph]\n"
                     "Status: [Pending Manual Attachment of Address Verification Document]",
                title="CLIENT LOCATION PLACEHOLDER", color="D97706")

    add_heading_1(doc, "9. TRANSACTION ID PROOF")
    add_callout(doc, "Transaction Reference ID: [TXN_REF_XXXXXXXXXXXX]\n"
                     "Payment Gateway / Bank Reference: [UPI / NEFT / University ERP Reference]\n"
                     "Timestamp: [DD-MM-YYYY HH:MM:SS IST] | Remitter: [Student / Organization Name]\n"
                     "Status: [Pending Manual Entry of Payment Reference]",
                title="TRANSACTION REFERENCE PLACEHOLDER", color="D97706")

    add_heading_1(doc, "10. EMAIL ACKNOWLEDGEMENT")
    add_callout(doc, "From: [client.evaluator@maritime-enterprise.com]\n"
                     "To: [student.team@university.edu.in]\n"
                     "Subject: Acknowledgement of Continuous Assessment 3 Deliverable — ExpoAI\n"
                     "Transmission Date: [DD-MM-YYYY HH:MM IST]\n"
                     "Status: [Pending Manual Insertion of Email Screenshot / Header Record]",
                title="EMAIL ACKNOWLEDGEMENT PLACEHOLDER", color="0284C7")

    add_heading_1(doc, "11. GST No")
    add_callout(doc, "Statutory GSTIN: [21AAAAA0000A1Z5 - 15-Digit Alphanumeric Placeholder]\n"
                     "Legal Entity Name: [Registered Commercial Entity Name]\n"
                     "Tax Jurisdiction: [State / Central CBIC Jurisdiction]\n"
                     "Status: [Pending Manual Entry of Valid GSTIN]",
                title="STATUTORY GSTIN PLACEHOLDER", color="D97706")

    # APPENDICES
    print("Writing Appendices A.1 & A.2...")
    doc.add_page_break()
    add_heading_1(doc, "A. Appendices")
    add_body_p(doc, "The appendices present empirical benchmark data, model tournament results, mathematical definitions, and landed-cost calculation methodologies supporting this Software Requirements Specification.")

    add_heading_2(doc, "A.1 Empirical Model Evaluation Tournament Results")
    add_body_p(doc, "All forecasting models deployed in ExpoAI are subjected to an empirical walk-forward evaluation tournament across 13 rolling historical origins (spanning April 2025 to April 2026). Candidate models are evaluated across 1-month, 3-month, and 6-month out-of-sample forecast horizons. Every model is benchmarked directly against the Naive Random Walk baseline.")

    add_heading_3(doc, "A.1.1 Production Model Selection Rule")
    add_callout(doc, "MODEL CHAMPION SELECTION POLICY:\n"
                     "1. Production Champion Criterion: The candidate model achieving the lowest Overall Root Mean Squared Error (RMSE) across all rolling test folds is designated as the production champion.\n"
                     "2. Benchmark Against Naive Baseline: If an econometric or machine learning model fails to outperform the Naive Random Walk baseline (Overall RMSE > Naive RMSE), the Naive model is selected for production deployment.\n"
                     "3. Market Arbitrage Rationale: Australian thermal coal spot prices exhibit near-martingale properties where current spot price is the minimum-variance predictor of future price. Consequently, sophisticated autoregressive and neural models overfit historical noise and fail to beat the random walk baseline.",
                title="EMPIRICAL SELECTION RULE & ECONOMIC JUSTIFICATION", color="16A34A")

    add_heading_3(doc, "A.1.2 Freight Index Proxy Tournament Results (freight_proxy)")
    add_body_p(doc, "Target Series: US Deep Sea Freight Producer Price Index (BLS Series PCU483111483111, Base Dec 1988 = 100). Selected Champion: ARIMA (Beats Naive RMSE: True, -0.54% error reduction).")

    f_headers = ["Candidate Model", "Overall MAE", "Overall RMSE", "Overall MAPE (%)", "Error Std", "1m RMSE", "3m RMSE", "6m RMSE", "vs Naive RMSE", "Selection Status"]
    f_data = [
        ["naive", "34.6576", "45.4473", "7.24%", "29.5894", "15.0555", "31.8039", "71.9941", "Baseline", "Benchmark"],
        ["arima", "34.6959", "45.2036", "7.27%", "29.1627", "16.0690", "31.6323", "71.5856", "-0.54%", "CHAMPION"],
        ["sarima", "36.5585", "47.0951", "7.68%", "29.8810", "15.3265", "33.5436", "73.9438", "+3.63%", "Rejected"],
        ["prophet", "36.6759", "45.3744", "8.18%", "26.8884", "37.2552", "40.7338", "57.0163", "-0.16%", "Runner-Up"]
    ]
    create_table(doc, f_headers, f_data, [Inches(0.9), Inches(0.8), Inches(0.8), Inches(0.8), Inches(0.8), Inches(0.6), Inches(0.6), Inches(0.6), Inches(0.8), Inches(0.8)])

    add_heading_3(doc, "A.1.3 Australian Thermal Coal Tournament Results (coal_australia)")
    add_body_p(doc, "Target Series: Coal, Australian (6,000 kcal/kg, FOB Newcastle/Port Kembla, USD/metric tonne). Selected Champion: Naive Random Walk (Beats Naive RMSE: False; econometric models overfit spot market noise).")

    c_headers = ["Candidate Model", "Overall MAE", "Overall RMSE", "Overall MAPE (%)", "Error Std", "1m RMSE", "3m RMSE", "6m RMSE", "vs Naive RMSE", "Selection Status"]
    c_data = [
        ["naive", "10.4846", "14.0376", "8.16%", "9.3947", "7.5369", "12.6677", "18.8660", "Baseline", "CHAMPION"],
        ["arima", "11.5133", "14.6377", "9.09%", "9.0977", "7.8832", "13.4943", "19.0384", "+4.27%", "Rejected"],
        ["sarima", "12.0757", "15.4318", "9.53%", "9.6704", "7.9038", "14.1885", "20.1901", "+9.93%", "Rejected"],
        ["prophet", "42.6372", "45.3705", "36.86%", "15.6103", "49.1365", "46.2485", "40.5822", "+223.21%", "Rejected"]
    ]
    create_table(doc, c_headers, c_data, [Inches(0.9), Inches(0.8), Inches(0.8), Inches(0.8), Inches(0.8), Inches(0.6), Inches(0.6), Inches(0.6), Inches(0.8), Inches(0.8)])

    # A.2
    add_heading_2(doc, "A.2 Landed-Cost Calculation Methodology & Economic Decision Matrix")
    add_body_p(doc, "The ExpoAI deterministic procurement engine calculates total delivered cargo cost into East Coast India ports using standard maritime freight accounting principles.")

    add_heading_3(doc, "A.2.1 Mathematical Formula Specification")
    add_body_p(doc, "For cargo parcel size Q (metric tonnes), delivered to destination port p, with ocean freight rate R_freight ($/tonne), discharge handling fee C_handling ($/tonne), ancillary dues/insurance C_other (USD), and exchange rate FX (USD to INR):")
    add_bullet_p(doc, "FOB_Cargo_USD = Q * P_fob (P_fob is the benchmark commodity price in USD/mt)", "1. FOB Cargo Purchase Cost: ")
    add_bullet_p(doc, "Freight_USD = Q * R_freight (R_freight is the vessel charter rate in USD/tonne)", "2. Ocean Freight Cost: ")
    add_bullet_p(doc, "Handling_USD = Q * C_handling (C_handling is the port discharge handling tariff in USD/tonne)", "3. Port Discharge Handling Cost: ")
    add_bullet_p(doc, "Total_Landed_USD = FOB_Cargo_USD + Freight_USD + Handling_USD + C_other", "4. Total Delivered Landed Cost (USD): ")
    add_bullet_p(doc, "Total_Landed_INR = Total_Landed_USD * FX", "5. Total Delivered Landed Cost (INR): ")

    add_heading_3(doc, "A.2.2 Freight Rate vs Freight Index Disambiguation")
    add_callout(doc, "CRITICAL MARITIME ACCOUNTING DISTINCTION:\n"
                     "• Ocean Freight Rate ($/tonne): Represents the actual commercial freight cost paid to vessel shipowners for ocean carriage from load port to destination discharge port, denominated strictly in US Dollars per metric tonne ($/mt).\n"
                     "• BLS Deep Sea Freight PPI (Index Points): Represents a dimensionless economic index tracking historical shipping inflation relative to base period December 1988 = 100. The index indicates rate momentum and macro cycle direction, but is NEVER silently converted or substituted for per-tonne dollar freight rates.",
                title="FREIGHT RATE UNIT DISAMBIGUATION", color="0284C7")

    add_heading_3(doc, "A.2.3 Economic Decision Logic & Indicative Advice")
    add_body_p(doc, "The procurement planner evaluates forward delivery arbitrage by computing the dollar delta between forward delivery scenarios (1-Month and 3-Month horizons) and current Spot (0-Month) procurement:")
    add_bullet_p(doc, "Delta_USD = Landed_Cost_Forward - Landed_Cost_Spot", "• Dollar Delta: ")
    add_bullet_p(doc, "Delta_Pct = (Delta_USD / Landed_Cost_Spot) * 100", "• Percentage Delta: ")
    add_body_p(doc, "Decision Rules:")
    add_bullet_p(doc, "If Delta_USD is negative and exceeds 2.0% of spot cost, the system generates indicative advice highlighting a favorable forward buying window, recommending evaluation of deferred chartering fixtures.", "1. Favorable Forward Timing: ")
    add_bullet_p(doc, "If Delta_USD is positive (forward landed cost exceeds spot), the system indicates upward price pressure, advising procurement officers to secure spot or near-term parcels.", "2. Favorable Spot Timing: ")
    add_bullet_p(doc, "All generated advice is explicitly designated as indicative decision support. Commercial execution remains the sole responsibility of the chartering team.", "3. Indicative Disclaimer: ")

    print(f"Saving final assembled SRS to: {output_path}")
    doc.save(output_path)
    print("Successfully built ExpoAI_SRS_Final.docx!")

if __name__ == "__main__":
    build_final_srs()
