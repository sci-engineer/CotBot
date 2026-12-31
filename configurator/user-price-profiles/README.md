# CotBot™ User Price Profiles (`user-price-profiles/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CC BY 4.0 / Apache-2.0

Use these starter templates to customize part prices for your own region, local suppliers, bulk discounts, or custom currency (USD, CAD, INR, EUR, GBP, AUD, JPY, …), then upload the edited file in the **CotBot™ Web Configurator** to compute BOM totals and download your customized ZIP bundle.

## Included Templates

- **`user-price-profile.csv`** — Full 121-part `CotBot™ v02.00` spreadsheet (open in Excel, LibreOffice Calc, or Google Sheets).
- **`user-price-profile.json`** — Same 121-part `v02.00` catalog in structured JSON (ideal for scripting or version control).
- **`user-price-profile-partial-example.csv`** — Compact 6-row example (`COM-002`, `COM-022`, `ARD-001`, `AM2-001`, `TTR-001`, `MOB-001`) showing how to override **only** specific parts while keeping the selected regional seed profile prices for all other parts.

## Supported Upload Formats

1. **Single-Currency Profile CSV** (recommended):
   ```csv
   part_id,name,module,category,currency,unit_price,sourcing,notes
   COM-002,Waveshare ST3215-HS Serial Bus Servo,base_core,electronic,USD,24.50,Local Distributor,Bulk price
   ```
   *(Only `part_id` and `unit_price` are strictly required per row! `currency`, `sourcing`, and `notes` are optional.)*

2. **Single-Currency Profile JSON**:
   ```json
   {
     "profile_name": "My Lab Pricing",
     "currency": "EUR",
     "symbol": "€",
     "decimals": 2,
     "prices": [
       {"part_id": "COM-002", "unit_price": 23.50, "sourcing": "Botland EU"}
     ]
   }
   ```

3. **Full Multi-Currency Catalog CSV / JSON** (exact `robot-configure/data/parts.csv` or `parts.json` schema with `unit_usd`, `unit_cad`, `unit_inr`).
