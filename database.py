# database_manager.py
import sqlite3

class DatabaseManager:
    def __init__(self, db_name='gastos_empresa.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._crear_tabla()

    def _crear_tabla(self):
        """Crea la tabla de gastos si no existe."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS gastos (
                id_gasto INTEGER PRIMARY KEY AUTOINCREMENT,
                monto REAL NOT NULL,
                categoria TEXT NOT NULL,
                mes TEXT NOT NULL,
                descripcion TEXT
            )
        """)
        self.conn.commit()

    def insertar_gasto(self, gasto):
        """Inserta un nuevo objeto Gasto en la base de datos."""
        self.cursor.execute("""
            INSERT INTO gastos (monto, categoria, mes, descripcion)
            VALUES (?, ?, ?, ?)
        """, (gasto.monto, gasto.categoria, gasto.mes, gasto.descripcion))
        self.conn.commit()

    def eliminar_gasto(self, id_gasto):
        """Elimina un gasto por su ID."""
        self.cursor.execute("DELETE FROM gastos WHERE id_gasto = ?", (id_gasto,))
        self.conn.commit()

    def obtener_gastos(self, filtro={}):
        """
        Consulta y devuelve gastos. Permite filtrar por mes, categoria o monto.
        filtro es un diccionario: {'mes': 'YYYY-MM', 'categoria': 'nombre', 'monto_min': 100, 'monto_max': 500}
        """
        query = "SELECT * FROM gastos WHERE 1=1"
        parametros = []

        if 'mes' in filtro and filtro['mes']:
            query += " AND mes = ?"
            parametros.append(filtro['mes'])

        if 'categoria' in filtro and filtro['categoria']:
            query += " AND categoria = ?"
            parametros.append(filtro['categoria'])

        if 'monto_min' in filtro and filtro['monto_min'] is not None:
            query += " AND monto >= ?"
            parametros.append(filtro['monto_min'])
        
        if 'monto_max' in filtro and filtro['monto_max'] is not None:
            query += " AND monto <= ?"
            parametros.append(filtro['monto_max'])

        self.cursor.execute(query, tuple(parametros))
        resultados = self.cursor.fetchall()

        # Convertir tuplas de DB a objetos Gasto
        from gastos import Gasto
        gastos_list = []
        for row in resultados:
            # row: (id_gasto, monto, categoria, mes, descripcion)
            gasto_obj = Gasto(monto=row[1], categoria=row[2], mes=row[3], descripcion=row[4], id_gasto=row[0])
            gastos_list.append(gasto_obj)

        return gastos_list

    def cerrar_conexion(self):
        """Cierra la conexión con la base de datos."""
        self.conn.close()