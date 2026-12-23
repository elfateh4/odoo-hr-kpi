# -*- coding: utf-8 -*-

from odoo import models, fields, api, tools


class KpiReport(models.Model):
    _name = 'kpi.report'
    _description = 'KPI Analysis Report'
    _auto = False
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Employee', readonly=True)
    department_id = fields.Many2one('hr.department', string='Department', readonly=True)
    job_id = fields.Many2one('hr.job', string='Job Position', readonly=True)
    contract_id = fields.Many2one('hr.contract', string='Contract', readonly=True)
    metric_id = fields.Many2one('kpi.metric', string='KPI Metric', readonly=True)
    metric_name = fields.Char(string='Metric Name', readonly=True)
    metric_unit = fields.Selection([
        ('percent', '%'),
        ('number', 'Number'),
        ('currency', 'Currency'),
    ], string='Unit', readonly=True)
    metric_frequency = fields.Selection([
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ], string='Frequency', readonly=True)
    
    period_start = fields.Date(string='Period Start', readonly=True)
    period_end = fields.Date(string='Period End', readonly=True)
    period_month = fields.Char(string='Month', readonly=True)
    period_year = fields.Integer(string='Year', readonly=True)
    period_quarter = fields.Integer(string='Quarter', readonly=True)
    
    target_value = fields.Float(string='Target Value', readonly=True)
    baseline_value = fields.Float(string='Baseline Value', readonly=True)
    actual_value = fields.Float(string='Actual Value', readonly=True)
    weight = fields.Float(string='Weight', readonly=True)
    
    score = fields.Float(string='Score', readonly=True)
    score_percentage = fields.Float(string='Score %', readonly=True)
    
    variance = fields.Float(string='Variance', readonly=True)
    variance_percentage = fields.Float(string='Variance %', readonly=True)
    achievement_level = fields.Selection([
        ('below_baseline', 'Below Baseline'),
        ('below_target', 'Below Target'),
        ('meets_target', 'Meets Target'),
        ('exceeds_target', 'Exceeds Target'),
    ], string='Achievement Level', readonly=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('validated', 'Validated'),
    ], string='Status', readonly=True)
    
    company_id = fields.Many2one('res.company', string='Company', readonly=True)

    def init(self):
        """Create the view"""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT 
                    kr.id,
                    kr.employee_id,
                    he.department_id,
                    he.job_id,
                    kr.contract_id,
                    kr.metric_id,
                    km.name as metric_name,
                    km.unit as metric_unit,
                    km.frequency as metric_frequency,
                    kr.period_start,
                    kr.period_end,
                    TO_CHAR(kr.period_start, 'YYYY-MM') as period_month,
                    EXTRACT(YEAR FROM kr.period_start) as period_year,
                    EXTRACT(QUARTER FROM kr.period_start) as period_quarter,
                    km.target_value,
                    km.baseline as baseline_value,
                    kr.actual_value,
                    km.weight,
                    kr.score,
                    kr.score_percentage,
                    (kr.actual_value - km.target_value) as variance,
                    CASE 
                        WHEN km.target_value != 0 THEN 
                            ((kr.actual_value - km.target_value) / km.target_value * 100)
                        ELSE 0 
                    END as variance_percentage,
                    CASE 
                        WHEN km.baseline IS NOT NULL AND kr.actual_value < km.baseline THEN 'below_baseline'
                        WHEN kr.actual_value < km.target_value THEN 'below_target'
                        WHEN kr.actual_value = km.target_value THEN 'meets_target'
                        WHEN kr.actual_value > km.target_value THEN 'exceeds_target'
                        ELSE 'below_target'
                    END as achievement_level,
                    kr.state,
                    kr.company_id
                FROM kpi_record kr
                JOIN kpi_metric km ON kr.metric_id = km.id
                JOIN hr_employee he ON kr.employee_id = he.id
                WHERE kr.actual_value IS NOT NULL
            )
        """ % self._table)
