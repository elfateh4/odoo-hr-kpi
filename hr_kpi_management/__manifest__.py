# -*- coding: utf-8 -*-
{
    'name': 'HR KPI & Metrics Management',
    'version': '18.0.1.0.4',
    'category': 'Human Resources',
    'summary': 'Define, assign, and track Key Performance Indicators for employees',
    'description': """
        HR KPI & Metrics Management
        ===========================
        
        This module enables organizations to:
        * Define role-based and custom KPIs
        * Track monthly/quarterly employee performance
        * Auto-calculate weighted scores
        * Provide dashboards and reports
        * Integrates with HR, contracts and payroll data
        
        Features:
        * KPI metric definitions with targets and baselines
        * Employee performance tracking tied to contracts
        * Template-based KPI assignment by department/role
        * Automated score calculations
        * Comprehensive reporting and dashboards
    """,
    'author': 'Mohamed Elfateh',
    'depends': [
        'base',
        'hr',
        'hr_contract',
        'mail',
    ],
    'data': [
        # Security
        'security/kpi_security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/kpi_data.xml',
        
        # Views
        'views/kpi_metric_views.xml',
        'views/kpi_record_views.xml',
        'views/kpi_template_views.xml',
        'views/menu_views.xml',
        
        # Wizards
        'wizards/kpi_assignment_wizard_views.xml',
        
        # Reports
        'reports/kpi_report_views.xml',
    ],
    'demo': [],
    'installable': True,
    'auto_install': False,
    'application': True,
    'license': 'LGPL-3',
} # type: ignore
