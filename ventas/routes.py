from flask import render_template, request, redirect, url_for, session
from . import ventas
from sqlalchemy import extract

import forms
from flask import flash
from models import db, Cliente, Pedido, Pizza, DetallePedido

@ventas.route('/ventas', methods=['GET', 'POST'])
def venta():
    form = forms.PizzaForm(request.form)
    return render_template('ventas/ventas.html', form=form)

@ventas.route('/consultas', methods=['GET', 'POST'])
def consulta_ventas():
    filtro_tipo = request.args.get('tipo', 'dia')
    filtro_valor = request.args.get('valor', '').lower().strip()
    
    pedidos_resultados = []
    total_acumulado = 0.0

    if filtro_valor is not None:
        flash("Escriba algo para buscar")

    if filtro_valor:
        query = db.session.query(Pedido).join(Cliente)

        if filtro_tipo == 'dia':
            dias_map = {'lunes': 1, 'martes': 2, 'miercoles': 3, 'miércoles': 3, 'jueves': 4, 'viernes': 5, 'sabado': 6, 'sábado': 6, 'domingo': 7}
            dia_num = dias_map.get(filtro_valor)
            
            if dia_num:
                 todos_pedidos = query.all()
                 dias_python = {'lunes': 0, 'martes': 1, 'miercoles': 2, 'miércoles': 2, 'jueves': 3, 'viernes': 4, 'sabado': 5, 'sábado': 5, 'domingo': 6}
                 dia_buscado = dias_python.get(filtro_valor)
                 
                 if dia_buscado is not None:
                     pedidos_resultados = [p for p in todos_pedidos if p.fecha.weekday() == dia_buscado]

        elif filtro_tipo == 'mes':
             meses_map = {'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8, 'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12}
             mes_num = meses_map.get(filtro_valor)
             
             if mes_num:
                 pedidos_resultados = query.filter(extract('month', Pedido.fecha) == mes_num).all()

        total_acumulado = sum(p.total for p in pedidos_resultados)

    return render_template('ventas/ventas.html', pedidos=pedidos_resultados, total=total_acumulado, tipo=filtro_tipo, valor=filtro_valor)

@ventas.route('/detalle_venta/<int:id_pedido>')
def detalle_venta(id_pedido):
    pedido = Pedido.query.get_or_404(id_pedido)
    detalles = db.session.query(DetallePedido, Pizza)\
                         .join(Pizza)\
                         .filter(DetallePedido.id_pedido == id_pedido)\
                         .all()
                         
    return render_template('ventas/detalle.html', pedido=pedido, detalles=detalles)