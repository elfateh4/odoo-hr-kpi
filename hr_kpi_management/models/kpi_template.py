# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class KpiTemplate(models.Model):
    _name = 'kpi.template'
    _description = 'KPI Template'
    _order = 'name'

    name = fields.Char(
        string='Template Name',
        required=True,
        help='Name of the KPI template'
    )
    
    description = fields.Text(
        string='Description',
        help='Description of what this template is used for'
    )
    
    kpi_ids = fields.Many2many(
        'kpi.metric',
        'kpi_template_metric_rel',
        'template_id',
        'metric_id',
        string='KPI Metrics',
        domain="[('active', '=', 'true')]",
        help='KPIs included in this template'
    )
    
    job_ids = fields.Many2many(
        'hr.job',
        'kpi_template_job_rel',
        'template_id',
        'job_id',
        string='Job Positions',
        help='Job positions that use this template'
    )
    
    department_ids = fields.Many2many(
        'hr.department',
        'kpi_template_department_rel',
        'template_id',
        'department_id',
        string='Departments',
        help='Departments that use this template'
    )
    
    active = fields.Selection([
        ('true', 'Active'),
        ('false', 'Inactive'),
    ], string='Status', default='true', required=True,
        help='Whether this template is currently in use'
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True
    )
    
    # Computed fields for statistics
    kpi_count = fields.Integer(
        string='KPI Count',
        compute='_compute_kpi_count',
        help='Number of KPIs in this template'
    )
    
    job_count = fields.Integer(
        string='Job Count',
        compute='_compute_job_count',
        help='Number of job positions using this template'
    )
    
    department_count = fields.Integer(
        string='Department Count',
        compute='_compute_department_count',
        help='Number of departments using this template'
    )
    
    employee_count = fields.Integer(
        string='Employee Count',
        compute='_compute_employee_count',
        help='Number of employees affected by this template'
    )

    @api.depends('kpi_ids')
    def _compute_kpi_count(self):
        """Compute number of KPIs in template"""
        for record in self:
            record.kpi_count = len(record.kpi_ids)

    @api.depends('job_ids')
    def _compute_job_count(self):
        """Compute number of job positions"""
        for record in self:
            record.job_count = len(record.job_ids)

    @api.depends('department_ids')
    def _compute_department_count(self):
        """Compute number of departments"""
        for record in self:
            record.department_count = len(record.department_ids)

    @api.depends('job_ids', 'department_ids')
    def _compute_employee_count(self):
        """Compute number of employees affected by this template"""
        for record in self:
            employees = self.env['hr.employee']
            
            # Add employees from job positions
            if record.job_ids:
                employees |= self.env['hr.employee'].search([
                    ('job_id', 'in', record.job_ids.ids)
                ])
            
            # Add employees from departments
            if record.department_ids:
                employees |= self.env['hr.employee'].search([
                    ('department_id', 'in', record.department_ids.ids)
                ])
            
            record.employee_count = len(employees)

    @api.constrains('kpi_ids')
    def _check_kpi_weights(self):
        """Ensure total weight of KPIs doesn't exceed reasonable limits"""
        for record in self:
            if record.kpi_ids:
                total_weight = sum(record.kpi_ids.mapped('weight'))
                if total_weight > 10:  # Allow some flexibility beyond 1.0
                    raise ValidationError(
                        f"Total weight of KPIs ({total_weight}) seems too high. "
                        "Consider adjusting individual KPI weights."
                    )

    def get_applicable_employees(self):
        """Get all employees that should have KPIs from this template"""
        self.ensure_one()
        employees = self.env['hr.employee']
        
        # Add employees from job positions
        if self.job_ids:
            employees |= self.env['hr.employee'].search([
                ('job_id', 'in', self.job_ids.ids)
            ])
        
        # Add employees from departments
        if self.department_ids:
            employees |= self.env['hr.employee'].search([
                ('department_id', 'in', self.department_ids.ids)
            ])
        
        return employees

    def action_assign_to_employees(self):
        """Open wizard to assign KPIs to employees based on template"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Assign KPIs to Employees',
            'res_model': 'kpi.assignment.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_template_id': self.id,
                'default_employee_ids': [(6, 0, self.get_applicable_employees().ids)]
            }
        }

    def action_view_kpi_records(self):
        """View KPI records for employees using this template"""
        self.ensure_one()
        employees = self.get_applicable_employees()
        
        return {
            'type': 'ir.actions.act_window',
            'name': f'KPI Records - {self.name}',
            'res_model': 'kpi.record',
            'view_mode': 'list,form',
            'domain': [
                ('employee_id', 'in', employees.ids),
                ('metric_id', 'in', self.kpi_ids.ids)
            ],
            'context': {
                'search_default_group_by_employee': 1,
                'search_default_group_by_metric': 1,
            }
        }

    @api.model
    def auto_assign_templates(self):
        """Cron job to automatically assign templates to new employees"""
        # Get all active templates
        templates = self.search([('active', '=', True)])
        
        for template in templates:
            applicable_employees = template.get_applicable_employees()
            
            # Check which employees don't have KPI records for this template's metrics
            for employee in applicable_employees:
                existing_metrics = self.env['kpi.record'].search([
                    ('employee_id', '=', employee.id),
                    ('metric_id', 'in', template.kpi_ids.ids)
                ]).mapped('metric_id')
                
                missing_metrics = template.kpi_ids - existing_metrics
                
                if missing_metrics:
                    # Create KPI records for missing metrics
                    # This would typically be done through the assignment wizard
                    pass

    def copy_template(self, new_name=None):
        """Create a copy of this template"""
        self.ensure_one()
        
        if not new_name:
            new_name = f"{self.name} (Copy)"
        
        return self.copy({
            'name': new_name,
            'kpi_ids': [(6, 0, self.kpi_ids.ids)],
            'job_ids': [(6, 0, self.job_ids.ids)],
            'department_ids': [(6, 0, self.department_ids.ids)],
        })
