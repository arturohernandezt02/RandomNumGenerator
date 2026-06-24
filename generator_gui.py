import math
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ==========================================
# LÓGICA MATEMÁTICA DEL GENERADOR (GLC)
# ==========================================

def calcular_mcd(x, y):
    """Calcula el Máximo Común Divisor usando el algoritmo de Euclides."""
    while y:
        x, y = y, x % y
    return abs(x)

def obtener_factores_primos(n):
    """Devuelve un conjunto con los factores primos de un número entero n."""
    factores = set()
    # Dividir por 2 sucesivamente
    while n % 2 == 0:
        factores.add(2)
        n //= 2
    # Probar divisores impares
    divisor = 3
    limit = int(math.isqrt(n))
    while divisor <= limit:
        while n % divisor == 0:
            factores.add(divisor)
            n //= divisor
        divisor += 2
        limit = int(math.isqrt(n))
    if n > 1:
        factores.add(n)
    return factores

def verificar_hull_dobell(a, c, m):
    """
    Verifica las condiciones del Teorema de Hull-Dobell para asegurar período completo.
    Retorna (cumple: bool, explicaciones: list of str).
    """
    explicaciones = []
    cumple_mcd = False
    cumple_primos = True
    cumple_div_4 = True

    # 1. c y m son primos relativos
    mcd = calcular_mcd(c, m)
    if mcd == 1:
        cumple_mcd = True
        explicaciones.append("✔ MCD(c, m) = 1 (c y m son primos relativos).")
    else:
        explicaciones.append(f"✘ MCD(c, m) = {mcd} (No son primos relativos, deben compartir solo el divisor 1).")

    # 2. (a - 1) es divisible por todos los factores primos de m
    factores_m = obtener_factores_primos(m)
    diferencia_a = a - 1
    detalles_primos = []
    
    if not factores_m:
        cumple_primos = False
        explicaciones.append("✘ El módulo m debe ser mayor a 1.")
    else:
        for p in factores_m:
            if diferencia_a % p == 0:
                detalles_primos.append(f"{p} (Sí)")
            else:
                detalles_primos.append(f"{p} (No)")
                cumple_primos = False
        
        primos_str = ", ".join(detalles_primos)
        if cumple_primos:
            explicaciones.append(f"✔ (a - 1) = {diferencia_a} es divisible por todos los factores primos de m ({primos_str}).")
        else:
            explicaciones.append(f"✘ (a - 1) = {diferencia_a} NO es divisible por todos los factores primos de m ({primos_str}).")

    # 3. Si m es divisible por 4, entonces (a - 1) es divisible por 4
    if m % 4 == 0:
        if diferencia_a % 4 == 0:
            explicaciones.append("✔ m es divisible por 4 y (a - 1) también es divisible por 4.")
        else:
            cumple_div_4 = False
            explicaciones.append(f"✘ m es divisible por 4 pero (a - 1) = {diferencia_a} NO es divisible por 4.")
    else:
        explicaciones.append("✔ m no es divisible por 4 (esta condición se omite).")

    todas_cumplen = cumple_mcd and cumple_primos and cumple_div_4
    return todas_cumplen, explicaciones

def generar_secuencia_glc(x0, a, c, m):
    """
    Genera los números enteros Xi y normalizados Ui (entre 0 y 1).
    Detecta el período real basándose en cuándo se vuelve a repetir un valor previo.
    """
    secuencia_x = []
    secuencia_u = []
    vistos = {}
    
    x_actual = x0
    index = 0
    periodo_real = 0
    repetido = False

    # Generamos hasta detectar ciclo o hasta un límite práctico (máximo m, o al menos 20000 para no bloquear memoria)
    limite_maximo = max(m, 4096 * 4)
    
    while index < limite_maximo:
        if x_actual in vistos:
            periodo_real = index
            repetido = True
            break
        
        vistos[x_actual] = index
        secuencia_x.append(x_actual)
        secuencia_u.append(x_actual / m)
        
        # Siguiente valor congruencial
        x_actual = (a * x_actual + c) % m
        index += 1
        
    if not repetido:
        periodo_real = len(secuencia_x)
        
    return secuencia_x, secuencia_u, periodo_real


