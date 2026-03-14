from flask import flash
from flask import render_template, request, redirect, url_for, session
from . import pedidos

from datetime import date
import forms 
from models import db, Cliente, Pedido, Pizza, DetallePedido
from sqlalchemy import func
from datetime import datetime

@pedidos.route('/', methods=['GET', 'POST'])
def index():
    form = forms.PizzaForm(request.form)

    hoy = date.today()
    ventas_hoy = db.session.query(
        Cliente.nombre, 
        func.sum(Pedido.total).label('total_cliente')
    ).join(Pedido).filter(Pedido.fecha == hoy).group_by(Cliente.id_cliente).all()

    total_dia = sum(venta.total_cliente for venta in ventas_hoy)

    carrito = session.get('carrito', [])


    if request.method == "POST" and form.validate():
        precio_tamano = {'chica': 40.0, 'mediana': 80.0, 'grande': 120.0}
        tamano_seleccionado = form.tamano.data
        precio_base = precio_tamano.get(tamano_seleccionado, 0.0)

        ingredientes_lista = []
        costo_ingredientes = 0.0

        if form.ingredientes_jamon.data:
            ingredientes_lista.append("Jamón")
            costo_ingredientes += 10.0
        
        if form.ingredientes1_pina.data:
            ingredientes_lista.append("Piña")
            costo_ingredientes += 10.0
        
        if form.ingredientes_champiñones.data:
            ingredientes_lista.append("Champiñones")
            costo_ingredientes += 10.0

        ingredientes_str = ", ".join(ingredientes_lista) if ingredientes_lista else "Queso"

        precio_unitario_pizza = precio_base + costo_ingredientes
        num_pizzas = form.num_pizzas.data
        subtotal = precio_unitario_pizza * num_pizzas

        if 'carrito' not in session:
            session['carrito'] = []

        pizza_agregada = {
            'tamano': tamano_seleccionado.capitalize(),
            'ingredientes': ingredientes_str,
            'precio_unitario': precio_unitario_pizza,
            'cantidad': num_pizzas,
            'subtotal': subtotal
        }

        carrito_actual = session['carrito']
        carrito_actual.append(pizza_agregada)
        session['carrito'] = carrito_actual

        session['cliente_temp'] = {
            'nombre': form.nombre.data,
            'direccion': form.direccion.data,
            'telefono': form.telefono.data,
            'fecha_compra': form.fecha_compra.data.strftime('%Y-%m-%d')
        }

        flash('Pizza agregada a la lista', 'success')
        
        return redirect(url_for('pedidos.index'))

    carrito = session.get('carrito', [])
    return render_template('pedidos/pedidos.html', form=form, carrito=carrito, ventas_hoy=ventas_hoy, total_dia=total_dia)

@pedidos.route('/quitar_pizza', methods=['POST'])
def quitar_pizza():
    indice_str = request.form.get('pizza_seleccionada')
    
    if indice_str is not None and 'carrito' in session:
        try:
            indice = int(indice_str)
            carrito_actual = session['carrito']
            
            if 0 <= indice < len(carrito_actual):
                pizza_eliminada = carrito_actual.pop(indice)
                session['carrito'] = carrito_actual
                session.modified = True
                
                flash(f'Pizza de tamaño {pizza_eliminada["tamano"]} eliminada del pedido.', 'info')
            else:
                flash('Selección inválida.', 'danger')
        except ValueError:
             flash('Error al procesar la solicitud.', 'danger')
    else:
        flash('No seleccionaste ninguna pizza para quitar.', 'warning')

    return redirect(url_for('pedidos.index'))


@pedidos.route('/terminar_pedido', methods=['GET'])
def terminar_pedido():
    if 'carrito' not in session or not session['carrito']:
        flash('No hay pizzas en el pedido para terminar.', 'warning')
        return redirect(url_for('pedidos.index'))
    if 'cliente_temp' not in session:
        flash('Faltan los datos del cliente.', 'danger')
        return redirect(url_for('pedidos.index'))

    carrito_actual = session['carrito']
    cliente_data = session['cliente_temp']

    try:
        total_pedido = sum(item['subtotal'] for item in carrito_actual)

        cliente = Cliente.query.filter_by(telefono=cliente_data['telefono']).first()
        if not cliente:
            cliente = Cliente(
                nombre=cliente_data['nombre'],
                direccion=cliente_data['direccion'],
                telefono=cliente_data['telefono']
            )
            db.session.add(cliente)
            db.session.flush()

        fecha_compra = datetime.strptime(cliente_data['fecha_compra'], '%Y-%m-%d').date()
        pedido_nuevo = Pedido(
            id_cliente=cliente.id_cliente,
            fecha=fecha_compra,
            total=total_pedido
        )
        db.session.add(pedido_nuevo)
        db.session.flush()

        for item in carrito_actual:
            pizza_nueva = Pizza(
                tamano=item['tamano'],
                ingredientes=item['ingredientes'],
                precio=item['precio_unitario']
            )
            db.session.add(pizza_nueva)
            db.session.flush()

            detalle_nuevo = DetallePedido(
                id_pedido=pedido_nuevo.id_pedido,
                id_pizza=pizza_nueva.id_pizza,
                cantidad=item['cantidad'],
                subtotal=item['subtotal']
            )
            db.session.add(detalle_nuevo)

        db.session.commit()

        session.pop('carrito', None)
        session.pop('cliente_temp', None)

        flash(f'Pedido terminado correctamente. Total a pagar: ${total_pedido:.2f}', 'success')

    except Exception as e:
        db.session.rollback()
        print(f"Error al guardar en BD: {e}")
        flash('Ocurrió un error al intentar guardar el pedido en la base de datos.', 'danger')

    return redirect(url_for('pedidos.index'))


