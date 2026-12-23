# HR KPI & Metrics Management

A comprehensive Odoo module for managing Key Performance Indicators (KPIs) and employee performance metrics.

## Features

- Define custom KPI metrics with targets, baselines, and weights
- Create KPI templates for different roles and departments
- Track employee performance with automated score calculations
- Comprehensive reporting and analytics
- Integration with HR contracts for payroll relevance
- Role-based access control

## Installation

1. Copy this module to your Odoo addons directory
2. Update the apps list in Odoo
3. Install the "HR KPI & Metrics Management" module

## Usage

1. **Configure KPI Metrics**: Define your key performance indicators with targets and weights
2. **Create Templates**: Group KPIs into templates for different roles or departments
3. **Assign KPIs**: Use the assignment wizard to create KPI records for employees
4. **Track Performance**: Enter actual values and monitor performance
5. **Analyze Results**: Use the built-in reports and dashboards for insights

## Models

- **kpi.metric**: Defines KPI configurations
- **kpi.record**: Stores employee performance data
- **kpi.template**: Groups KPIs for easy assignment
- **kpi.report**: Analysis and reporting view

## Security Groups

- **KPI Employee**: Can view own KPI records
- **KPI Manager**: Can manage team KPIs
- **KPI Administrator**: Full access to all KPI functionality