# ==========================================
# INTERFAZ GRÁFICA DE USUARIO (GUI)
# ==========================================

class AppGenerador:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador Congruencial Lineal (GLC) - Simulación")
        self.root.geometry("820x720")
        self.root.minsize(780, 650)
        
        # Paleta de Colores Moderna (Estilo Oscuro)
        self.COLOR_BG = "#1A1A1A"
        self.COLOR_PANEL = "#262626"
        self.COLOR_ACCENT = "#007ACC"
        self.COLOR_ACCENT_HOVER = "#005999"
        self.COLOR_TEXT = "#E0E0E0"
        self.COLOR_TEXT_MUTED = "#AAAAAA"
        self.COLOR_SUCCESS = "#4CAF50"
        self.COLOR_WARNING = "#FF9800"
        self.COLOR_DANGER = "#F44336"
        
        # Configurar colores del fondo de la ventana principal
        self.root.configure(bg=self.COLOR_BG)
        
        # Configurar estilos de ttk
        self.estilos = ttk.Style()
        self.estilos.theme_use("clam")
        
        # Estilos personalizados para ttk
        self.estilos.configure("Treeview", 
                               background=self.COLOR_PANEL, 
                               foreground=self.COLOR_TEXT,
                               fieldbackground=self.COLOR_PANEL,
                               rowheight=25,
                               bordercolor="#333333",
                               borderwidth=1)
        self.estilos.map("Treeview", background=[("selected", "#094771")])
        self.estilos.configure("Treeview.Heading", 
                               background="#333333", 
                               foreground="#FFFFFF",
                               relief="flat")
        
        self.estilos.configure("TScrollbar", 
                               background=self.COLOR_PANEL, 
                               troughcolor=self.COLOR_BG)

        # Variables para los inputs
        self.var_x0 = tk.StringVar(value="17")
        self.var_a = tk.StringVar(value="201")
        self.var_c = tk.StringVar(value="1537")
        self.var_m = tk.StringVar(value="4096")
        
        # Resultados de la generación actual
        self.lista_x = []
        self.lista_u = []
        self.periodo_actual = 0
        self.hull_dobell_cumple = False

        self._crear_interfaz()
        
    def _crear_interfaz(self):
        # Contenedor Principal con padding
        self.frame_principal = tk.Frame(self.root, bg=self.COLOR_BG, padx=20, pady=20)
        self.frame_principal.pack(fill="both", expand=True)

        # TÍTULO DE LA APLICACIÓN
        label_titulo = tk.Label(
            self.frame_principal, 
            text="Generador Congruencial Lineal (GLC)", 
            font=("Segoe UI", 18, "bold"), 
            bg=self.COLOR_BG, 
            fg="#FFFFFF"
        )
        label_titulo.pack(anchor="w", pady=(0, 5))
        
        label_subtitulo = tk.Label(
            self.frame_principal, 
            text="Práctica de Generación de Números Pseudoaleatorios (m ≥ 4096)", 
            font=("Segoe UI", 10), 
            bg=self.COLOR_BG, 
            fg=self.COLOR_TEXT_MUTED
        )
        label_subtitulo.pack(anchor="w", pady=(0, 20))

        # PANEL DE PARÁMETROS (ENTRADAS)
        self.panel_inputs = tk.LabelFrame(
            self.frame_principal, 
            text=" Configuración de Parámetros ", 
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_PANEL, 
            fg="#FFFFFF", 
            padx=15, 
            pady=15, 
            bd=1, 
            relief="solid"
        )
        self.panel_inputs.pack(fill="x", pady=(0, 15))
        
        # Grid para colocar las entradas de manera ordenada
        inputs_info = [
            ("Semilla (X₀):", self.var_x0, 0, 0),
            ("Multiplicador (a):", self.var_a, 0, 2),
            ("Incremento (c):", self.var_c, 1, 0),
            ("Módulo (m):", self.var_m, 1, 2)
        ]
        
        for texto, var, fila, col in inputs_info:
            label = tk.Label(
                self.panel_inputs, 
                text=texto, 
                font=("Segoe UI", 10), 
                bg=self.COLOR_PANEL, 
                fg=self.COLOR_TEXT,
                anchor="e"
            )
            label.grid(row=fila, column=col, padx=(10, 5), pady=8, sticky="w")
            
            entry = tk.Entry(
                self.panel_inputs, 
                textvariable=var, 
                font=("Segoe UI", 10), 
                bg="#333333", 
                fg="#FFFFFF", 
                insertbackground="#FFFFFF", 
                bd=1, 
                relief="solid", 
                width=15
            )
            entry.grid(row=fila, column=col+1, padx=(0, 20), pady=8, sticky="w")

        # Botones del Panel de Parámetros
        self.frame_botones_input = tk.Frame(self.panel_inputs, bg=self.COLOR_PANEL)
        self.frame_botones_input.grid(row=2, column=0, columnspan=4, pady=(15, 0), sticky="e")
        
        btn_sugeridos = tk.Button(
            self.frame_botones_input,
            text="Cargar Sugeridos (Periodo 4096)",
            font=("Segoe UI", 9, "bold"),
            bg="#424242",
            fg="#FFFFFF",
            activebackground="#555555",
            activeforeground="#FFFFFF",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._cargar_sugeridos
        )
        btn_sugeridos.pack(side="left", padx=(0, 10))
        
        # Efecto hover para botón sugeridos
        btn_sugeridos.bind("<Enter>", lambda e: btn_sugeridos.configure(bg="#4F4F4F"))
        btn_sugeridos.bind("<Leave>", lambda e: btn_sugeridos.configure(bg="#424242"))

        btn_generar = tk.Button(
            self.frame_botones_input,
            text="Generar Secuencia",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_ACCENT,
            fg="#FFFFFF",
            activebackground=self.COLOR_ACCENT_HOVER,
            activeforeground="#FFFFFF",
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            command=self._generar_y_validar
        )
        btn_generar.pack(side="left")
        
        btn_generar.bind("<Enter>", lambda e: btn_generar.configure(bg=self.COLOR_ACCENT_HOVER))
        btn_generar.bind("<Leave>", lambda e: btn_generar.configure(bg=self.COLOR_ACCENT))

        # PANEL DEL TEOREMA DE HULL-DOBELL & ESTADÍSTICAS
        self.panel_analisis = tk.Frame(self.frame_principal, bg=self.COLOR_BG)
        self.panel_analisis.pack(fill="x", pady=(0, 15))
        
        # Columna Izquierda: Estatus Hull-Dobell
        self.frame_hull = tk.LabelFrame(
            self.panel_analisis, 
            text=" Validación Teorema de Hull-Dobell ", 
            font=("Segoe UI", 9, "bold"),
            bg=self.COLOR_PANEL, 
            fg="#FFFFFF", 
            padx=10, 
            pady=10,
            bd=1,
            relief="solid"
        )
        self.frame_hull.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.lbl_hull_status = tk.Label(
            self.frame_hull, 
            text="Pendiente de ejecución", 
            font=("Segoe UI", 10, "bold"), 
            bg=self.COLOR_PANEL, 
            fg=self.COLOR_TEXT_MUTED,
            anchor="w"
        )
        self.lbl_hull_status.pack(fill="x", pady=(0, 5))
        
        self.txt_hull_detalles = tk.Text(
            self.frame_hull, 
            font=("Segoe UI", 8), 
            bg="#1E1E1E", 
            fg=self.COLOR_TEXT, 
            height=4, 
            wrap="word",
            bd=0,
            padx=5,
            pady=5
        )
        self.txt_hull_detalles.pack(fill="both", expand=True)
        self.txt_hull_detalles.config(state="disabled")

        # Columna Derecha: Estadísticas
        self.frame_estadisticas = tk.LabelFrame(
            self.panel_analisis, 
            text=" Estadísticas y Periodo ", 
            font=("Segoe UI", 9, "bold"),
            bg=self.COLOR_PANEL, 
            fg="#FFFFFF", 
            padx=10, 
            pady=10,
            bd=1,
            relief="solid",
            width=300
        )
        self.frame_estadisticas.pack(side="right", fill="both")
        
        self.lbl_est_periodo = tk.Label(
            self.frame_estadisticas, 
            text="Periodo Detectado: --", 
            font=("Segoe UI", 10), 
            bg=self.COLOR_PANEL, 
            fg=self.COLOR_TEXT, 
            anchor="w"
        )
        self.lbl_est_periodo.pack(fill="x", pady=2)
        
        self.lbl_est_promedio = tk.Label(
            self.frame_estadisticas, 
            text="Promedio (U): --", 
            font=("Segoe UI", 10), 
            bg=self.COLOR_PANEL, 
            fg=self.COLOR_TEXT, 
            anchor="w"
        )
        self.lbl_est_promedio.pack(fill="x", pady=2)
        
        self.lbl_est_varianza = tk.Label(
            self.frame_estadisticas, 
            text="Varianza (U): --", 
            font=("Segoe UI", 10), 
            bg=self.COLOR_PANEL, 
            fg=self.COLOR_TEXT, 
            anchor="w"
        )
        self.lbl_est_varianza.pack(fill="x", pady=2)

        # PANEL DE RESULTADOS (TABLA DE NÚMEROS)
        self.panel_resultados = tk.Frame(self.frame_principal, bg=self.COLOR_BG)
        self.panel_resultados.pack(fill="both", expand=True)
        
        # BOTÓN EXPORTAR Y RESUMEN INFERIOR (Empaquetado primero al fondo)
        self.frame_inferior = tk.Frame(self.panel_resultados, bg=self.COLOR_BG)
        self.frame_inferior.pack(side="bottom", fill="x", pady=(10, 0))
        
        self.lbl_total_filas = tk.Label(
            self.frame_inferior, 
            text="Lista vacía. Ingrese parámetros y presione Generar.", 
            font=("Segoe UI", 9, "italic"), 
            bg=self.COLOR_BG, 
            fg=self.COLOR_TEXT_MUTED
        )
        self.lbl_total_filas.pack(side="left", pady=5)
        
        self.btn_exportar = tk.Button(
            self.frame_inferior,
            text="Guardar en Archivo...",
            font=("Segoe UI", 10, "bold"),
            bg="#2E7D32",
            fg="#FFFFFF",
            activebackground="#1B5E20",
            activeforeground="#FFFFFF",
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            state="disabled",
            command=self._exportar_archivo
        )
        self.btn_exportar.pack(side="right")
        
        self.btn_exportar.bind("<Enter>", lambda e: self.btn_exportar.configure(bg="#1B5E20") if self.btn_exportar["state"] == "normal" else None)
        self.btn_exportar.bind("<Leave>", lambda e: self.btn_exportar.configure(bg="#2E7D32") if self.btn_exportar["state"] == "normal" else None)
        
        # Contenedor para la tabla con barra de scroll (Empaquetado después, llena el espacio superior restante)
        self.frame_tabla = tk.Frame(self.panel_resultados, bg=self.COLOR_PANEL, bd=1, relief="solid")
        self.frame_tabla.pack(side="top", fill="both", expand=True)
        
        # Configurando el widget Treeview
        columnas = ("idx", "xi", "ui")
        self.tabla = ttk.Treeview(self.frame_tabla, columns=columnas, show="headings", style="Treeview")
        self.tabla.heading("idx", text="índice (i)")
        self.tabla.heading("xi", text="Entero generado (Xi)")
        self.tabla.heading("ui", text="Pseudoaleatorio Normalizado (Ui)")
        
        self.tabla.column("idx", width=80, anchor="center")
        self.tabla.column("xi", width=180, anchor="center")
        self.tabla.column("ui", width=260, anchor="center")
        
        # Scrollbar vertical
        scrollbar = ttk.Scrollbar(self.frame_tabla, orient="vertical", command=self.tabla.yview, style="TScrollbar")
        self.tabla.configure(yscrollcommand=scrollbar.set)
        
        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # ==========================================
    # MANEJADORES DE EVENTOS Y LÓGICA DE LA APP
    # ==========================================

    def _cargar_sugeridos(self):
        """Carga parámetros optimizados para generar un periodo completo de exactamente 4096."""
        self.var_x0.set("17")
        self.var_a.set("201")
        self.var_c.set("1537")
        self.var_m.set("4096")

    def _generar_y_validar(self):
        # 1. Obtener y validar entradas numéricas
        try:
            x0 = int(self.var_x0.get())
            a = int(self.var_a.get())
            c = int(self.var_c.get())
            m = int(self.var_m.get())
        except ValueError:
            messagebox.showerror("Error de Entrada", "Todos los parámetros deben ser números enteros.")
            return
            
        if x0 < 0 or a <= 0 or c < 0 or m <= 0:
            messagebox.showerror("Error de Rango", "Los parámetros deben cumplir:\n- Semilla X₀ ≥ 0\n- Multiplicador a > 0\n- Incremento c ≥ 0\n- Módulo m > 0")
            return
            
        if x0 >= m:
            messagebox.showerror("Error de Rango", "La semilla X₀ debe ser estrictamente menor que el módulo m (X₀ < m).")
            return

        # Advertencia en caso de que sea menor a 4096 (las instrucciones piden al menos 4096 números)
        if m < 4096:
            continuar = messagebox.askyesno(
                "Aviso de Módulo Pequeño", 
                "El módulo 'm' es menor que 4096. Para obtener un periodo completo de al menos 4096 números pseudoaleatorios, se recomienda utilizar un módulo mayor o igual a 4096.\n\n¿Desea continuar de todos modos?"
            )
            if not continuar:
                return

        # 2. Validar Teorema de Hull-Dobell
        cumple_hd, detalles = verificar_hull_dobell(a, c, m)
        self.hull_dobell_cumple = cumple_hd
        
        # Actualizar Panel Hull-Dobell en la GUI
        self.txt_hull_detalles.config(state="normal")
        self.txt_hull_detalles.delete("1.0", tk.END)
        self.txt_hull_detalles.insert(tk.END, "\n".join(detalles))
        self.txt_hull_detalles.config(state="disabled")
        
        if cumple_hd:
            self.lbl_hull_status.config(text="✔ CUMPLE EL TEOREMA (PERIODO COMPLETO GARANTIZADO)", fg=self.COLOR_SUCCESS)
        else:
            self.lbl_hull_status.config(text="⚠ NO CUMPLE EL TEOREMA (PERIODO INCOMPLETO POSIBLE)", fg=self.COLOR_WARNING)

        # 3. Generar Secuencia GLC
        self.lista_x, self.lista_u, self.periodo_actual = generar_secuencia_glc(x0, a, c, m)
        
        # 4. Calcular Estadísticas
        total_numeros = len(self.lista_x)
        promedio = sum(self.lista_u) / total_numeros if total_numeros > 0 else 0
        # Varianza
        desviaciones_sq = [(ui - promedio) ** 2 for ui in self.lista_u]
        varianza = sum(desviaciones_sq) / total_numeros if total_numeros > 1 else 0

        # Actualizar Etiquetas de Estadísticas
        self.lbl_est_periodo.config(
            text=f"Periodo Detectado: {self.periodo_actual} {'(Completo)' if self.periodo_actual == m else '(Incompleto)'}",
            fg=self.COLOR_SUCCESS if self.periodo_actual == m else self.COLOR_WARNING
        )
        self.lbl_est_promedio.config(text=f"Promedio (U): {promedio:.6f}  (Teórico: 0.50)")
        self.lbl_est_varianza.config(text=f"Varianza (U): {varianza:.6f}  (Teórica: 0.0833)")

        # 5. Rellenar Tabla en la GUI
        # Borrar registros previos de la tabla
        for item in self.tabla.get_children():
            self.tabla.delete(item)
            
        # Insertar registros (mostramos un límite en la UI si son muchísimos para no congelar la pantalla, pero generamos todos)
        limite_ui = 5000
        for i in range(min(total_numeros, limite_ui)):
            self.tabla.insert("", "end", values=(i, self.lista_x[i], f"{self.lista_u[i]:.8f}"))
            
        # Actualizar etiqueta inferior
        if total_numeros > limite_ui:
            self.lbl_total_filas.config(
                text=f"Mostrando los primeros {limite_ui} números de {total_numeros} generados (Periodo real: {self.periodo_actual}).",
                fg=self.COLOR_TEXT
            )
        else:
            self.lbl_total_filas.config(
                text=f"Se generaron {total_numeros} números antes de iniciar periodo (Periodo real: {self.periodo_actual}).",
                fg=self.COLOR_TEXT
            )
            
        # Habilitar botón de exportar
        self.btn_exportar.config(state="normal", bg="#2E7D32")

    def _exportar_archivo(self):
        """Exporta los parámetros de simulación y la lista completa de números generados a un archivo TXT."""
        if not self.lista_x:
            return
            
        ruta_archivo = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")],
            title="Guardar Parámetros y Secuencia"
        )
        
        if not ruta_archivo:
            return # El usuario canceló la selección del archivo
            
        try:
            with open(ruta_archivo, "w", encoding="utf-8") as f:
                # Escribir encabezado
                f.write("==================================================\n")
                f.write("     REPORTE DE GENERACIÓN DE NÚMEROS ALEATORIOS\n")
                f.write("        MÉTODO CONGRUENCIAL LINEAL (GLC)\n")
                f.write("==================================================\n\n")
                
                # Escribir parámetros del modelo
                f.write("PARÁMETROS UTILIZADOS:\n")
                f.write(f"- Semilla (X0): {self.var_x0.get()}\n")
                f.write(f"- Multiplicador (a): {self.var_a.get()}\n")
                f.write(f"- Incremento (c): {self.var_c.get()}\n")
                f.write(f"- Módulo (m): {self.var_m.get()}\n\n")
                
                # Escribir validación de Hull-Dobell
                f.write("ANÁLISIS DE PERIODO COMPLETO (Teorema de Hull-Dobell):\n")
                cumple_str = "SÍ CUMPLE" if self.hull_dobell_cumple else "NO CUMPLE"
                f.write(f"- Estado de validación: {cumple_str}\n")
                f.write(f"- Período real detectado: {self.periodo_actual} números\n\n")
                
                # Escribir estadísticas estadísticas de uniformidad simples
                total_numeros = len(self.lista_x)
                promedio = sum(self.lista_u) / total_numeros if total_numeros > 0 else 0
                desviaciones_sq = [(ui - promedio) ** 2 for ui in self.lista_u]
                varianza = sum(desviaciones_sq) / total_numeros if total_numeros > 1 else 0
                
                f.write("PROPIEDADES ESTADÍSTICAS:\n")
                f.write(f"- Cantidad de números generados: {total_numeros}\n")
                f.write(f"- Promedio de la muestra: {promedio:.8f} (Valor teórico esperado: 0.5)\n")
                f.write(f"- Varianza de la muestra: {varianza:.8f} (Valor teórico esperado: 0.0833)\n\n")
                
                # Escribir la lista de números
                f.write("SECUENCIA GENERADA:\n")
                f.write(f"{'índice (i)':<12} | {'Xi':<12} | {'Ui (Pseudoaleatorio)'}\n")
                f.write("-" * 55 + "\n")
                for i in range(total_numeros):
                    f.write(f"{i:<12} | {self.lista_x[i]:<12} | {self.lista_u[i]:.8f}\n")
            
            messagebox.showinfo("Exportación Exitosa", f"Los parámetros y los {total_numeros} números fueron guardados correctamente en:\n{ruta_archivo}")
            
        except Exception as e:
            messagebox.showerror("Error al Guardar", f"Ocurrió un error al intentar escribir el archivo:\n{str(e)}")


if __name__ == "__main__":
    ventana = tk.Tk()
    app = AppGenerador(ventana)
    ventana.mainloop()
