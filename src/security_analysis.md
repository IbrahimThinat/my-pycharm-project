# Insight Bot — Information Security & Threat Analysis

## 1. Information Security Fundamentals (CIA Triad)

* **Confidentiality:** If `retail_store_sales.csv` leaks, proprietary commercial metrics (sales performance, profit margins, transactional figures) become exposed. Additionally, exposed Anthropic API credentials allow unauthorized usage and quota exploitation.
* **Integrity:** Malicious or accidental data corruption in `retail_store_sales.csv` directly compromises Insight Bot's analytical calculations, resulting in inaccurate charts and flawed business metrics.
* **Availability:** Downtime in the Streamlit web application, local host failures, or API service outages at Anthropic prevent business stakeholders from accessing data insights and automated reporting.

---

## 2. Data Flow & Security Vulnerabilities

### System Data Flow
```text
[User Input (Streamlit)] ──> [Pandas Data Aggregation] ──> [Anthropic API Payload] ──> [LLM Response / Code Execution] ──> [Chart Rendering]
