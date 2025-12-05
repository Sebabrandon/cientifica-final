# gasto.py
class Gasto:
    def __init__(self, monto, categoria, mes, descripcion=None, id_gasto=None):
        self.id_gasto = id_gasto
        self.monto = float(monto)
        self.categoria = categoria
        self.mes = mes  # Formato sugerido: 'YYYY-MM'
        self.descripcion = descripcion

    def __str__(self):
        return f"ID: {self.id_gasto} | Monto: {self.monto:.2f} | Categoría: {self.categoria} | Mes: {self.mes}"