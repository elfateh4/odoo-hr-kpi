# 📊 Odoo KPI & Metrics Management App

## 1. 🔧 Introduction

### 1.1 Overview
This custom Odoo app enables organizations to define, assign, and track Key Performance Indicators (KPIs) for employees. It helps standardize performance evaluation and enables data-driven decision-making across teams.

### 1.2 Goals
- Define role-based and custom KPIs.
- Track monthly/quarterly employee performance.
- Auto-calculate weighted scores.
- Provide dashboards and reports.
- Integrate with Odoo HR, contracts and payroll data.

---

## 2. 📦 Module Architecture

### 2.1 Models

#### `kpi.metric`
Stores KPI definitions.

| Field         | Type       | Description |
|---------------|------------|-------------|
| `name`        | Char       | KPI title |
| `description` | Text       | Explains the purpose of the KPI |
| `assumptions` | Text       | Notes on how the KPI is calculated or expected to behave |
| `baseline`    | Float      | Historical reference value or benchmark |
| `weight`      | Float      | Importance in overall score (0 to 1) |
| `target_value`| Float      | Expected value to be achieved |
| `unit`        | Selection  | Measurement unit: `%`, `number`, or `currency` |
| `frequency`   | Selection  | `monthly` or `quarterly` |

---

#### `kpi.record`
Holds performance values per employee per period.

| Field             | Type      | Description |
|------------------|-----------|-------------|
| `employee_id`     | Many2one  | Linked to `hr.employee` |
| `contract_id`     | Many2one  | Related `hr.contract` for traceability and payroll relevance |
| `metric_id`       | Many2one  | Linked to `kpi.metric` |
| `period_start`    | Date      | Start of evaluation period |
| `period_end`      | Date      | End of evaluation period |
| `actual_value`    | Float     | Actual KPI value for this period |
| `score`           | Float     | Calculated score (based on target/baseline/weight) |

> ⚠️ `contract_id` is auto-populated using the employee’s active contract during `period_start`. This ensures KPI data is tied to the correct employment terms.

---

#### `kpi.template`
Predefined sets of KPIs by department or role.

| Field         | Type        | Description |
|---------------|-------------|-------------|
| `name`        | Char        | Template name |
| `kpi_ids`     | One2many    | KPIs in this template |
| `job_ids`     | Many2many   | Job positions that use this template |
| `department_ids`| Many2many | Departments that use this template |

---

## 3. 🔐 Access & Security

### Groups
- `KPI Manager`: Full access to define and assign KPIs.
- `Employee Viewer`: Read-only access to their own KPIs.

### Rules
- HR managers can assign KPIs.
- Employees only see their own records.
- Managers can input and approve KPI results for direct reports.

---

## 4. 👥 User Stories

- **HR Manager**: Creates KPI templates, assigns them to jobs and departments.
- **Line Manager**: Reviews and inputs performance values for employees.
- **Employee**: Views their assigned KPIs, scores, and progress.
- **Payroll Officer**: Reviews KPI scores tied to contracts to calculate bonuses.

---

## 5. ⚙️ Functional Flow

1. Admin sets up KPI templates and metrics.
2. KPIs are assigned automatically to employees by job/department.
3. KPI values are entered manually or pulled from other modules.
4. Score is computed based on weights, targets, and baselines.
5. Each record is linked to the employee's contract during the KPI period.
6. Dashboards and reports are generated.

---

## 6. 🔌 Integrations

- **HR (hr.employee)**: To assign KPIs and track employee info.
- **Contracts (hr.contract)**: KPI records are linked per contract for traceability and payroll impact.
- **CRM/Timesheet**: Optional auto-filling of certain metrics (e.g., deals closed, hours logged).
- **Payroll**: Use KPI scores to influence bonus computation or appraisal.

---

## 7. 📊 Dashboards & Reports

- **Employee Dashboard**: Individual KPI progress.
- **Manager Dashboard**: Team overview and comparisons.
- **HR Reports**: Export to Excel, PDF summaries, KPI vs. contract comparison.

---

## 8. 🔧 Configuration Options

| Setting                  | Description |
|--------------------------|-------------|
| Default frequency        | Monthly or quarterly |
| Enable auto-fetch        | Pull data from other modules |
| Enable contract tracking | Toggle whether `contract_id` is required |
| Scoring method           | Weighted average or fixed scale |

---