# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, date


class KpiRecord(models.Model):
    _name = 'kpi.record'
    _description = 'KPI Performance Record'
    _order = 'period_start desc, employee_id, metric_id'
    _rec_name = 'display_name'

    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='cascade',
        help='Employee for whom this KPI is recorded'
    )
    
    contract_id = fields.Many2one(
        'hr.contract',
        string='Contract',
        help='Employee contract during this KPI period'
    )
    
    metric_id = fields.Many2one(
        'kpi.metric',
        string='KPI Metric',
        required=True,
        ondelete='cascade',
        help='The KPI metric being measured'
    )
    
    period_start = fields.Date(
        string='Period Start',
        required=True,
        help='Start date of the evaluation period'
    )
    
    period_end = fields.Date(
        string='Period End',
        required=True,
        help='End date of the evaluation period'
    )
    
    actual_value = fields.Float(
        string='Actual Value',
        help='Actual KPI value achieved for this period'
    )
    
    score = fields.Float(
        string='Score',
        compute='_compute_score',
        store=True,
        help='Calculated score based on target, baseline, and weight'
    )
    
    score_percentage = fields.Float(
        string='Score %',
        compute='_compute_score',
        store=True,
        help='Score as percentage of target achievement'
    )
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('validated', 'Validated'),
    ], string='Status', default='draft', required=True,
       help='Current status of this KPI record')
    
    notes = fields.Text(
        string='Notes',
        help='Additional comments about this KPI performance'
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        related='employee_id.company_id',
        store=True,
        readonly=True
    )
    
    # Related fields for easy access
    metric_name = fields.Char(
        string='Metric Name',
        related='metric_id.name',
        store=True,
        readonly=True
    )
    
    metric_unit = fields.Selection(
        string='Unit',
        related='metric_id.unit',
        readonly=True
    )
    
    metric_target = fields.Float(
        string='Target Value',
        related='metric_id.target_value',
        readonly=True
    )
    
    metric_weight = fields.Float(
        string='Weight',
        related='metric_id.weight',
        readonly=True
    )
    
    employee_name = fields.Char(
        string='Employee Name',
        related='employee_id.name',
        store=True,
        readonly=True
    )
    
    department_id = fields.Many2one(
        'hr.department',
        string='Department',
        related='employee_id.department_id',
        store=True,
        readonly=True
    )
    
    job_id = fields.Many2one(
        'hr.job',
        string='Job Position',
        related='employee_id.job_id',
        store=True,
        readonly=True
    )
    
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True
    )

    @api.depends('employee_id.name', 'metric_id.name', 'period_start')
    def _compute_display_name(self):
        """Compute display name for the record"""
        for record in self:
            if record.employee_id and record.metric_id and record.period_start:
                record.display_name = f"{record.employee_id.name} - {record.metric_id.name} ({record.period_start.strftime('%m/%Y')})"
            else:
                record.display_name = "New KPI Record"

    @api.depends('actual_value', 'metric_id.target_value', 'metric_id.baseline', 'metric_id.weight')
    def _compute_score(self):
        """Calculate score based on metric configuration"""
        for record in self:
            if not record.metric_id or record.actual_value is False:
                record.score = 0.0
                record.score_percentage = 0.0
                continue
            
            # Get percentage score from metric (returns decimal 0.0-1.0)
            percentage_decimal = record.metric_id.get_score_percentage(record.actual_value)
            record.score_percentage = percentage_decimal
            
            # Apply weight to get final score (percentage_decimal is already 0.0-1.0)
            record.score = percentage_decimal * record.metric_id.weight

    @api.onchange('employee_id', 'period_start')
    def _onchange_employee_period(self):
        """Auto-populate contract based on employee and period"""
        if self.employee_id and self.period_start:
            # Find active contract during the period
            contract = self.env['hr.contract'].search([
                ('employee_id', '=', self.employee_id.id),
                ('state', '=', 'open'),
                ('date_start', '<=', self.period_start),
                '|',
                ('date_end', '=', False),
                ('date_end', '>=', self.period_start)
            ], limit=1)
            
            if contract:
                self.contract_id = contract.id

    @api.onchange('period_start', 'metric_id')
    def _onchange_period_frequency(self):
        """Auto-calculate period end based on metric frequency"""
        if self.period_start and self.metric_id:
            start_date = self.period_start
            if self.metric_id.frequency == 'monthly':
                # End of the month
                if start_date.month == 12:
                    end_date = date(start_date.year + 1, 1, 1) - timedelta(days=1)
                else:
                    end_date = date(start_date.year, start_date.month + 1, 1) - timedelta(days=1)
            else:  # quarterly
                # End of the quarter
                quarter_month = ((start_date.month - 1) // 3 + 1) * 3
                if quarter_month == 12:
                    end_date = date(start_date.year + 1, 1, 1) - timedelta(days=1)
                else:
                    end_date = date(start_date.year, quarter_month + 1, 1) - timedelta(days=1)
            
            self.period_end = end_date

    @api.constrains('period_start', 'period_end')
    def _check_period_dates(self):
        """Ensure period end is after period start"""
        for record in self:
            if record.period_start and record.period_end:
                if record.period_end <= record.period_start:
                    raise ValidationError("Period end must be after period start")

    @api.constrains('employee_id', 'metric_id', 'period_start', 'period_end')
    def _check_unique_kpi_period(self):
        """Ensure no duplicate KPI records for same employee, metric, and period"""
        for record in self:
            if record.employee_id and record.metric_id and record.period_start and record.period_end:
                existing = self.search([
                    ('employee_id', '=', record.employee_id.id),
                    ('metric_id', '=', record.metric_id.id),
                    ('period_start', '=', record.period_start),
                    ('period_end', '=', record.period_end),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(
                        f"A KPI record already exists for {record.employee_id.name} "
                        f"with metric {record.metric_id.name} for the same period"
                    )

    def action_confirm(self):
        """Confirm the KPI record"""
        self.write({'state': 'confirmed'})

    def action_validate(self):
        """Validate the KPI record"""
        self.write({'state': 'validated'})

    def action_reset_to_draft(self):
        """Reset to draft state"""
        self.write({'state': 'draft'})

    @api.model
    def get_employee_kpi_summary(self, employee_id, date_from=None, date_to=None):
        """Get KPI summary for an employee in a date range"""
        domain = [('employee_id', '=', employee_id)]
        
        if date_from:
            domain.append(('period_start', '>=', date_from))
        if date_to:
            domain.append(('period_end', '<=', date_to))
        
        records = self.search(domain)
        
        total_score = sum(records.mapped('score'))
        total_weight = sum(records.mapped('metric_weight'))
        # score_percentage is now stored as decimal (0.0-1.0), so average calculation is correct
        avg_score_percentage = sum(records.mapped('score_percentage')) / len(records) if records else 0
        
        return {
            'total_score': total_score,
            'total_weight': total_weight,
            'weighted_average': total_score / total_weight if total_weight else 0,
            'average_percentage': avg_score_percentage,  # This is now a decimal (0.0-1.0)
            'record_count': len(records),
        }

from datetime import timedelta
