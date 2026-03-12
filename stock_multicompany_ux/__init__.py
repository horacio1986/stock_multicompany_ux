# __init__.py (Raíz del módulo)
from . import models

def post_init_hook(env):
    reglas = [
        'stock.stock_location_comp_rule', 
        'stock.stock_picking_rule', 
        'stock.stock_move_rule', 
        'stock.stock_picking_type_rule',
        'stock.warehouse_comp_rule',
        'stock.stock_move_line_comp_rule',
        'stock.stock_rule_comp_rule',
        'stock.stock_quant_stock_user_rule'
    ]
    for xml_id in reglas:
        rule = env.ref(xml_id, raise_if_not_found=False)
        if rule:
            # Ahora sí, el write es seguro porque la DB ya está actualizada
            rule.sudo().write({'domain_force': "[]", 'active': True})