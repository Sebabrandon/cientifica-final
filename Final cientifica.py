# main_app.py
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QComboBox, QTableWidget, QTableWidgetItem, 
    QMessageBox, QDateEdit
)
from PyQt5.QtCore import QDate, Qt

from database import DatabaseManager
from gastos import Gasto

class GastoApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SEBINHA SRL")
        self.setGeometry(100, 100, 800, 600)

        # 1. Instanciar la capa de datos
        self.db = DatabaseManager()

        # 2. Configuración de la interfaz
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout_principal = QVBoxLayout(self.central_widget)

        self._crear_widgets_ingreso()
        self._crear_widgets_consulta()
        self.cargar_gastos() # Cargar datos iniciales

    # --- Métodos de Configuración de la UI ---

    def _crear_widgets_ingreso(self):
        """Crea la sección para ingresar nuevos gastos."""
        ingreso_layout = QHBoxLayout()
        
        # Monto
        ingreso_layout.addWidget(QLabel("Monto:"))
        self.txt_monto = QLineEdit()
        self.txt_monto.setPlaceholderText("Ej: 1500.50")
        ingreso_layout.addWidget(self.txt_monto)

        # Categoría
        ingreso_layout.addWidget(QLabel("Categoría:"))
        self.cmb_categoria = QComboBox()
        self.cmb_categoria.addItems(["Sueldos", "Marketing", "Suministros", "Rentas", "Otros"])
        ingreso_layout.addWidget(self.cmb_categoria)

        # Mes
        ingreso_layout.addWidget(QLabel("Mes:"))
        self.date_mes = QDateEdit()
        self.date_mes.setDisplayFormat("yyyy-MM")
        self.date_mes.setDate(QDate.currentDate())
        ingreso_layout.addWidget(self.date_mes)

        # Botón de Guardar
        btn_guardar = QPushButton("Guardar Gasto")
        btn_guardar.clicked.connect(self.guardar_gasto)
        ingreso_layout.addWidget(btn_guardar)

        # Descripción
        ingreso_layout.addWidget(QLabel("Descripción:"))
        self.txt_descripcion = QLineEdit()
        self.txt_descripcion.setPlaceholderText("Opcional: breve descripción del gasto")
        ingreso_layout.addWidget(self.txt_descripcion)

        # Botón Salir
        btn_salir = QPushButton("Salir")
        btn_salir.clicked.connect(self.close)
        ingreso_layout.addWidget(btn_salir)

        self.layout_principal.addLayout(ingreso_layout)

    def _crear_widgets_consulta(self):
        """Crea la sección para filtrar y mostrar gastos."""
        
        # Controles de Filtrado
        filtro_layout = QHBoxLayout()
        filtro_layout.addWidget(QLabel("Filtrar por:"))
        
        self.cmb_filtro_mes = QComboBox()
        self.cmb_filtro_mes.addItem("Todos los meses", "")
        # En una app real, podrías cargar los meses existentes en la DB aquí
        # Por simplicidad, agregaremos algunos meses manualmente para el ejemplo
        for i in range(1, 13):
            mes = f"2025-{i:02d}"
            self.cmb_filtro_mes.addItem(mes, mes)
        filtro_layout.addWidget(self.cmb_filtro_mes)

        self.cmb_filtro_categoria = QComboBox()
        self.cmb_filtro_categoria.addItem("Todas las categorías", "")
        self.cmb_filtro_categoria.addItems(["Sueldos", "Marketing", "Suministros", "Rentas", "Otros"])
        filtro_layout.addWidget(self.cmb_filtro_categoria)

        self.txt_filtro_monto_min = QLineEdit()
        self.txt_filtro_monto_min.setPlaceholderText("Monto Mín")
        filtro_layout.addWidget(self.txt_filtro_monto_min)

        self.txt_filtro_monto_max = QLineEdit()
        self.txt_filtro_monto_max.setPlaceholderText("Monto Máx")
        filtro_layout.addWidget(self.txt_filtro_monto_max)

        btn_filtrar = QPushButton("Aplicar Filtro")
        btn_filtrar.clicked.connect(self.aplicar_filtro)
        filtro_layout.addWidget(btn_filtrar)

        # Botón para eliminar el registro seleccionado
        btn_eliminar = QPushButton("Eliminar seleccionado")
        btn_eliminar.clicked.connect(self.eliminar_gasto_seleccionado)
        filtro_layout.addWidget(btn_eliminar)

        self.layout_principal.addLayout(filtro_layout)

        # Tabla de Resultados
        self.tabla_gastos = QTableWidget()
        self.tabla_gastos.setColumnCount(5)
        self.tabla_gastos.setHorizontalHeaderLabels(["ID", "Monto", "Categoría", "Mes", "Descripción"])
        # Selección por fila para facilitar eliminación
        from PyQt5.QtWidgets import QAbstractItemView
        self.tabla_gastos.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla_gastos.setSelectionMode(QAbstractItemView.SingleSelection)
        self.layout_principal.addWidget(self.tabla_gastos)

    # --- Métodos de Lógica (Controlador) ---

    def guardar_gasto(self):
        """Recupera los datos del formulario y los guarda en la DB."""
        try:
            monto = float(self.txt_monto.text())
            categoria = self.cmb_categoria.currentText()
            # Obtenemos el mes en el formato 'YYYY-MM'
            mes = self.date_mes.date().toString("yyyy-MM")
            descripcion = self.txt_descripcion.text() if hasattr(self, 'txt_descripcion') else None
            
            # Crear el objeto Gasto (aplicación de POO)
            nuevo_gasto = Gasto(monto=monto, categoria=categoria, mes=mes, descripcion=descripcion)
            
            # Guardar en la base de datos
            self.db.insertar_gasto(nuevo_gasto)
            
            QMessageBox.information(self, "Éxito", "Gasto guardado correctamente.")
            
            # Limpiar y actualizar la tabla
            self.txt_monto.clear()
            if hasattr(self, 'txt_descripcion'):
                self.txt_descripcion.clear()
            self.cargar_gastos()
            
        except ValueError:
            QMessageBox.critical(self, "Error de Entrada", "El monto debe ser un número válido.")
        except Exception as e:
            QMessageBox.critical(self, "Error de DB", f"Ocurrió un error al guardar: {e}")

    def aplicar_filtro(self):
        """Recupera los filtros de la interfaz y consulta la DB."""
        filtro = {}
        
        # Filtro por Mes
        mes_data = self.cmb_filtro_mes.currentData()
        if mes_data:
            filtro['mes'] = mes_data
        
        # Filtro por Categoría
        categoria_text = self.cmb_filtro_categoria.currentText()
        if categoria_text != "Todas las categorías":
            filtro['categoria'] = categoria_text

        # Filtro por Monto
        try:
            monto_min = self.txt_filtro_monto_min.text()
            if monto_min:
                filtro['monto_min'] = float(monto_min)
        except ValueError:
            QMessageBox.warning(self, "Filtro Inválido", "El Monto Mínimo debe ser un número.")
            return

        try:
            monto_max = self.txt_filtro_monto_max.text()
            if monto_max:
                filtro['monto_max'] = float(monto_max)
        except ValueError:
            QMessageBox.warning(self, "Filtro Inválido", "El Monto Máximo debe ser un número.")
            return
            
        self.cargar_gastos(filtro=filtro)


    def cargar_gastos(self, filtro={}):
        """Consulta la base de datos y llena la tabla con los resultados."""
        
        # Obtener la lista de objetos Gasto de la DB
        lista_gastos = self.db.obtener_gastos(filtro)

        self.tabla_gastos.setRowCount(len(lista_gastos))
        
        for row, gasto in enumerate(lista_gastos):
            # Columna 0: ID
            self.tabla_gastos.setItem(row, 0, QTableWidgetItem(str(gasto.id_gasto)))
            # Columna 1: Monto
            self.tabla_gastos.setItem(row, 1, QTableWidgetItem(f"{gasto.monto:.2f}"))
            # Columna 2: Categoría
            self.tabla_gastos.setItem(row, 2, QTableWidgetItem(gasto.categoria))
            # Columna 3: Mes
            self.tabla_gastos.setItem(row, 3, QTableWidgetItem(gasto.mes))
            # Columna 4: Descripción (si lo hubiéramos añadido al formulario)
            self.tabla_gastos.setItem(row, 4, QTableWidgetItem(gasto.descripcion or ""))

        # Ajustar el ancho de las columnas
        self.tabla_gastos.resizeColumnsToContents()
        

    def closeEvent(self, event):
        """Se asegura de cerrar la conexión a la DB al cerrar la aplicación."""
        self.db.cerrar_conexion()
        event.accept()

    def eliminar_gasto_seleccionado(self):
        """Elimina el registro seleccionado en la tabla y en la base de datos."""
        fila = self.tabla_gastos.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Seleccionar registro", "Seleccione un registro para eliminar.")
            return

        id_item = self.tabla_gastos.item(fila, 0)
        if id_item is None:
            QMessageBox.warning(self, "Error", "No se pudo determinar el ID del registro seleccionado.")
            return

        try:
            id_gasto = int(id_item.text())
        except ValueError:
            QMessageBox.warning(self, "Error", "ID de registro inválido.")
            return

        respuesta = QMessageBox.question(self, "Confirmar eliminación", f"¿Eliminar gasto con ID {id_gasto}?",
                                         QMessageBox.Yes | QMessageBox.No)
        if respuesta == QMessageBox.Yes:
            try:
                self.db.eliminar_gasto(id_gasto)
                QMessageBox.information(self, "Eliminado", "El registro fue eliminado correctamente.")
                self.cargar_gastos()
            except Exception as e:
                QMessageBox.critical(self, "Error al eliminar", f"No se pudo eliminar el registro: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ventana = GastoApp()
    ventana.show()
    sys.exit(app.exec_())