from odoo import fields, models

class ResUsers(models.Model):
    _inherit = 'res.users'

    default_warehouse_id = fields.Many2one(
        'stock.warehouse', 
        string='Almacén Predeterminado'
    )