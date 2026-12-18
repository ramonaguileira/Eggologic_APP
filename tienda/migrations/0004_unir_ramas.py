from django.db import migrations


class Migration(migrations.Migration):
    """Une las migraciones de main (entregas cargadas por Eggologic) con las de Eggo World.

    Las dos ramas tocan campos distintos de Pedido. No se renombra ninguna porque cada una ya
    está aplicada en una base: main en la app en uso, Eggo World en eggologic-pruebas.
    """

    dependencies = [
        ("tienda", "0003_fecha_de_entregas_anteriores"),
        ("tienda", "0003_pedido_de_eggo_world"),
    ]

    operations = []
