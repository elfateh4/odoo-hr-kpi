# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class KpiMetric(models.Model):
    _name = 'kpi.metric'
    _description = 'KPI Metric Definition'
    _order = 'name'

    name = fields.Char(
        string='KPI Title',
        required=True,
        help='Name of the Key Performance Indicator'
    )
    
    description = fields.Text(
        string='Description',
        help='Explains the purpose and context of this KPI'
    )
    
    assumptions = fields.Text(
        string='Assumptions',
        help='Notes on how the KPI is calculated or expected to behave'
    )
    
    baseline = fields.Float(
        string='Baseline Value',
        help='Historical reference value or benchmark for comparison'
    )
    
    weight = fields.Float(
        string='Weight',
        default=1.0,
        help='Importance in overall score (0 to 1)'
    )
    
    target_value = fields.Float(
        string='Target Value',
        required=True,
        help='Expected value to be achieved'
    )
    
    unit = fields.Selection([
        ('percent', '%'),
        ('number', 'Number'),
        ('currency', 'Currency'),
    ], string='Unit', default='number', required=True,
       help='Measurement unit for this KPI')
    
    frequency = fields.Selection([
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ], string='Frequency', default='monthly', required=True,
       help='How often this KPI is evaluated')
    
    active = fields.Selection([
        ('true', 'Active'),
        ('false', 'Inactive'),
    ], string='Status', default='true', required=True,
        help='Whether this KPI is currently in use'
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True
    )
    
    # Related fields for reporting
    kpi_record_ids = fields.One2many(
        'kpi.record',
        'metric_id',
        string='KPI Records',
        help='Performance records for this metric'
    )
    
    template_ids = fields.Many2many(
        'kpi.template',
        'kpi_template_metric_rel',
        'metric_id',
        'template_id',
        string='Templates',
        help='Templates that include this metric'
    )

    @api.constrains('weight')
    def _check_weight(self):
        """Ensure weight is between 0 and 1"""
        for record in self:
            if not (0 <= record.weight <= 1):
                raise ValidationError("Weight must be between 0 and 1")

    @api.constrains('target_value')
    def _check_target_value(self):
        """Ensure target value is positive for percentage and number units"""
        for record in self:
            if record.unit in ['percent', 'number'] and record.target_value < 0:
                raise ValidationError("Target value must be positive for percentage and number units")

    def name_get(self):
        """Custom name display including unit"""
        result = []
        for record in self:
            unit_display = dict(record._fields['unit'].selection).get(record.unit, '')
            name = f"{record.name} ({unit_display})"
            result.append((record.id, name))
        return result

    def get_score_percentage(self, actual_value):
        """Calculate score percentage based on target and baseline"""
        self.ensure_one()
        if not self.target_value or actual_value is False or actual_value is None:
            return 0.0
        
        if self.baseline and self.baseline != 0:
            # Calculate percentage improvement from baseline to target
            if self.target_value > self.baseline:
                # Higher is better (e.g., sales, productivity)
                if actual_value >= self.target_value:
                    return 1.0  # 100% as decimal for percentage widget
                elif actual_value <= self.baseline:
                    return 0.0
                else:
                    # Linear interpolation between baseline and target
                    progress = (actual_value - self.baseline) / (self.target_value - self.baseline)
                    return max(0.0, min(progress, 1.0))  # Return as decimal
            else:
                # Lower is better (e.g., error rate, cost)
                if actual_value <= self.target_value:
                    return 1.0  # 100% as decimal for percentage widget
                elif actual_value >= self.baseline:
                    return 0.0
                else:
                    # Linear interpolation between target and baseline
                    progress = (self.baseline - actual_value) / (self.baseline - self.target_value)
                    return max(0.0, min(progress, 1.0))  # Return as decimal
        else:
            # Simple percentage of target achievement
            if self.target_value > 0:
                percentage = actual_value / self.target_value  # Remove * 100.0
                return max(0.0, min(percentage, 1.0))  # Cap at 100% (1.0) for percentage display
            else:
                # If target is 0 or negative, use inverse calculation
                if actual_value <= self.target_value:
                    return 1.0  # 100% as decimal for percentage widget
                else:
                    return max(0.0, 1.0 - ((actual_value - self.target_value) / abs(self.target_value)))  # Return as decimal
