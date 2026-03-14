from wtforms import SelectField
from wtforms import StringField, RadioField, BooleanField, IntegerField, DateField
from wtforms import Form
from wtforms import validators

class PizzaForm(Form):
    nombre = StringField('Nombre', [
        validators.DataRequired(message='El nombre es requerido')
    ])

    direccion = StringField('Dirección', [
        validators.DataRequired(message='La dirección es obligatoria')
    ])

    telefono = StringField('Telefono', [
        validators.DataRequired(message="El telefono es requerido")
    ])

    fecha_compra = DateField('Fecha de compra', [validators.DataRequired(message="La fecha de compra es requerida")])

    tamano = RadioField('Tamaño de la pizza', choices=[
        ('chica', 'Chica $40'),
        ('mediana', 'Mediana $80'),
        ('grande', 'Grande $120')
    ], validators=[validators.DataRequired(message='El tamaño de la pizza es requerido')])

    ingredientes_jamon = BooleanField('Jamón $10')
    ingredientes1_pina = BooleanField('Piña $10')
    ingredientes_champiñones = BooleanField('Champiñones $10')

    num_pizzas = IntegerField('Num. de Pizzas', [
        validators.DataRequired(message="El numero de pizzas es requerido"),
        validators.NumberRange(min=1, message="Debe pedir al menos una pizza")
    ])

class ConsultaVentasForm(Form):
    tipo_filtro = SelectField('Filtrar por: ', choices=[
        ('dia', 'Dia de la semana'),
        ('mes', 'Mes')
    ])

    valor_filtro = StringField('Valor (ej. Lunes, Enero)')
    