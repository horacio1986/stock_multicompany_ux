from odoo import models, fields, api, _
from odoo.exceptions import UserError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.model
    def default_get(self, fields):
        res = super(SaleOrder, self).default_get(fields)
        # Prioridad absoluta al almacén del usuario si existe
        if self.env.user.default_warehouse_id:
            res['warehouse_id'] = self.env.user.default_warehouse_id.id
        return res

    def _check_company(self, fnames=None):
        # Bypass necesario para permitir ventas entre sucursales
        return True

    def action_confirm(self):
        for order in self:
            # Aseguramos que el warehouse sea el del usuario al confirmar
            if order.user_id.default_warehouse_id and order.warehouse_id != order.user_id.default_warehouse_id:
                order.write({'warehouse_id': order.user_id.default_warehouse_id.id})
        
        # Sudo con contexto de compañía para disparar el picking sin bloqueos
        return super(SaleOrder, self.sudo().with_context(
            company_id=self.company_id.id,
            allowed_company_ids=self.company_id.ids
        )).action_confirm()

class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        new_domain = list(domain)
        # Si no es administrador de ajustes y no es el sistema, filtramos por sus compañías
        is_admin = self.env.user.has_group('base.group_system')
        if not self.env.su and not is_admin:
            new_domain.append(('company_id', 'in', self.env.user.company_ids.ids))
        
        return super(StockWarehouse, self.sudo())._search(
            new_domain, offset=offset, limit=limit, order=order, 
            access_rights_uid=access_rights_uid
        )

    def read(self, fields=None, load='_classic_read'):
        # Elevamos privilegios para lectura de configuración de almacenes
        return super(StockWarehouse, self.sudo()).read(fields=fields, load=load)

class ProductProduct(models.Model):
    _inherit = 'product.product'

    def _get_domain_locations(self):
        """
        Corrige la visualización de stock duplicado. 
        Filtra las ubicaciones según la compañía activa en el contexto.
        """
        res = super(ProductProduct, self)._get_domain_locations()
        location_domain, leaf_domain, read_domain = res
        
        # Obtenemos las compañías permitidas del contexto o del usuario
        allowed_companies = self.env.context.get('allowed_company_ids', self.env.user.company_ids.ids)
        
        # Agregamos el filtro de compañía al dominio de ubicación
        company_filter = [('company_id', 'in', allowed_companies)]
        location_domain = location_domain + company_filter
        
        return location_domain, leaf_domain, read_domain