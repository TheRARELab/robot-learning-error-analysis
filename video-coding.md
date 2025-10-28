# IRR Data Format for k-alpha.org (4 coders, single-label)

This repo contains the CSV used to compute **Krippendorff’s alpha (nominal)** with the official web calculator: <https://www.k-alpha.org>.

## Purpose
We quantify inter-coder reliability for **single-label** annotations: 4 coders (C1–C4) each assign **one nominal failure category** to every unit ( trial/segment).

## CSV format (what the calculator expects)
- **Rows = units/items** (no unit IDs in the file).
- **Columns = coders** (exactly 4 columns for C1–C4).
- **Cells = category codes** as integers (e.g., `1`, `2`, `3`), **or** `NA` for missing.
- **No header row, no IDs, no extra columns**.
- **Delimiter**: comma `,` (or semicolon `;`), used consistently.

### Example (as it appears in the CSV)
<img width="863" height="102" alt="image" src="https://github.com/user-attachments/assets/d6390e35-037e-4e3b-aa26-fad4284a49b0" />

> Each line = one item. Columns are C1,C2,C3,C4. Use `NA` (uppercase) for missing.

## How to use
1. Export your matrix to CSV **without** headers/IDs.
2. Visit <https://www.k-alpha.org/krippendorffs-alpha-calculator-k-alpha-official-website>.
3. Upload the CSV, choose **Nominal** measurement level, and compute α.

## Interpreting α (rule of thumb)
- **≥ 0.80**: good reliability  
- **0.67–0.79**: acceptable/exploratory  
- **< 0.67**: reconsider coder training/codebook
- **Alpha = 0**: Indicates no agreement among raters other than what would be expected by chance. It is similar to a random rating pattern.
- **Alpha < 0**: A negative value of Krippendorff's Alpha indicates systematic disagreement among raters. This situation might arise in cases where raters are systematically inclined in opposite rating directions.

## Writing Template
A group of [Number] raters with backgrounds in [Pertinent fields] took part in this study [Here, the raters themselves may be the authors of the study]. Before the rating exercise, they underwent a training session that included familiarising them with the rating scheme, practising rating exercises, and discussing to clarify any ambiguities.

The rating scheme was developed based on [Here, the authors should delineate the theoretical framework or scholarly literature that informed the development of their rating scheme]. It consisted of [Number] categories, each with a defined set of attributes [Here, authors could describe in detail the characteristics of each category].

Krippendorff's Alpha was employed to assess the inter-rater reliability of the rating scheme (Krippendorff, 2019). This statistical measure is particularly suited for studies with multiple raters and different levels of measurement. It is a measure that accommodates different numbers of raters, sample sizes, and missing data, making it appropriate for numerous study designs (Krippendorff, 2019).

In the present case, each rater independently provided ratings. The rated data were then input into the web-based statistical package K-Alpha Calculator (Marzi et al., 2024). The analysis provided a reliability coefficient for the coding scheme, indicating the extent of agreement among raters beyond chance. The resulting Krippendorff's Alpha coefficient is [Insert the Krippendorff's Alpha value calculated with K-Alpha Calculator, eventually including the Confidence Intervals (CI)], recalling that the threshold for a satisfactory level of this coefficient is 0.80, as suggested by Krippendorff (2019).

