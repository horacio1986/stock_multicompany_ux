# -*- coding: utf-8 -*-
{
    'name': 'Stock Multicompany Usability',
    'version': '17.0.1.0.0',
    'category': 'Inventory',
    'summary': 'Optimización de traslados internos y gestión multi-sucursal para Localización Argentina.',
    'description': """
        Este módulo extiende la funcionalidad de inventario para optimizar la operativa en entornos multi-sucursal (Argentina):

            1. Restricción de Ubicaciones: En transferencias internas, el sistema filtra automáticamente los selectores de origen y destino para mostrar exclusivamente ubicaciones de tipo 'Existencias' (Internal), eliminando ruido visual de ubicaciones de vista (Padres) y partners.
            2. Gestión Multi-sucursal: Implementa lógica dinámica para permitir el movimiento de mercadería entre sucursales permitidas del usuario, saltando las restricciones nativas de consistencia de compañía en traslados internos.
            3. Seguridad en Validación: Restringe la validación de recepciones internas únicamente al personal perteneciente a la sucursal de destino.
            4. Automatización de Stock: Incluye la asignación automática de cantidades reservadas al validar transferencias y corrige el cálculo de stock disponible (On Hand) para que refleje solo las existencias de la sucursal activa.
            5. Estabilidad Técnica: Sanea los dominios de búsqueda para evitar errores de tipo AttributeError en modelos críticos como Stock Quant y Picking.
    """,
    'author': 'Ariel Ameghino/Berisoft',
    'website': 'https://berisoft.com.ar',
    'license': 'AGPL-3',
    'depends': ['base', 'stock', 'account', 'sale'],
    'data': [
        'views/res_users_views.xml',
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
    'post_init_hook': 'post_init_hook',
}