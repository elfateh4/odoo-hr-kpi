# Odoo 18 · HR KPI & Metrics Management

An Odoo 18 addon for defining, assigning and scoring employee KPIs, with templates per department or role and weighted monthly or quarterly scores.

![Odoo 18](https://img.shields.io/badge/Odoo-18.0-875A7B)
![License](https://img.shields.io/badge/license-LGPL--3-blue)

## What it does

- Defines KPI metrics with a baseline, a target, a weight and a measurement unit.
- Groups metrics into templates and assigns a template to a whole department, role or team in one action.
- Records the actual value per employee per period and computes the score automatically.
- Links every record to the employee's active contract at the start of the period, so payroll and performance data stay consistent.
- Adds analysis and pivot reporting on scores by department, job and period.
- Ships three security groups, so an employee sees their own KPIs, a manager sees the team's, and an administrator manages the definitions.

## Data model

| Model | Purpose |
|---|---|
| `kpi.metric` | The KPI definition: baseline, target, weight, unit (`%`, `number`, `currency`), frequency (`monthly`, `quarterly`) |
| `kpi.template` | A named set of metrics, used to assign the same KPI set to many employees |
| `kpi.record` | One employee's value for one metric in one period, with the computed score |
| `kpi.report` | SQL view behind the analysis and pivot reports |

## How the score is calculated

For every record, the metric turns the actual value into a 0–1 achievement:

- **Higher is better** (revenue, output): below baseline scores 0, at or above target scores 1, anything between is interpolated linearly.
- **Lower is better** (cost, error rate): the same logic inverted.
- **No baseline set**: the achievement is `actual / target`, capped at 1.

The final score is `achievement × weight`, so a template whose weights add up to 1 produces a score out of 1 for the employee's period. Both the achievement (`Score %`) and the weighted score are stored on the record.

## Requirements

- Odoo 18.0
- The standard `hr` and `hr_contract` modules

## Quick start

The repo ships a compose file that runs Odoo 18 with PostgreSQL and mounts this folder as an addons directory.

```bash
make up          # start Odoo and PostgreSQL
make logs        # follow the Odoo log
```

Open http://localhost:8069, create a database, then install **HR KPI & Metrics Management** from the Apps list.

Command line equivalent:

```bash
make install     # odoo -d odoo -i hr_kpi_management --stop-after-init
```

## Usage

1. **Metrics** → create the KPIs you care about: name, baseline, target, weight, unit, frequency.
2. **Templates** → group metrics into a set for a role or department.
3. **Assign** → open the assignment wizard, pick a template and a set of employees, and choose the period. One record per employee per metric is created.
4. **Track** → enter the actual value on each record. The score recalculates on save.
5. **Analyse** → use the KPI report to compare departments, jobs and periods.

Sample metrics (sales revenue, customer satisfaction, task completion, training hours) are installed with the module so the reports have something to show; edit or delete them freely.

## Security groups

| Group | Rights |
|---|---|
| KPI Employee | Read and update their own records |
| KPI Manager | Read and manage the records of their team |
| KPI Administrator | Full access to metrics, templates, records and configuration |

## Compatibility

Odoo 18.0 (Community and Enterprise). Tested on PostgreSQL 16.

## Screenshots

Drop screenshots into `docs/screenshots/` and link them here (metric form, assignment wizard, the analysis report).

## License

LGPL-3. See [LICENSE](LICENSE).
