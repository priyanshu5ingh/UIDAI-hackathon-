## Appendix A: Methodology & Definitions

### Location Standardization
1. Convert every `State` and `District` value to uppercase.
2. Strip leading and trailing whitespace for both location fields.
3. Apply legacy-to-canonical mappings to ensure cross-dataset integrity:
   - `ORISSA → ODISHA`
   - `PONDICHERRY → PUDUCHERRY`
4. Re-aggregate every dataset by (`State`, `District`) to remove duplicate spellings that previously fragmented counts.

### Dataset Filtering & Aggregation Logic
- **Enrolment (Youth Focus):** Filter enrolment records where `Age_Group == "5-18"` to create the youth denominator `Enrolment_Youth_Pop`.
- **Migration Proxy:** Filter demographic updates where `Update_Type == "Address"` and aggregate to `Address_Updates`.
- **Digital Readiness Proxy:** Filter demographic updates where `Update_Type == "Mobile"` and aggregate to `Mobile_Updates`.
- **Biometric Compliance:** Sum all biometric update counts per district into `Biometric_Updates`.
- Merge all aggregated tables with OUTER joins on (`State`, `District`) and fill missing values with 0 after computing ratios so no geography is lost.

### Derived Metric Definitions
Let:
- \( AU \) = Address_Updates
- \( MU \) = Mobile_Updates
- \( BU \) = Biometric_Updates
- \( TE \) = Total_Enrolment
- \( EYP \) = Enrolment_Youth_Pop

1. **Migration_Intensity**
   \[
   \text{Migration\_Intensity} = \frac{AU}{TE} \times 100
   \]
2. **Digital_Penetration**
   \[
   \text{Digital\_Penetration} = \frac{MU}{TE} \times 100
   \]
3. **Biometric_Lag**
   \[
   \text{Biometric\_Lag} = \frac{BU}{EYP} \times 100
   \]

Each percentage is computed only after replacing zero denominators with `pd.NA` to avoid division errors; resulting `NaN` values are then back-filled with 0 to keep downstream exports consistent.
