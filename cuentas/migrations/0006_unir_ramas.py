from django.db import migrations


class Migration(migrations.Migration):
    """Une dos 0005 que hacen lo mismo (teléfono y dirección opcionales).

    Una vino por main y ya está aplicada en la app en uso; la otra vino por la rama de Eggo World
    y está aplicada en eggologic-pruebas. No se borra ninguna: cada base aplica la que le falta,
    que no cambia nada porque el campo ya está así.
    """

    dependencies = [
        ("cuentas", "0005_alter_cliente_direccion_alter_cliente_telefono"),
        ("cuentas", "0005_cliente_datos_opcionales"),
    ]

    operations = []
