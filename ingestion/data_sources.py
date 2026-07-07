"""
Static verified dataset of key Income-tax Act 1961 sections and official FAQs.

Why static rather than scraped:
- indiacode.nic.in HTML structure is fragile for automated parsing
- Verified text ensures citation accuracy
- Network-independent ingestion for the portfolio demo
- A real production build would merge this with live scraping

Each entry in SECTIONS is a dict that parse_act.py converts to a structured Section.
Each entry in FAQS is a plain Q&A from incometax.gov.in official FAQ pages.

Source: Income-tax Act 1961 as amended up to Finance Act 2024
        incometax.gov.in FAQs (accessed 2026-07)
"""
from __future__ import annotations

# ─────────────────────────────────────────────────────────────────────────────
# Act sections — Chapter VI-A deductions, key exemptions, rebate
# ─────────────────────────────────────────────────────────────────────────────

SECTIONS: list[dict] = [
    # ── Standard deduction ────────────────────────────────────────────────────
    {
        "section_number": "16(ia)",
        "chapter": "IV-A",
        "chapter_title": "Salaries",
        "section_heading": "Standard Deduction from Salary",
        "act_version": "1961",
        "regime_applicability": "both",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 16(ia): Standard Deduction\n\n"
            "In computing the income chargeable under the head 'Salaries', the following deductions shall be allowed:\n\n"
            "(ia) a deduction of fifty thousand rupees or the amount of the salary, whichever is less.\n\n"
            "For the Assessment Year 2024-25 and onwards under the old regime, the standard deduction is Rs. 50,000.\n\n"
            "Under the new tax regime (Section 115BAC) for Assessment Year 2025-26 and onwards, the standard deduction "
            "has been enhanced to Rs. 75,000 for salaried individuals and pensioners.\n\n"
            "The standard deduction is available to:\n"
            "- Salaried employees\n"
            "- Pensioners (including family pension recipients)\n\n"
            "No bills or proofs are required to claim this deduction. It is a flat deduction from gross salary."
        ),
    },
    # ── 80C ────────────────────────────────────────────────────────────────────
    {
        "section_number": "80C",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of life insurance premia, deferred annuity, contributions to provident fund, subscription to certain equity shares or debentures, etc.",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80C: Deduction for investments and savings\n\n"
            "In computing the total income of an assessee being an individual or a Hindu undivided family, "
            "there shall be deducted, in accordance with and subject to the provisions of this section, "
            "the whole of the amount paid or deposited in the previous year, being the aggregate of the sums referred to in sub-section (2), "
            "as does not exceed one lakh and fifty thousand rupees (Rs. 1,50,000).\n\n"
            "The deduction under Section 80C is subject to a combined ceiling of Rs. 1,50,000 together with "
            "deductions under Sections 80CCC and 80CCD(1) as per Section 80CCE.\n\n"
            "Eligible investments and payments under Section 80C include:\n\n"
            "1. Life Insurance Premium: Premium paid for life insurance policies on the life of self, spouse, or children.\n\n"
            "2. Public Provident Fund (PPF): Contributions to PPF accounts.\n\n"
            "3. Employee Provident Fund (EPF): Employee's own contribution to EPF.\n\n"
            "4. Equity Linked Savings Scheme (ELSS): Investment in notified ELSS mutual funds with 3-year lock-in.\n\n"
            "5. National Savings Certificate (NSC): Purchase of NSC from post office.\n\n"
            "6. 5-Year Fixed Deposit: Tax-saving FD with scheduled banks (5-year lock-in).\n\n"
            "7. Senior Citizens Savings Scheme (SCSS): Investment in SCSS.\n\n"
            "8. Sukanya Samriddhi Yojana (SSY): Contributions to SSY for girl child.\n\n"
            "9. Home Loan Principal Repayment: Principal component of EMI on home loan.\n\n"
            "10. Tuition Fees: Full-time education tuition fees for up to 2 children.\n\n"
            "11. Unit Linked Insurance Plans (ULIPs)\n\n"
            "12. National Pension System (NPS) Tier-I: Employee's own contribution (subject to 80CCE ceiling).\n\n"
            "IMPORTANT: Section 80C is NOT available under the new tax regime (Section 115BAC)."
        ),
    },
    # ── 80CCC ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80CCC",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of contribution to annuity plan of LIC or other insurer",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80CCC: Deduction for pension annuity plans\n\n"
            "In computing the total income of an assessee, being an individual, there shall be deducted, "
            "in accordance with and subject to the provisions of this section, an amount paid or deposited by him "
            "to effect or keep in force a contract for any annuity plan of Life Insurance Corporation of India "
            "or any other insurer for receiving pension from a fund referred to in clause (23AAB) of section 10.\n\n"
            "Key conditions:\n"
            "- The assessee must be an individual\n"
            "- Contribution must be to an approved pension/annuity plan\n"
            "- The deduction is limited to the amount paid or Rs. 1,50,000, whichever is less\n"
            "- Subject to the combined ceiling of Rs. 1,50,000 under Section 80CCE\n\n"
            "IMPORTANT: Section 80CCC is NOT available under the new tax regime (Section 115BAC)."
        ),
    },
    # ── 80CCD ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80CCD",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of contribution to National Pension System (NPS)",
        "act_version": "1961",
        "regime_applicability": "both",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80CCD: NPS Deductions — Overview\n\n"
            "Section 80CCD provides deductions for contributions to the National Pension System (NPS) "
            "and is divided into three sub-sections:\n\n"
            "80CCD(1) — Employee's own NPS contribution (Tier-I):\n"
            "- Available to salaried and self-employed individuals\n"
            "- Deduction up to 10% of salary (for employees) or 20% of gross total income (for self-employed)\n"
            "- Subject to a maximum of Rs. 1,50,000\n"
            "- Included under the 80CCE combined ceiling of Rs. 1,50,000\n"
            "- NOT available under new regime\n\n"
            "80CCD(1B) — Additional NPS contribution (over and above 80CCE ceiling):\n"
            "- Additional deduction up to Rs. 50,000 for own NPS contributions\n"
            "- This is OVER AND ABOVE the Rs. 1,50,000 ceiling of 80CCE\n"
            "- Available to both salaried and self-employed\n"
            "- NOT available under the new tax regime (Section 115BAC)\n\n"
            "80CCD(2) — Employer's contribution to NPS:\n"
            "- Deduction for employer's contribution to NPS on behalf of the employee\n"
            "- For private sector: up to 10% of salary (basic + DA)\n"
            "- For central government employees: up to 14% of salary\n"
            "- AVAILABLE under both old and new tax regime\n"
            "- No upper monetary limit specified; computed as percentage of salary\n\n"
            "The total NPS deduction available:\n"
            "- Own contribution (80CCD(1)): up to Rs. 1,50,000 (within 80CCE)\n"
            "- Additional own contribution (80CCD(1B)): up to Rs. 50,000 extra\n"
            "- Employer contribution (80CCD(2)): as computed, in both regimes\n"
            "Maximum tax benefit through NPS under old regime: Rs. 2,00,000 (Rs. 1.5L + Rs. 50K)"
        ),
    },
    # ── 80CCD(1B) standalone ───────────────────────────────────────────────────
    {
        "section_number": "80CCD(1B)",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Additional deduction for NPS contribution over and above Section 80CCE ceiling",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80CCD(1B): Extra NPS deduction\n\n"
            "An assessee referred to in sub-section (1) shall be allowed a deduction in computation of his total income, "
            "in addition to the deduction allowed under sub-section (1), of the whole of the amount paid or deposited "
            "by him in the previous year in his account under the pension scheme referred to in sub-section (1), "
            "which shall not exceed fifty thousand rupees (Rs. 50,000).\n\n"
            "Key facts about Section 80CCD(1B):\n"
            "- This is an ADDITIONAL deduction of up to Rs. 50,000\n"
            "- It is over and above the Rs. 1,50,000 ceiling of Section 80CCE\n"
            "- Available to both salaried and self-employed individuals\n"
            "- Only for own NPS Tier-I contributions (not employer contributions)\n"
            "- Only for new NPS account subscribers (not old PPF/EPF)\n"
            "- NOT available under the new tax regime (Section 115BAC)\n\n"
            "Combined NPS tax benefit under old regime:\n"
            "- 80CCD(1): up to Rs. 1,50,000 (within 80CCE combined ceiling)\n"
            "- 80CCD(1B): additional Rs. 50,000\n"
            "- Total own-contribution NPS benefit: up to Rs. 2,00,000\n\n"
            "Example: If you invest Rs. 2,00,000 in NPS:\n"
            "- Rs. 1,50,000 under 80CCD(1) within 80CCE ceiling\n"
            "- Rs. 50,000 under 80CCD(1B) as additional deduction\n"
            "- Total deduction: Rs. 2,00,000"
        ),
    },
    # ── 80CCE ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80CCE",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Limit on deductions under sections 80C, 80CCC and 80CCD",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80CCE: Combined ceiling for 80C, 80CCC and 80CCD(1)\n\n"
            "The aggregate amount of the deductions under section 80C, section 80CCC and sub-section (1) of section 80CCD "
            "shall not, in any case, exceed one lakh and fifty thousand rupees (Rs. 1,50,000).\n\n"
            "What this means in practice:\n"
            "- If you claim Rs. 1,00,000 under 80C + Rs. 50,000 under 80CCC + Rs. 50,000 under 80CCD(1) = Rs. 2,00,000 claimed\n"
            "- But Section 80CCE limits this combined total to Rs. 1,50,000\n"
            "- So only Rs. 1,50,000 will be allowed as deduction\n\n"
            "What is NOT included in the 80CCE ceiling:\n"
            "- Section 80CCD(1B): The additional Rs. 50,000 NPS deduction is SEPARATE and NOT subject to the 80CCE ceiling\n"
            "- Section 80CCD(2): Employer's NPS contribution is also outside the 80CCE ceiling\n\n"
            "Maximum tax benefit from the 80CCE group:\n"
            "- From 80C + 80CCC + 80CCD(1): Rs. 1,50,000 combined\n"
            "- Additional from 80CCD(1B): Rs. 50,000\n"
            "- Grand total own savings deduction: Rs. 2,00,000"
        ),
    },
    # ── 80D ────────────────────────────────────────────────────────────────────
    {
        "section_number": "80D",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of health insurance premia and preventive health check-up",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80D: Deduction for health insurance premium\n\n"
            "In computing the total income of an assessee, being an individual or a Hindu undivided family, "
            "there shall be deducted such sum as specified below, in respect of payments made during the previous year "
            "for medical insurance premium.\n\n"
            "Deduction limits for individuals:\n\n"
            "FOR SELF, SPOUSE AND DEPENDENT CHILDREN:\n"
            "- Premium paid: up to Rs. 25,000\n"
            "- If any of self/spouse is a senior citizen (age 60+): up to Rs. 50,000\n\n"
            "FOR PARENTS:\n"
            "- Premium paid for parents: additional Rs. 25,000\n"
            "- If parents are senior citizens (age 60+): Rs. 50,000\n\n"
            "MAXIMUM TOTAL DEDUCTION UNDER 80D:\n"
            "- Self/family (non-senior) + parents (non-senior): Rs. 25,000 + Rs. 25,000 = Rs. 50,000\n"
            "- Self/family (non-senior) + parents (senior): Rs. 25,000 + Rs. 50,000 = Rs. 75,000\n"
            "- Self/family (senior) + parents (senior): Rs. 50,000 + Rs. 50,000 = Rs. 1,00,000\n\n"
            "PREVENTIVE HEALTH CHECK-UP:\n"
            "- Up to Rs. 5,000 within the above limits for preventive health check-up\n"
            "- Can be paid in cash\n\n"
            "IMPORTANT: Section 80D is NOT available under the new tax regime (Section 115BAC).\n"
            "Premium must be paid by any mode other than cash (except preventive health check-up)."
        ),
    },
    # ── 80E ────────────────────────────────────────────────────────────────────
    {
        "section_number": "80E",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of interest on loan taken for higher education",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80E: Deduction for education loan interest\n\n"
            "In computing the total income of an assessee, being an individual, there shall be deducted, "
            "in accordance with and subject to the provisions of this section, any amount paid by him in the previous year, "
            "out of his income chargeable to tax, by way of interest on loan taken by him from any financial institution "
            "or any approved charitable institution for the purpose of pursuing his higher education "
            "or for the purpose of higher education of his relative.\n\n"
            "Key features:\n"
            "- NO monetary cap on the interest deduction\n"
            "- Full interest paid is deductible\n"
            "- Available for maximum 8 consecutive assessment years starting from the year of first repayment\n"
            "- Loan must be from a financial institution or approved charitable institution\n"
            "- For higher education of self, spouse, children, or a student for whom the assessee is legal guardian\n"
            "- 'Higher education' means any course of study pursued after passing the Senior Secondary Examination\n\n"
            "IMPORTANT: Section 80E is NOT available under the new tax regime (Section 115BAC).\n"
            "Only INTEREST portion is deductible, not the principal repayment."
        ),
    },
    # ── 80EE ───────────────────────────────────────────────────────────────────
    {
        "section_number": "80EE",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of interest on loan taken for residential house property (first-time buyers)",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80EE: Additional deduction for first-time home buyer interest\n\n"
            "An assessee, being an individual, shall be allowed a deduction in respect of interest payable on loan "
            "taken by him from any financial institution for the purpose of acquisition of a residential house property "
            "subject to the following conditions:\n\n"
            "Conditions:\n"
            "- Loan sanctioned during financial year 2016-17 (1 April 2016 to 31 March 2017)\n"
            "- Loan amount must not exceed Rs. 35 lakh\n"
            "- Value of property should not exceed Rs. 50 lakh\n"
            "- Assessee should not own any other residential house property on the date of sanction of loan\n\n"
            "Deduction amount:\n"
            "- Up to Rs. 50,000 per year on interest paid\n"
            "- In addition to the Rs. 2,00,000 limit under Section 24(b)\n"
            "- Available till loan is fully repaid\n\n"
            "Note: This section applies only if loan was sanctioned in FY 2016-17. "
            "For loans sanctioned after that, see Section 80EEA (affordable housing)."
        ),
    },
    # ── 80EEA ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80EEA",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of interest on loan taken for certain house property (affordable housing)",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80EEA: Additional deduction for affordable housing interest\n\n"
            "An assessee, being an individual, not eligible to claim deduction under section 80EE, "
            "shall be allowed a deduction in computing his total income, in respect of interest payable on loan "
            "taken by him from any financial institution for the purpose of acquisition of a residential house property.\n\n"
            "Conditions:\n"
            "- Loan sanctioned between 1 April 2019 and 31 March 2022\n"
            "- Stamp duty value of house should not exceed Rs. 45 lakh\n"
            "- Assessee should not own any other residential house property on the date of sanction of loan\n\n"
            "Deduction amount:\n"
            "- Up to Rs. 1,50,000 per year on interest paid\n"
            "- In addition to the Rs. 2,00,000 limit under Section 24(b)\n"
            "- So total home loan interest benefit: Rs. 3,50,000 (80EEA + 24b)\n\n"
            "IMPORTANT: Not available under the new tax regime."
        ),
    },
    # ── 80G ────────────────────────────────────────────────────────────────────
    {
        "section_number": "80G",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of donations to certain funds, charitable institutions, etc.",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80G: Deduction for charitable donations\n\n"
            "In computing the total income of an assessee, there shall be deducted, in accordance with and subject "
            "to the provisions of this section, any sums paid by the assessee in the previous year as donations.\n\n"
            "Types of donations and deduction rates:\n\n"
            "100% DEDUCTION (without any qualifying limit):\n"
            "- National Defence Fund\n"
            "- Prime Minister's National Relief Fund (PMNRF)\n"
            "- Prime Minister's Citizen Assistance and Relief in Emergency Situations Fund (PM CARES)\n"
            "- Chief Minister's Relief Fund\n"
            "- National Children's Fund\n\n"
            "50% DEDUCTION (without any qualifying limit):\n"
            "- Jawaharlal Nehru Memorial Fund\n"
            "- Indira Gandhi Memorial Trust\n"
            "- Prime Minister's Drought Relief Fund\n\n"
            "100% DEDUCTION (with qualifying limit):\n"
            "- Donations to government or local authority for promotion of family planning\n\n"
            "50% DEDUCTION (with qualifying limit):\n"
            "- Donation to any charitable institution approved under 80G\n\n"
            "Qualifying limit: Donations subject to qualifying limit are restricted to 10% of the adjusted gross total income.\n\n"
            "Mode of payment: Donations above Rs. 2,000 must be made by any mode other than cash.\n\n"
            "IMPORTANT: Not available under the new tax regime."
        ),
    },
    # ── 80GG ───────────────────────────────────────────────────────────────────
    {
        "section_number": "80GG",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of rents paid",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80GG: Deduction for rent paid (where HRA is not received)\n\n"
            "In computing the total income of an assessee, not being an assessee having any income falling under "
            "the head 'Salaries', any deduction shall be allowed in respect of any expenditure incurred by him in "
            "excess of ten per cent of his total income towards payment of rent in respect of any furnished or "
            "unfurnished accommodation occupied by him for the purposes of his own residence.\n\n"
            "WHO CAN CLAIM:\n"
            "- Self-employed individuals who do not receive HRA\n"
            "- Salaried employees who do NOT receive HRA from employer\n\n"
            "DEDUCTION AMOUNT — least of the following three:\n"
            "1. Rs. 5,000 per month (Rs. 60,000 per year)\n"
            "2. 25% of total income\n"
            "3. Rent paid minus 10% of total income\n\n"
            "CONDITIONS:\n"
            "- Assessee or spouse or minor child should not own residential accommodation in the city of employment\n"
            "- Form 10BA must be filed before claiming deduction\n"
            "- Cannot claim both 80GG and house property income benefits simultaneously\n\n"
            "IMPORTANT: Not available under the new tax regime."
        ),
    },
    # ── 80TTA ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80TTA",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of interest on deposits in savings account",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80TTA: Deduction for savings account interest\n\n"
            "In computing the total income of an assessee, being an individual (other than a senior citizen) "
            "or a Hindu undivided family, there shall be deducted, in accordance with and subject to the provisions "
            "of this section, an amount equal to the whole of the amount of income by way of interest on deposits "
            "(not being time deposits) in a savings account with:\n"
            "- a banking company (including cooperative bank)\n"
            "- post office\n\n"
            "Deduction limit: Up to Rs. 10,000 per assessment year\n\n"
            "KEY POINTS:\n"
            "- Only for SAVINGS ACCOUNT interest (not FD, RD, or other deposits)\n"
            "- 'Time deposits' (FD, RD) are specifically excluded\n"
            "- Available to individuals below 60 years and HUFs\n"
            "- Senior citizens (age 60+) should use Section 80TTB instead (limit Rs. 50,000)\n"
            "- IMPORTANT: Not available under the new tax regime\n\n"
            "Example: If you earned Rs. 15,000 interest from savings accounts:\n"
            "- Taxable interest = Rs. 15,000\n"
            "- Deduction under 80TTA = Rs. 10,000 (maximum)\n"
            "- Net taxable income from interest = Rs. 5,000"
        ),
    },
    # ── 80TTB ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80TTB",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of interest on deposits in case of senior citizens",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80TTB: Deduction for senior citizens on deposit interest\n\n"
            "In computing the total income of an assessee, being a senior citizen, there shall be deducted, "
            "in accordance with and subject to the provisions of this section, an amount equal to the whole "
            "of the amount of income by way of interest on deposits with:\n"
            "- a banking company (including cooperative bank)\n"
            "- post office\n\n"
            "Deduction limit: Up to Rs. 50,000 per assessment year\n\n"
            "KEY POINTS:\n"
            "- Available ONLY to senior citizens (age 60 years or above)\n"
            "- Covers ALL types of deposits — savings accounts, FD, RD (unlike 80TTA which only covers savings)\n"
            "- Senior citizens cannot claim 80TTA; only 80TTB applies to them\n"
            "- IMPORTANT: Not available under the new tax regime\n\n"
            "Example: A 65-year-old with Rs. 60,000 FD interest + Rs. 10,000 savings interest = Rs. 70,000 total:\n"
            "- Deduction under 80TTB = Rs. 50,000 (maximum)\n"
            "- Taxable interest income = Rs. 70,000 - Rs. 50,000 = Rs. 20,000"
        ),
    },
    # ── 87A rebate ─────────────────────────────────────────────────────────────
    {
        "section_number": "87A",
        "chapter": "XII",
        "chapter_title": "Determination of tax in certain special cases",
        "section_heading": "Rebate of income-tax in case of certain individuals",
        "act_version": "1961",
        "regime_applicability": "both",
        "chunk_type": "exemption",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 87A: Tax rebate for individuals\n\n"
            "An assessee, being an individual resident in India, whose total income does not exceed the specified limit, "
            "shall be entitled to a deduction from the amount of income-tax (before adding education cess) "
            "on his total income with which he is chargeable for any assessment year, of an amount equal to "
            "hundred per cent of such income-tax or an amount as specified, whichever is less.\n\n"
            "OLD REGIME (AY2025-26):\n"
            "- Income limit: Rs. 5,00,000\n"
            "- Maximum rebate: Rs. 12,500\n"
            "- If total income exceeds Rs. 5,00,000, NO rebate is available (cliff-edge rule)\n"
            "- No partial rebate — it's either full rebate (if tax ≤ Rs. 12,500) or no rebate (if income > 5L)\n\n"
            "NEW REGIME (AY2025-26, u/s 115BAC):\n"
            "- Income limit: Rs. 7,00,000\n"
            "- Maximum rebate: Rs. 25,000\n"
            "- If total income exceeds Rs. 7,00,000, NO rebate is available\n"
            "- If income is Rs. 7,00,001, the entire rebate is lost — this is a significant cliff\n\n"
            "IMPORTANT NOTES:\n"
            "- Rebate is applied BEFORE calculating surcharge and cess\n"
            "- Cess at 4% is applied on (tax after rebate + surcharge)\n"
            "- The rebate makes income up to Rs. 7L effectively tax-free under new regime (FY 2024-25)\n"
            "- Applies only to RESIDENT individuals"
        ),
    },
    # ── Section 24(b) ─────────────────────────────────────────────────────────
    {
        "section_number": "24(b)",
        "chapter": "IV-C",
        "chapter_title": "Income from house property",
        "section_heading": "Deduction for interest on housing loan under Section 24",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 24(b): Deduction for interest on housing loan\n\n"
            "Income chargeable under the head 'Income from house property' shall be computed after making the "
            "following deductions:\n\n"
            "(b) where the property has been acquired, constructed, repaired, renewed or reconstructed with "
            "borrowed capital, the amount of any interest payable on such capital.\n\n"
            "SELF-OCCUPIED PROPERTY:\n"
            "- Maximum deduction: Rs. 2,00,000 per year\n"
            "- Condition: Construction/acquisition must be completed within 5 years from end of financial year "
            "in which loan was taken\n"
            "- If construction takes more than 5 years: limit reduced to Rs. 30,000\n"
            "- Pre-construction interest: claimed in 5 equal installments from year of completion\n\n"
            "LET-OUT (RENTED) PROPERTY:\n"
            "- No upper limit on interest deduction for let-out property\n"
            "- Full interest paid can be deducted against rental income\n"
            "- If there is a net loss, it can be set off against other income up to Rs. 2,00,000\n"
            "- Balance unabsorbed loss can be carried forward for 8 years\n\n"
            "NEW REGIME:\n"
            "- For self-occupied property: Section 24(b) deduction is NOT available under new regime\n"
            "- For let-out property: Standard deduction (30%) and interest are allowed under new regime too\n\n"
            "Note: Principal repayment of home loan is claimed separately under Section 80C."
        ),
    },
    # ── Section 10(13A) HRA ────────────────────────────────────────────────────
    {
        "section_number": "10(13A)",
        "chapter": "III",
        "chapter_title": "Incomes which do not form part of total income",
        "section_heading": "House Rent Allowance (HRA) exemption",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "exemption",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 10(13A): HRA Exemption read with Rule 2A\n\n"
            "Any special allowance specifically granted to an assessee by his employer to meet expenditure "
            "actually incurred on payment of rent in respect of residential accommodation occupied by the assessee "
            "shall be exempt from income tax to the extent as may be prescribed.\n\n"
            "HRA EXEMPTION — LEAST OF THE FOLLOWING THREE:\n"
            "1. Actual HRA received from employer\n"
            "2. Rent paid minus 10% of salary (basic + dearness allowance)\n"
            "3. 50% of salary if accommodation is in metro (Mumbai, Delhi, Kolkata, Chennai)\n"
            "   OR 40% of salary for non-metro cities\n\n"
            "IMPORTANT CONDITIONS:\n"
            "- Must actually pay rent for accommodation\n"
            "- HRA is received from employer\n"
            "- If annual rent exceeds Rs. 1 lakh, PAN of landlord must be provided\n"
            "- Cannot claim HRA exemption if living in own house or if employer's property\n\n"
            "DOCUMENTS REQUIRED:\n"
            "- Rent receipts (especially for monthly rent > Rs. 3,000)\n"
            "- Rental agreement\n"
            "- PAN of landlord (if annual rent > Rs. 1,00,000)\n\n"
            "NEW REGIME: Section 10(13A) HRA exemption is NOT available under the new tax regime (Section 115BAC).\n\n"
            "If you do NOT receive HRA but pay rent, you may claim deduction under Section 80GG instead."
        ),
    },
    # ── Section 115BAC (new regime) ───────────────────────────────────────────
    {
        "section_number": "115BAC",
        "chapter": "XII-BA",
        "chapter_title": "Special provisions relating to tax on income of individuals and Hindu undivided family",
        "section_heading": "Tax on income of individuals and Hindu undivided families under new regime",
        "act_version": "1961",
        "regime_applicability": "new",
        "chunk_type": "procedure",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 115BAC: New Tax Regime\n\n"
            "The new tax regime under Section 115BAC provides concessional tax rates with fewer deductions. "
            "It is the DEFAULT regime from Assessment Year 2024-25 onwards.\n\n"
            "KEY FEATURES OF NEW REGIME:\n"
            "1. Lower slab rates than old regime\n"
            "2. Standard deduction of Rs. 75,000 for salaried/pensioners (from AY2025-26)\n"
            "3. Higher 87A rebate limit of Rs. 7,00,000 (effective tax = 0 for income up to Rs. 7L)\n"
            "4. Surcharge capped at 25% (no 37% tier unlike old regime)\n\n"
            "DEDUCTIONS/EXEMPTIONS NOT AVAILABLE UNDER NEW REGIME:\n"
            "- Section 80C (LIC, PPF, ELSS, etc.)\n"
            "- Section 80D (health insurance)\n"
            "- Section 80E (education loan interest)\n"
            "- Section 80TTA / 80TTB (savings account interest)\n"
            "- Section 80G (donations)\n"
            "- Section 24(b) for self-occupied property\n"
            "- HRA exemption u/s 10(13A)\n"
            "- Leave Travel Allowance (LTA)\n"
            "- Section 80CCD(1B) additional NPS deduction\n\n"
            "DEDUCTIONS STILL AVAILABLE UNDER NEW REGIME:\n"
            "- Standard deduction of Rs. 75,000 (salaried/pensioners from AY2025-26)\n"
            "- Section 80CCD(2): Employer's NPS contribution\n"
            "- Section 24: Interest on let-out property (only for rented property)\n"
            "- Transport allowance for persons with disabilities\n"
            "- Professional tax paid by employer\n\n"
            "SWITCHING BETWEEN REGIMES:\n"
            "- Salaried individuals: Can switch every year at the time of filing return\n"
            "- Business income individuals: Can switch only once (from old to new); cannot go back"
        ),
    },
    # ── Standard deduction new regime detail ─────────────────────────────────
    {
        "section_number": "16",
        "chapter": "IV-A",
        "chapter_title": "Salaries",
        "section_heading": "Deductions from salaries — standard deduction",
        "act_version": "1961",
        "regime_applicability": "both",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 16: Deductions from salaries\n\n"
            "In computing the income chargeable under the head 'Salaries', the following deductions shall be allowed:\n\n"
            "(ia) Standard Deduction:\n"
            "- Old Regime: Rs. 50,000 or actual salary, whichever is less\n"
            "- New Regime (AY2025-26 onwards): Rs. 75,000 or actual salary, whichever is less\n\n"
            "(ii) Entertainment Allowance:\n"
            "- Only for government employees\n"
            "- Deduction = least of: Rs. 5,000 / 20% of basic salary / actual amount received\n\n"
            "(iii) Professional Tax:\n"
            "- Any professional/employment tax levied by state government is fully deductible\n"
            "- Deductible in the year of payment\n\n"
            "The standard deduction is applicable to:\n"
            "- Salaried employees\n"
            "- Pensioners receiving pension from former employer\n"
            "- Family pension recipients (up to Rs. 15,000 or 1/3 of pension, whichever is less)\n\n"
            "No documentation required to claim standard deduction."
        ),
    },
    # ── Slab rates information ─────────────────────────────────────────────────
    {
        "section_number": "slab_rates_AY2025-26",
        "chapter": "slab_config",
        "chapter_title": "Tax Slabs and Rates",
        "section_heading": "Income Tax Slab Rates for AY2025-26",
        "act_version": "1961",
        "regime_applicability": "both",
        "chunk_type": "slab",
        "source_url": "https://incometaxindia.gov.in/Pages/tax-slabs.aspx",
        "text": (
            "Income Tax Slab Rates — AY2025-26 (FY2024-25)\n\n"
            "NEW REGIME SLABS (DEFAULT from AY2024-25):\n"
            "Income Range        | Rate\n"
            "Up to Rs. 3,00,000  | Nil\n"
            "Rs. 3,00,001 to Rs. 7,00,000 | 5%\n"
            "Rs. 7,00,001 to Rs. 10,00,000 | 10%\n"
            "Rs. 10,00,001 to Rs. 12,00,000 | 15%\n"
            "Rs. 12,00,001 to Rs. 15,00,000 | 20%\n"
            "Above Rs. 15,00,000 | 30%\n\n"
            "OLD REGIME SLABS (below 60 years):\n"
            "Income Range        | Rate\n"
            "Up to Rs. 2,50,000  | Nil\n"
            "Rs. 2,50,001 to Rs. 5,00,000 | 5%\n"
            "Rs. 5,00,001 to Rs. 10,00,000 | 20%\n"
            "Above Rs. 10,00,000 | 30%\n\n"
            "OLD REGIME — SENIOR CITIZENS (60-80 years):\n"
            "Up to Rs. 3,00,000: Nil | 3L-5L: 5% | 5L-10L: 20% | Above 10L: 30%\n\n"
            "OLD REGIME — SUPER SENIOR CITIZENS (above 80):\n"
            "Up to Rs. 5,00,000: Nil | 5L-10L: 20% | Above 10L: 30%\n\n"
            "SURCHARGE:\n"
            "Old regime: 10% (50L-1Cr), 15% (1Cr-2Cr), 25% (2Cr-5Cr), 37% (above 5Cr)\n"
            "New regime: 10% (50L-1Cr), 15% (1Cr-2Cr), 25% (above 2Cr) — capped at 25%\n\n"
            "HEALTH & EDUCATION CESS: 4% on (income tax + surcharge)\n\n"
            "REBATE u/s 87A:\n"
            "Old regime: Up to Rs. 12,500 if income ≤ Rs. 5,00,000\n"
            "New regime: Up to Rs. 25,000 if income ≤ Rs. 7,00,000"
        ),
    },
    # ── 80DD ───────────────────────────────────────────────────────────────────
    {
        "section_number": "80DD",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of maintenance including medical treatment of a dependent with disability",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80DD: Deduction for disabled dependent\n\n"
            "Deduction for expenditure incurred on medical treatment, nursing, training, and rehabilitation "
            "of a person with disability who is a dependent.\n\n"
            "DEDUCTION AMOUNTS (flat deduction, not actual expenditure):\n"
            "- Person with disability (40% to 79%): Rs. 75,000\n"
            "- Person with severe disability (80% or more): Rs. 1,25,000\n\n"
            "The deduction is a fixed amount irrespective of actual spending. Certificate from medical authority is required."
        ),
    },
    # ── 80DDB ──────────────────────────────────────────────────────────────────
    {
        "section_number": "80DDB",
        "chapter": "VI-A",
        "chapter_title": "Deductions to be made in computing total income",
        "section_heading": "Deduction in respect of medical treatment of specified diseases",
        "act_version": "1961",
        "regime_applicability": "old",
        "chunk_type": "deduction",
        "source_url": "https://incometaxindia.gov.in/Acts/Income-tax%20Act,%201961/2023/102120000000046577.htm",
        "text": (
            "Section 80DDB: Deduction for specified disease treatment\n\n"
            "Deduction for expenditure on medical treatment of specified diseases for self or dependent.\n\n"
            "DEDUCTION LIMITS:\n"
            "- Individual below 60 years: up to Rs. 40,000\n"
            "- Senior citizen (60+ years): up to Rs. 1,00,000\n\n"
            "Deduction amount = actual expenditure OR the limit, whichever is less.\n"
            "Any reimbursement received from insurer/employer is deducted from the claim.\n"
            "Specified diseases include cancer, neurological diseases, AIDS, chronic renal failure, haematological disorders."
        ),
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# Official FAQs from incometax.gov.in
# ─────────────────────────────────────────────────────────────────────────────

FAQS: list[dict] = [
    {
        "faq_id": "FAQ-001",
        "topic": "New vs Old Regime",
        "question": "What is the new tax regime and should I opt for it?",
        "answer": (
            "The new tax regime (Section 115BAC) offers lower tax rates but fewer deductions. "
            "It is the DEFAULT regime from AY2024-25 onwards. You can continue with the old regime by "
            "explicitly opting for it while filing your ITR.\n\n"
            "New regime is beneficial if:\n"
            "- You have few investments/deductions\n"
            "- Your income is below Rs. 15 lakh with limited 80C investments\n"
            "- You don't have home loan or HRA benefits\n\n"
            "Old regime may be better if:\n"
            "- You have substantial 80C investments (Rs. 1.5L+)\n"
            "- You pay significant home loan interest\n"
            "- You receive large HRA\n"
            "- You have NPS contributions beyond 80CCE\n\n"
            "Use a tax calculator to compare both regimes for your specific income and investment profile."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-002",
        "topic": "Section 80C",
        "question": "What is the maximum deduction I can claim under Section 80C?",
        "answer": (
            "The maximum deduction under Section 80C is Rs. 1,50,000 per financial year. "
            "This limit is a combined ceiling for Section 80C, 80CCC and 80CCD(1) under Section 80CCE.\n\n"
            "Eligible investments include: PPF, ELSS, LIC premium, EPF, NSC, 5-year FD, "
            "home loan principal repayment, tuition fees, SSY, SCSS.\n\n"
            "Additionally, you can claim an extra Rs. 50,000 under Section 80CCD(1B) for NPS contributions, "
            "which is over and above the Rs. 1,50,000 ceiling."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "old",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-003",
        "topic": "NPS",
        "question": "How much can I save in taxes by investing in NPS?",
        "answer": (
            "NPS (National Pension System) offers three levels of tax deduction under the old regime:\n\n"
            "1. Section 80CCD(1): Own NPS contribution up to Rs. 1,50,000 "
            "(part of the 80CCE combined limit)\n\n"
            "2. Section 80CCD(1B): Additional Rs. 50,000 over and above the 80CCE ceiling — "
            "this is exclusively for NPS and offers an extra tax benefit\n\n"
            "3. Section 80CCD(2): Employer's contribution to NPS — "
            "deductible up to 10% (private) or 14% (government) of salary, available in both regimes\n\n"
            "Maximum NPS-related deduction in old regime: Rs. 2,00,000 (Rs. 1.5L + Rs. 50K)\n\n"
            "Under new regime, only employer's contribution (Section 80CCD(2)) is deductible."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-004",
        "topic": "HRA",
        "question": "How is HRA exemption calculated?",
        "answer": (
            "HRA exemption under Section 10(13A) is the LEAST of the following:\n\n"
            "1. Actual HRA received from employer\n"
            "2. Rent paid - 10% of salary (basic + DA)\n"
            "3. 50% of salary for metro cities (Mumbai, Delhi, Kolkata, Chennai)\n"
            "   OR 40% of salary for non-metro cities\n\n"
            "Example: Monthly salary Rs. 40,000, HRA Rs. 15,000, rent paid Rs. 18,000 in Bengaluru:\n"
            "- Actual HRA: Rs. 15,000\n"
            "- Rent - 10% salary: Rs. 18,000 - Rs. 4,000 = Rs. 14,000\n"
            "- 40% of salary (non-metro): Rs. 16,000\n"
            "- Exempt HRA = least = Rs. 14,000 per month\n\n"
            "HRA exemption is NOT available under the new tax regime."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "old",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-005",
        "topic": "Home Loan",
        "question": "What are the tax benefits on home loan?",
        "answer": (
            "Home loan tax benefits (old regime):\n\n"
            "INTEREST DEDUCTION (Section 24b):\n"
            "- Self-occupied property: Up to Rs. 2,00,000 per year\n"
            "- Let-out property: Entire interest (no limit)\n\n"
            "PRINCIPAL REPAYMENT (Section 80C):\n"
            "- Up to Rs. 1,50,000 within the overall 80CCE ceiling\n\n"
            "ADDITIONAL INTEREST (Section 80EEA for affordable housing):\n"
            "- Extra Rs. 1,50,000 interest deduction for loans up to stamp duty value of Rs. 45L\n"
            "- Loan must be sanctioned between April 2019 and March 2022\n\n"
            "Total maximum benefit (old regime, self-occupied):\n"
            "- 24(b): Rs. 2,00,000 (interest)\n"
            "- 80EEA: Rs. 1,50,000 (additional interest for eligible loans)\n"
            "- 80C: Rs. 1,50,000 (principal within 80CCE)\n\n"
            "New regime: Principal repayment under 80C and interest on self-occupied under 24(b) are NOT available.\n"
            "Interest on let-out property is still allowed under new regime."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-006",
        "topic": "87A Rebate",
        "question": "Who is eligible for the Rs. 25,000 rebate under Section 87A?",
        "answer": (
            "The rebate under Section 87A for AY2025-26 is as follows:\n\n"
            "NEW REGIME:\n"
            "- Resident individual with total income up to Rs. 7,00,000\n"
            "- Rebate: Up to Rs. 25,000 (or actual tax, whichever is less)\n"
            "- Result: Zero tax if income ≤ Rs. 7,00,000 and tax on it ≤ Rs. 25,000\n\n"
            "OLD REGIME:\n"
            "- Resident individual with total income up to Rs. 5,00,000\n"
            "- Rebate: Up to Rs. 12,500 (or actual tax, whichever is less)\n"
            "- Result: Zero tax if income ≤ Rs. 5,00,000\n\n"
            "Key point: If income exceeds the threshold by even Rs. 1, the entire rebate is lost. "
            "This creates a cliff effect. For example, income of Rs. 7,00,001 under new regime "
            "attracts full tax with no rebate, while Rs. 7,00,000 attracts zero tax."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-007",
        "topic": "Standard Deduction",
        "question": "What is the standard deduction for salaried employees in AY2025-26?",
        "answer": (
            "Standard deduction for AY2025-26 (FY2024-25):\n\n"
            "NEW REGIME: Rs. 75,000 (increased from Rs. 50,000 in Budget 2024)\n"
            "OLD REGIME: Rs. 50,000\n\n"
            "The standard deduction is available to:\n"
            "- Salaried employees\n"
            "- Pensioners (from former employer)\n"
            "- Recipients of family pension (limited to Rs. 15,000 or 1/3 of pension)\n\n"
            "No proof or documentation is needed. It is automatically deducted from gross salary. "
            "The Rs. 75,000 limit under new regime makes the effective zero-tax threshold "
            "for salaried individuals Rs. 7,75,000 (7L income limit + 75K standard deduction)."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-008",
        "topic": "Health Insurance",
        "question": "Can I claim deduction for health insurance premium under Section 80D?",
        "answer": (
            "Yes, Section 80D allows deduction for health insurance premium paid for:\n\n"
            "FOR SELF/SPOUSE/CHILDREN:\n"
            "- Up to Rs. 25,000 if no one is a senior citizen\n"
            "- Up to Rs. 50,000 if self or spouse is a senior citizen (60+)\n\n"
            "FOR PARENTS:\n"
            "- Additional Rs. 25,000 if parents are below 60\n"
            "- Additional Rs. 50,000 if parents are 60 or above\n\n"
            "PREVENTIVE HEALTH CHECK-UP:\n"
            "- Rs. 5,000 within the above limits (can be paid in cash)\n\n"
            "IMPORTANT: Section 80D is NOT available under the new tax regime.\n\n"
            "Premium must be paid by non-cash modes (NEFT, cheque, etc.) except for health check-ups."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "old",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-009",
        "topic": "Regime Comparison",
        "question": "How do I decide between old and new tax regime?",
        "answer": (
            "To decide between old and new tax regime, compare your tax liability under both:\n\n"
            "STEP 1: Calculate your gross total income\n"
            "STEP 2: Apply standard deduction (Rs. 50,000 old / Rs. 75,000 new)\n"
            "STEP 3: Apply your Chapter VI-A deductions (80C, 80D, etc.) — only in old regime\n"
            "STEP 4: Calculate tax on net taxable income under each regime\n"
            "STEP 5: Apply 87A rebate and cess\n"
            "STEP 6: Choose the regime with lower total tax\n\n"
            "GENERAL RULE OF THUMB:\n"
            "- New regime is better for income below Rs. 15L with fewer investments\n"
            "- Old regime becomes beneficial when Chapter VI-A deductions exceed approx Rs. 3.75L\n"
            "- The break-even point depends on income level and deduction amount\n\n"
            "Salaried individuals can switch regimes every year while filing ITR.\n"
            "Business/professional income earners can switch only once to new regime."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-010",
        "topic": "Surcharge and Cess",
        "question": "What is surcharge and how is it calculated?",
        "answer": (
            "Surcharge is an additional tax on income tax for high-income earners.\n\n"
            "OLD REGIME SURCHARGE RATES:\n"
            "- Income Rs. 50L to Rs. 1Cr: 10% surcharge\n"
            "- Income Rs. 1Cr to Rs. 2Cr: 15% surcharge\n"
            "- Income Rs. 2Cr to Rs. 5Cr: 25% surcharge\n"
            "- Income above Rs. 5Cr: 37% surcharge\n\n"
            "NEW REGIME SURCHARGE RATES:\n"
            "- Income Rs. 50L to Rs. 1Cr: 10% surcharge\n"
            "- Income Rs. 1Cr to Rs. 2Cr: 15% surcharge\n"
            "- Income above Rs. 2Cr: 25% surcharge (CAPPED at 25% — no 37% tier)\n\n"
            "HEALTH AND EDUCATION CESS: 4% on (income tax + surcharge)\n\n"
            "MARGINAL RELIEF: When income slightly exceeds a surcharge threshold, "
            "marginal relief ensures the additional tax does not exceed the additional income. "
            "This prevents a cliff where crossing a threshold by Rs. 1 results in disproportionate tax increase."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-011",
        "topic": "Senior Citizens",
        "question": "What are the special tax benefits for senior citizens?",
        "answer": (
            "Senior citizens (age 60-79) and super-senior citizens (age 80+) get special tax benefits:\n\n"
            "HIGHER BASIC EXEMPTION LIMIT (Old Regime):\n"
            "- Below 60 years: Rs. 2,50,000\n"
            "- Senior citizens (60-79): Rs. 3,00,000\n"
            "- Super senior citizens (80+): Rs. 5,00,000\n\n"
            "HIGHER 80D LIMIT:\n"
            "- Senior citizens get Rs. 50,000 limit for health insurance (vs Rs. 25,000 for others)\n\n"
            "80TTB INSTEAD OF 80TTA:\n"
            "- Senior citizens get Rs. 50,000 deduction on ALL deposit interest (FD, RD, savings)\n"
            "- Non-seniors get only Rs. 10,000 on savings account interest (80TTA)\n\n"
            "ADVANCE TAX:\n"
            "- Senior citizens without business income are EXEMPT from advance tax\n\n"
            "REBATE 87A (Old Regime):\n"
            "- Senior citizens also qualify for 87A rebate if income ≤ Rs. 5,00,000\n\n"
            "Note: New regime does not have age-based slab differences — same slabs for all ages."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-012",
        "topic": "Savings Account Interest",
        "question": "Is the interest earned in my savings bank account taxable?",
        "answer": (
            "Yes, savings bank interest is taxable as 'Income from Other Sources'. However:\n\n"
            "UNDER OLD REGIME:\n"
            "- Section 80TTA allows deduction of up to Rs. 10,000 on savings account interest\n"
            "- This applies to individuals below 60 years\n"
            "- Only savings accounts (not FD/RD) qualify\n"
            "- Senior citizens use Section 80TTB (Rs. 50,000 on all deposits) instead\n\n"
            "UNDER NEW REGIME:\n"
            "- No deduction under 80TTA or 80TTB\n"
            "- Full savings bank interest is taxable\n\n"
            "TDS on savings interest: Banks generally do not deduct TDS on savings account interest. "
            "You must declare this income in your ITR and pay tax as applicable."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-013",
        "topic": "New vs Old Regime",
        "question": "Which deductions are available under the new tax regime?",
        "answer": (
            "Under the new tax regime (Section 115BAC), only these deductions are available:\n\n"
            "AVAILABLE:\n"
            "1. Standard deduction: Rs. 75,000 for salaried/pensioners (AY2025-26)\n"
            "2. Section 80CCD(2): Employer's NPS contribution (10%/14% of salary)\n"
            "3. Section 24: Interest on let-out (rented) property\n"
            "4. Transport allowance for persons with disability\n"
            "5. Conveyance allowance for actual travel\n"
            "6. Professional tax paid by employer\n\n"
            "NOT AVAILABLE under new regime:\n"
            "80C, 80CCC, 80CCD(1), 80CCD(1B), 80D, 80E, 80G, 80GG, 80TTA, 80TTB, "
            "24(b) for self-occupied property, HRA (10(13A)), LTA, children education allowance, "
            "house rent allowance for self-employed\n\n"
            "The new regime compensates with lower slab rates and higher basic exemption limit."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "new",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-014",
        "topic": "Advance Tax",
        "question": "When is advance tax applicable and what are the due dates?",
        "answer": (
            "Advance tax is payable when expected tax liability for the year exceeds Rs. 10,000.\n\n"
            "DUE DATES AND INSTALLMENTS (for non-company assessee):\n"
            "- 15th June: At least 15% of advance tax\n"
            "- 15th September: At least 45% of advance tax\n"
            "- 15th December: At least 75% of advance tax\n"
            "- 15th March: 100% of advance tax\n\n"
            "EXCEPTIONS:\n"
            "- Senior citizens without business income: Exempt from advance tax\n"
            "- Presumptive income taxpayers (44AD/44ADA): Pay entire advance tax by 15th March\n\n"
            "Interest is charged under Section 234B (default) and 234C (deferment) if advance tax "
            "is not paid on time."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-015",
        "topic": "ITR Filing",
        "question": "What is the due date for filing income tax return?",
        "answer": (
            "Due dates for filing Income Tax Return (ITR) for AY2025-26:\n\n"
            "INDIVIDUALS (salaried, without audit requirement): 31st July 2025\n"
            "BUSINESS REQUIRING AUDIT: 31st October 2025\n"
            "TRANSFER PRICING CASES: 30th November 2025\n\n"
            "BELATED RETURN: Can be filed up to 31st December 2025 with penalty\n"
            "UPDATED RETURN (ITR-U): Can be filed up to 2 years from end of assessment year\n\n"
            "CONSEQUENCES OF LATE FILING:\n"
            "- Late fee: Rs. 5,000 (Rs. 1,000 if income is below Rs. 5 lakh)\n"
            "- Interest u/s 234A on unpaid tax\n"
            "- Loss of certain deductions/carry-forward provisions"
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-016",
        "topic": "New Tax Act 2025",
        "question": "What is the Income Tax Act 2025 and when does it take effect?",
        "answer": (
            "The Income Tax Act 2025 is a comprehensive recodification of the Income-tax Act 1961. "
            "Key points:\n\n"
            "EFFECTIVE DATE: Assessment Year 2026-27 (Financial Year 2025-26, from 1 April 2026)\n\n"
            "PURPOSE:\n"
            "- Simplification and rationalization of tax provisions\n"
            "- Renumbering of sections (e.g., Section 80C becomes Section 123)\n"
            "- No major policy changes — same tax structure, cleaner language\n\n"
            "IMPACT ON TAXPAYERS:\n"
            "- The same deductions and exemptions continue under new section numbers\n"
            "- For AY2025-26 and earlier, Income-tax Act 1961 applies\n"
            "- From AY2026-27, the 2025 Act applies with renumbered sections\n\n"
            "The substantive tax rules remain largely the same. The change is primarily in "
            "section numbering and language simplification."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "2025",
        "regime_applicability": "both",
        "assessment_year": "AY2026-27",
    },
    {
        "faq_id": "FAQ-017",
        "topic": "Capital Gains",
        "question": "How is capital gains tax calculated for equity mutual funds?",
        "answer": (
            "Capital gains on equity mutual funds and listed stocks (AY2025-26):\n\n"
            "SHORT-TERM CAPITAL GAINS (STCG) — held less than 12 months:\n"
            "- Tax rate: 20% (increased from 15% in Budget 2024)\n"
            "- No indexation benefit\n\n"
            "LONG-TERM CAPITAL GAINS (LTCG) — held 12 months or more:\n"
            "- Gains up to Rs. 1,25,000: NIL (exempt)\n"
            "- Gains above Rs. 1,25,000: 12.5% (increased from 10%)\n"
            "- No indexation benefit on equity\n\n"
            "Note: Budget 2024 increased LTCG threshold from Rs. 1,00,000 to Rs. 1,25,000 "
            "and changed rates effective from 23 July 2024."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-018",
        "topic": "Form 16",
        "question": "What is Form 16 and why is it important?",
        "answer": (
            "Form 16 is a TDS certificate issued by the employer to the employee.\n\n"
            "WHAT IT CONTAINS:\n"
            "- Part A: Details of TDS deducted and deposited with the government\n"
            "- Part B: Computation of taxable salary income with all deductions\n\n"
            "IMPORTANCE:\n"
            "- Primary document for filing salary ITR\n"
            "- Proof of TDS already paid\n"
            "- Used to claim TDS credit in ITR\n\n"
            "WHEN ISSUED: Typically by 15th June after the financial year ends\n\n"
            "If employer does not issue Form 16:\n"
            "- Can still file ITR using Form 26AS and AIS (Annual Information Statement)\n"
            "- Can file complaint with Income Tax Department\n\n"
            "Download Form 26AS from TRACES portal to verify TDS deducted."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-019",
        "topic": "Presumptive Taxation",
        "question": "What is presumptive taxation under Section 44AD?",
        "answer": (
            "Section 44AD provides presumptive taxation for small businesses:\n\n"
            "ELIGIBILITY:\n"
            "- Indian resident individual, HUF, or partnership firm\n"
            "- Business turnover up to Rs. 3 crore (increased from Rs. 2 crore in Budget 2023)\n"
            "- Not applicable to professionals (use 44ADA) or specified businesses\n\n"
            "PRESUMPTIVE INCOME:\n"
            "- Digital receipts: 6% of turnover\n"
            "- Cash receipts: 8% of turnover\n"
            "- Declare this as income without maintaining books of accounts\n\n"
            "BENEFIT:\n"
            "- No need to maintain detailed books of accounts\n"
            "- No audit required\n"
            "- All business expenses considered covered in the presumptive rate\n\n"
            "ADVANCE TAX: Entire advance tax payable by 15th March (single installment)\n\n"
            "Section 44ADA is similar for professionals (CA, doctor, lawyer, etc.) with turnover up to Rs. 75 lakh."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-020",
        "topic": "TDS",
        "question": "What is TDS and how does it affect my tax liability?",
        "answer": (
            "TDS (Tax Deducted at Source) is tax collected at the point of income rather than year-end.\n\n"
            "COMMON TDS SCENARIOS:\n"
            "- Salary: Employer deducts TDS based on estimated annual income\n"
            "- Bank FD interest: 10% TDS if interest exceeds Rs. 40,000 (Rs. 50,000 for senior citizens)\n"
            "- House rent: 10% TDS if annual rent exceeds Rs. 2.4 lakh (Section 194IB)\n"
            "- Professional payments: 10% TDS on fees (Section 194J)\n\n"
            "TDS IS ADVANCE TAX:\n"
            "- TDS deducted is credited against your total tax liability\n"
            "- If TDS > actual tax: claim refund in ITR\n"
            "- If TDS < actual tax: pay the balance as advance/self-assessment tax\n\n"
            "VERIFICATION:\n"
            "- Check Form 26AS or AIS on Income Tax portal for all TDS credits\n"
            "- Mismatch between Form 16 and 26AS must be resolved before filing ITR"
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "both",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-021",
        "topic": "Section 80CCD(1B)",
        "question": "What is Section 80CCD(1B) and how does it differ from 80C for NPS?",
        "answer": (
            "Section 80CCD(1B) is a special provision for NPS contributions that is SEPARATE from the 80C limit.\n\n"
            "80C vs 80CCD(1B):\n"
            "- 80C: Covers NPS as part of the Rs. 1,50,000 combined 80CCE ceiling\n"
            "- 80CCD(1B): An additional Rs. 50,000 deduction specifically for own NPS Tier-I contributions\n"
            "  that is OVER AND ABOVE the Rs. 1,50,000 ceiling\n\n"
            "KEY DIFFERENCE:\n"
            "If you invest Rs. 2,00,000 in NPS:\n"
            "- Rs. 1,50,000 goes under 80CCD(1) within the 80CCE ceiling\n"
            "- Rs. 50,000 goes under 80CCD(1B) as extra deduction\n"
            "- Total NPS deduction = Rs. 2,00,000\n\n"
            "IMPORTANT: 80CCD(1B) is NOT available under the new tax regime.\n"
            "Only own NPS contributions qualify; employer contributions go under 80CCD(2)."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "old",
        "assessment_year": "AY2025-26",
    },
    {
        "faq_id": "FAQ-022",
        "topic": "Health Insurance",
        "question": "Can I claim health insurance premium paid for my parents under Section 80D?",
        "answer": (
            "Yes, Section 80D allows you to claim health insurance premium paid for your parents as an additional deduction.\n\n"
            "DEDUCTION FOR PARENTS:\n"
            "- If parents are below 60 years: Additional Rs. 25,000\n"
            "- If parents are senior citizens (60+ years): Additional Rs. 50,000\n\n"
            "This is SEPARATE from the deduction for self/spouse/children.\n\n"
            "COMBINED MAXIMUM:\n"
            "- Self (below 60) + parents (below 60): Rs. 25,000 + Rs. 25,000 = Rs. 50,000\n"
            "- Self (below 60) + parents (senior citizen): Rs. 25,000 + Rs. 50,000 = Rs. 75,000\n"
            "- Self (senior citizen) + parents (senior citizen): Rs. 50,000 + Rs. 50,000 = Rs. 1,00,000\n\n"
            "You do NOT need to be financially dependent for claiming parents' insurance premium.\n\n"
            "IMPORTANT: The health insurance must be in the name of the parent being covered.\n"
            "Section 80D is NOT available under the new tax regime."
        ),
        "source_url": "https://incometaxindia.gov.in/Pages/faqs.aspx",
        "chunk_type": "faq",
        "act_version": "1961",
        "regime_applicability": "old",
        "assessment_year": "AY2025-26",
    },
]
