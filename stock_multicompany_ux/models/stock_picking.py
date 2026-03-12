from odoo import models, fields, api, _
from odoo.exceptions import UserError

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # 1. Re-declaración para forzar el dominio a nivel ORM (Martillazo 1)
    location_id = fields.Many2one(
        'stock.location',
        domain="[('usage', '=', 'internal'), '|', ('company_id', 'in', company_ids), ('company_id', '=', False)]"
    )
    location_dest_id = fields.Many2one(
        'stock.location',
        domain="[('usage', '=', 'internal'), '|', ('company_id', 'in', company_ids), ('company_id', '=', False)]"
    )

    company_ids = fields.Many2many(
        'res.company', 
        compute='_compute_company_ids',
        store=False 
    )

    @api.depends_context('allowed_company_ids')
    def _compute_company_ids(self):
        for rec in self:
            rec.company_ids = self.env.user.company_ids

    # --- MÉTODOS DE BÚSQUEDA Y SEGURIDAD ---

    def _sanitize_company_domain(self, domain):
        new_domain = []
        for d in domain:
            if isinstance(d, (list, tuple)) and len(d) > 0 and d[0] == 'company_id':
                new_domain.append(('id', '!=', False))
            else:
                new_domain.append(d)
        return new_domain

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        new_domain = self._sanitize_company_domain(domain)
        return super(StockPicking, self.sudo())._search(
            new_domain, offset=offset, limit=limit, order=order, 
            access_rights_uid=access_rights_uid
        )

    def _check_company(self, fnames=None):
        if self.filtered(lambda p: p.picking_type_code == 'internal'):
            return 
        return super()._check_company(fnames=fnames)

    # --- ACCIONES Y VALIDACIÓN ---

    def action_assign(self):
        return super(StockPicking, self.sudo()).action_assign()

    def button_validate(self):
        for rec in self:
            if rec.picking_type_code == 'internal' and rec.location_dest_id.company_id:
                if self.env.company != rec.location_dest_id.company_id:
                    raise UserError(_("Solo personal de la sucursal de destino puede validar la recepción."))
                
                for move in rec.move_ids.filtered(lambda m: m.state not in ['done', 'cancel']):
                    if not move.quantity:
                        move.quantity = move.product_uom_qty
        
        return super(StockPicking, self.sudo().with_context(
            allowed_company_ids=self.company_id.ids,
            company_id=self.company_id.id
        )).button_validate()

    # --- EL FILTRO DINÁMICO (Martillazo 2) ---

    @api.onchange('picking_type_id')
    def _onchange_picking_type_id_filter_internal(self):
        """ Fuerza el filtrado en la interfaz cuando se cambia el tipo de operación """
        if self.picking_type_code == 'internal':
            # Solo ubicaciones internas de las compañías del usuario
            internal_domain = [
                ('usage', '=', 'internal'),
                '|', ('company_id', 'in', self.env.user.company_ids.ids),
                ('company_id', '=', False)
            ]
            return {'domain': {'location_id': internal_domain, 'location_dest_id': internal_domain}}


class StockMove(models.Model):
    _inherit = 'stock.move'

    def _check_company(self, fnames=None):
        if self.picking_id and self.picking_id.picking_type_code == 'internal':
            return 
        return super()._check_company(fnames=fnames)

class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    @api.model_create_multi
    def create(self, vals_list):
        return super(StockMoveLine, self.sudo()).create(vals_list)

    def _check_company(self, fnames=None):
        if self.picking_id and self.picking_id.picking_type_code == 'internal':
            return 
        return super()._check_company(fnames=fnames)

class StockLocation(models.Model):
    _inherit = 'stock.location'

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        new_domain = [('id', '!=', False) if isinstance(d, (list, tuple)) and d[0] == 'company_id' else d for d in domain]
        return super(StockLocation, self.sudo())._search(new_domain, offset, limit, order, access_rights_uid)

# Aplicamos la misma lógica de limpieza a los modelos base de stock
class StockRule(models.Model):
    _inherit = 'stock.rule'

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        new_domain = [('id', '!=', False) if isinstance(d, (list, tuple)) and d[0] == 'company_id' else d for d in domain]
        return super(StockRule, self.sudo())._search(new_domain, offset, limit, order, access_rights_uid)

class StockPickingType(models.Model):
    _inherit = 'stock.picking.type'

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        new_domain = [('id', '!=', False) if isinstance(d, (list, tuple)) and d[0] == 'company_id' else d for d in domain]
        return super(StockPickingType, self.sudo())._search(new_domain, offset, limit, order, access_rights_uid)

    def _compute_picking_count(self):
        return super(StockPickingType, self.sudo())._compute_picking_count()

    def _get_action_picking_tree_ready(self):
        action = super(StockPickingType, self.sudo())._get_action_picking_tree_ready()
        if action.get('domain'):
            if isinstance(action['domain'], str):
                action['domain'] = action['domain'].replace("('company_id', '=', company_id)", "('id', '!=', False)")
            elif isinstance(action['domain'], list):
                action['domain'] = [('id', '!=', False) if isinstance(d, (list, tuple)) and d[0] == 'company_id' else d for d in action['domain']]
        return action

class StockQuant(models.Model):
    _inherit = 'stock.quant'

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        # Sanitización crítica para evitar el AttributeError: 'int' object has no attribute 'startswith'
        new_domain = []
        for d in domain:
            if isinstance(d, (list, tuple)) and len(d) > 0:
                if d[0] == 'company_id' or not isinstance(d[0], str):
                    new_domain.append(('id', '!=', False))
                else:
                    new_domain.append(d)
            else:
                new_domain.append(d)
        
        return super(StockQuant, self.sudo())._search(
            new_domain, offset=offset, limit=limit, order=order, 
            access_rights_uid=access_rights_uid
        )