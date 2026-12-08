"""Interfaz grafica de la calculadora de tablas de verdad.

La capa visual esta implementada con Tkinter/ttk y no requiere paquetes externos.
La logica de calculo continua en servicio.py y SWI-Prolog.
"""
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime, timezone, timedelta
from servicio import (consultar, exportar_csv, guardar_historial, leer_historial,
                      ejecutar_casos, directorio_usuario)


# Paleta de interfaz
BG = '#F4F6FB'
SURFACE = '#FFFFFF'
SURFACE_SOFT = '#F8F9FD'
INK = '#20243A'
MUTED = '#747B91'
BORDER = '#E8EAF2'
PRIMARY = '#6657E8'
PRIMARY_DARK = '#5546D6'
PRIMARY_SOFT = '#EFEDFF'
TEAL = '#159B91'
GREEN_SOFT = '#EAF8F1'
RED_SOFT = '#FFF0F0'
DARK = '#171B34'
FONT = 'Segoe UI'
BOGOTA = timezone(timedelta(hours=-5))


def _round_points(x1, y1, x2, y2, radius=12):
    """Coordenadas para un rectangulo redondeado en un Canvas."""
    r = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
    return [
        x1+r, y1, x2-r, y1, x2-r/2, y1, x2, y1+r/2,
        x2, y1+r, x2, y2-r, x2, y2-r/2, x2-r/2, y2,
        x2-r, y2, x1+r, y2, x1+r/2, y2, x1, y2-r/2,
        x1, y2-r, x1, y1+r, x1, y1+r/2, x1+r/2, y1,
    ]


class BotonRedondeado(tk.Canvas):
    """Boton dibujado en Canvas para evitar el aspecto cuadrado de Tk clasico."""
    def __init__(self, parent, text, command, variant='secondary', width=None,
                 height=42, font_size=10, **kwargs):
        self.text = text
        self.command = command
        self.variant = variant
        self.height = height
        self.font_size = font_size
        self.enabled = True
        self.hover = False
        self.selected = False
        width = width or max(76, int(len(text) * (font_size * .72) + 34))
        super().__init__(parent, width=width, height=height, bd=0,
                         highlightthickness=0, relief='flat', cursor='hand2',
                         bg=kwargs.pop('bg', parent.cget('bg')))
        self.width = width
        self._draw()
        self.bind('<Enter>', self._enter)
        self.bind('<Leave>', self._leave)
        self.bind('<Button-1>', self._click)
        self.bind('<Return>', self._click)
        self.bind('<space>', self._click)
        self.configure(takefocus=1)

    def _colors(self):
        if not self.enabled:
            return '#F0F1F5', '#A6AABC', '#A6AABC'
        if self.variant == 'primary':
            return (PRIMARY_DARK if self.hover else PRIMARY), '#FFFFFF', PRIMARY
        if self.variant == 'soft':
            return ( '#E4E0FF' if self.hover else PRIMARY_SOFT), PRIMARY, PRIMARY_SOFT
        if self.variant == 'dark':
            return ('#343A5B' if self.hover else DARK), '#FFFFFF', DARK
        if self.variant == 'danger':
            return ('#FFE1E1' if self.hover else RED_SOFT), '#C34C55', RED_SOFT
        if self.selected:
            return PRIMARY, '#FFFFFF', PRIMARY
        return ('#F0F1F8' if self.hover else '#F7F8FC'), INK, BORDER

    def _draw(self):
        self.delete('all')
        fill, fg, outline = self._colors()
        self.create_polygon(_round_points(1, 1, self.width-1, self.height-1, 11),
                            smooth=True, splinesteps=20, fill=fill, outline=outline,
                            width=1 if self.variant == 'secondary' and not self.selected else 0)
        self.create_text(self.width/2, self.height/2, text=self.text, fill=fg,
                         font=(FONT, self.font_size, 'bold'), anchor='center')

    def _enter(self, _event=None):
        self.hover = True
        self._draw()

    def _leave(self, _event=None):
        self.hover = False
        self._draw()

    def _click(self, _event=None):
        if self.enabled and callable(self.command):
            self.command()
        return 'break'

    def set_selected(self, selected):
        self.selected = bool(selected)
        self._draw()

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        self.configure(cursor='hand2' if self.enabled else 'arrow')
        self._draw()


class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Calculadora de tablas de verdad | Grupo 1')
        self.geometry('1200x800')
        self.minsize(960, 680)
        self.configure(bg=BG)
        self.datos = None
        self.activo = None
        self.resultado_ventana = None
        self.tabla_ui = None
        self.resumen = tk.StringVar(value='Tu espacio de trabajo está listo.')
        self.detalle = tk.StringVar(value='Escribe una fórmula para comenzar a explorar sus valores de verdad.')

        cfg = directorio_usuario()/'config.json'
        if cfg.exists():
            try:
                os.environ['SWIPL'] = json.loads(cfg.read_text(encoding='utf-8'))['swipl']
            except (ValueError, KeyError, OSError):
                pass

        self._configurar_estilos()
        self._construir_interfaz()
        self._mostrar_pagina('tabla')
        self.activo = self.formula

    def _configurar_estilos(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use('clam')
        except tk.TclError:
            pass
        estilo.configure('Modern.Treeview', background=SURFACE, fieldbackground=SURFACE,
                         foreground=INK, font=(FONT, 11), rowheight=38,
                         borderwidth=0, relief='flat')
        estilo.configure('Modern.Treeview.Heading', background='#F0F1F8',
                         foreground='#4E5570', font=(FONT, 10, 'bold'),
                         padding=(12, 13), relief='flat', borderwidth=0)
        estilo.map('Modern.Treeview', background=[('selected', PRIMARY_SOFT)],
                   foreground=[('selected', PRIMARY_DARK)])
        estilo.configure('Vertical.TScrollbar', background='#E3E5EF',
                         troughcolor=SURFACE_SOFT, bordercolor=SURFACE_SOFT,
                         arrowcolor=MUTED, width=12)
        estilo.configure('Horizontal.TScrollbar', background='#E3E5EF',
                         troughcolor=SURFACE_SOFT, bordercolor=SURFACE_SOFT,
                         arrowcolor=MUTED, width=12)

    def _construir_interfaz(self):
        # Encabezado principal
        header = tk.Frame(self, bg=DARK, height=112)
        header.pack(fill='x')
        header.pack_propagate(False)
        marca = tk.Frame(header, bg='#292E50', width=48, height=48)
        marca.pack(side='left', padx=(28, 15), pady=27)
        marca.pack_propagate(False)
        tk.Label(marca, text='∴', bg='#292E50', fg='#BDB6FF',
                 font=(FONT, 24, 'bold')).pack(expand=True)
        titular = tk.Frame(header, bg=DARK)
        titular.pack(side='left', fill='y', pady=20)
        tk.Label(titular, text='Calculadora de tablas de verdad', bg=DARK,
                 fg='#FFFFFF', font=(FONT, 21, 'bold')).pack(anchor='w')
        tk.Label(titular,
                 text='Lógica y Representación del Conocimiento  ·  Grupo 1  ·  Universidad de Pamplona',
                 bg=DARK, fg='#B9C0D9', font=(FONT, 10)).pack(anchor='w', pady=(5, 0))
        sello = tk.Label(header, text='UNIVERSIDAD DE PAMPLONA', bg='#242947', fg='#D4D7E8',
                         font=(FONT, 8, 'bold'), padx=13, pady=8)
        sello.pack(side='right', padx=28, pady=36)

        # Navegacion tipo segmentada
        nav_wrap = tk.Frame(self, bg=BG)
        nav_wrap.pack(fill='x', padx=28, pady=(20, 10))
        tk.Label(nav_wrap, text='ESPACIO DE TRABAJO', bg=BG, fg=MUTED,
                 font=(FONT, 8, 'bold')).pack(side='left', padx=(2, 18))
        nav = tk.Frame(nav_wrap, bg='#E9EAF2', padx=4, pady=4)
        nav.pack(side='left')
        self.nav_buttons = {}
        for key, label in [('tabla', 'Tabla y clasificación'),
                           ('equivalencia', 'Equivalencia'),
                           ('argumento', 'Validez de argumentos')]:
            b = BotonRedondeado(nav, label, lambda k=key: self._mostrar_pagina(k),
                                variant='secondary', height=36,
                                width={'tabla': 176, 'equivalencia': 132, 'argumento': 184}[key],
                                font_size=9, bg='#E9EAF2')
            b.pack(side='left', padx=2)
            self.nav_buttons[key] = b

        # Contenedor de paginas
        self.workspace = tk.Frame(self, bg=BG)
        self.workspace.pack(fill='both', expand=True, padx=28, pady=(0, 12))
        self.paginas = {}
        self._crear_pagina_tabla()
        self._crear_pagina_equivalencia()
        self._crear_pagina_argumento()

        # Barra inferior persistente: las cinco acciones originales
        dock_outer = tk.Frame(self, bg=BG)
        dock_outer.pack(fill='x', padx=28, pady=(0, 22))
        dock = tk.Frame(dock_outer, bg=SURFACE, highlightbackground=BORDER,
                        highlightthickness=1, padx=16, pady=12)
        dock.pack(fill='x')
        dock_info = tk.Frame(dock, bg=SURFACE)
        dock_info.pack(side='left', padx=(0, 18))
        tk.Label(dock_info, text='HERRAMIENTAS', bg=SURFACE, fg=MUTED,
                 font=(FONT, 8, 'bold')).pack(anchor='w')
        tk.Label(dock_info, text='Acciones rápidas', bg=SURFACE, fg=INK,
                 font=(FONT, 10, 'bold')).pack(anchor='w', pady=(2, 0))
        acciones = tk.Frame(dock, bg=SURFACE)
        acciones.pack(side='left', fill='x', expand=True)
        botones = [
            ('Historial', self.historial, 'secondary', 104),
            ('Ejecutar pruebas', self.pruebas, 'secondary', 132),
            ('Ayuda', self.ayuda, 'secondary', 88),
            ('Configurar Prolog', self.configurar, 'secondary', 145),
        ]
        self.botones_accion = {}
        for nombre, fn, variant, width in botones:
            b = BotonRedondeado(acciones, nombre, fn, variant=variant,
                                width=width, height=40, font_size=9, bg=SURFACE)
            b.pack(side='left', padx=(0, 8))
            self.botones_accion[nombre] = b

    def _crear_intro(self, parent, eyebrow, titulo, descripcion):
        intro = tk.Frame(parent, bg=BG)
        intro.pack(fill='x', pady=(5, 16))
        tk.Label(intro, text=eyebrow.upper(), bg=BG, fg=PRIMARY,
                 font=(FONT, 8, 'bold')).pack(anchor='w')
        tk.Label(intro, text=titulo, bg=BG, fg=INK,
                 font=(FONT, 19, 'bold')).pack(anchor='w', pady=(3, 2))
        tk.Label(intro, text=descripcion, bg=BG, fg=MUTED,
                 font=(FONT, 10)).pack(anchor='w')

    def _crear_card(self, parent, padding=20):
        outer = tk.Frame(parent, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        inner = tk.Frame(outer, bg=SURFACE, padx=padding, pady=padding)
        inner.pack(fill='both', expand=True)
        return outer, inner

    def _crear_entrada(self, parent, titulo, valor, width=None):
        grupo = tk.Frame(parent, bg=SURFACE)
        tk.Label(grupo, text=titulo, bg=SURFACE, fg='#555D76',
                 font=(FONT, 9, 'bold')).pack(anchor='w', pady=(0, 8))
        marco = tk.Frame(grupo, bg='#FBFBFE', highlightbackground=BORDER,
                         highlightcolor=PRIMARY, highlightthickness=1)
        marco.pack(fill='x')
        w = tk.Entry(marco, font=(FONT, 14), bg='#FBFBFE', fg=INK,
                     insertbackground=PRIMARY, relief='flat', bd=0,
                     highlightthickness=0)
        w.pack(fill='x', padx=13, pady=12)
        w.insert(0, valor)
        self.enlazar(w)
        return grupo, w

    def _crear_toolbar_simbolos(self, parent):
        barra = tk.Frame(parent, bg=SURFACE)
        tk.Label(barra, text='INSERTAR CONECTIVOS', bg=SURFACE, fg=MUTED,
                 font=(FONT, 8, 'bold')).pack(anchor='w', pady=(0, 9))
        fila = tk.Frame(barra, bg=SURFACE)
        fila.pack(anchor='w')
        for simbolo in ['¬', '∧', '∨', '→', '↔', '(', ')']:
            b = BotonRedondeado(fila, simbolo, lambda s=simbolo: self.insertar(s),
                                variant='soft', width=44, height=38,
                                font_size=13, bg=SURFACE)
            b.pack(side='left', padx=(0, 7))
        return barra

    def _crear_pagina_tabla(self):
        page = tk.Frame(self.workspace, bg=BG)
        self.paginas['tabla'] = page
        self._crear_intro(page, 'Análisis proposicional', 'Construye una tabla de verdad',
                          'Evalúa una fórmula, identifica su clasificación y revisa sus columnas intermedias.')
        outer, inner = self._crear_card(page, 22)
        outer.pack(fill='x')
        tk.Label(inner, text='FÓRMULA PROPOSICIONAL', bg=SURFACE, fg=MUTED,
                 font=(FONT, 8, 'bold')).pack(anchor='w')
        row = tk.Frame(inner, bg=SURFACE)
        row.pack(fill='x', pady=(9, 14))
        field = tk.Frame(row, bg='#FBFBFE', highlightbackground=BORDER, highlightthickness=1)
        field.pack(side='left', fill='x', expand=True, padx=(0, 12))
        self.formula = tk.Entry(field, font=(FONT, 16), bg='#FBFBFE', fg=INK,
                                insertbackground=PRIMARY, relief='flat', bd=0,
                                highlightthickness=0)
        self.formula.pack(fill='x', padx=14, pady=14)
        self.formula.insert(0, '(P ∨ Q) ∧ ¬P')
        self.enlazar(self.formula)
        BotonRedondeado(row, 'Construir tabla  ↗', self.tabla, variant='primary',
                        width=174, height=48, font_size=10, bg=SURFACE).pack(side='right')
        self._crear_toolbar_simbolos(inner).pack(fill='x', pady=(0, 12))
        tk.Label(inner, text='Letras A–Z  ·  Máximo 5 letras distintas  ·  Usa paréntesis para fijar el alcance',
                 bg=SURFACE, fg=MUTED, font=(FONT, 9)).pack(anchor='w')
        self._crear_estado_inicial(page)

    def _crear_pagina_equivalencia(self):
        page = tk.Frame(self.workspace, bg=BG)
        self.paginas['equivalencia'] = page
        self._crear_intro(page, 'Comparación lógica', 'Comprueba si dos fórmulas son equivalentes',
                          'La calculadora compara sus resultados para todas las combinaciones posibles.')
        outer, inner = self._crear_card(page, 22)
        outer.pack(fill='x')
        grid = tk.Frame(inner, bg=SURFACE)
        grid.pack(fill='x')
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        g1, self.izq = self._crear_entrada(grid, 'PRIMERA FÓRMULA', '¬(P ∧ Q)')
        g1.grid(row=0, column=0, sticky='ew', padx=(0, 12))
        g2, self.der = self._crear_entrada(grid, 'SEGUNDA FÓRMULA', '¬P ∨ ¬Q')
        g2.grid(row=0, column=1, sticky='ew', padx=(12, 0))
        BotonRedondeado(inner, 'Comparar fórmulas  ↗', self.equivalencia,
                        variant='primary', width=190, height=46, bg=SURFACE).pack(anchor='e', pady=(18, 15))
        self._crear_toolbar_simbolos(inner).pack(fill='x')
        self._crear_estado_inicial(page)

    def _crear_pagina_argumento(self):
        page = tk.Frame(self.workspace, bg=BG)
        self.paginas['argumento'] = page
        self._crear_intro(page, 'Razonamiento', 'Verifica la validez de un argumento',
                          'Indica las premisas y la conclusión para buscar posibles contraejemplos.')
        outer, inner = self._crear_card(page, 22)
        outer.pack(fill='x')
        grid = tk.Frame(inner, bg=SURFACE)
        grid.pack(fill='x')
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        left = tk.Frame(grid, bg=SURFACE)
        left.grid(row=0, column=0, sticky='nsew', padx=(0, 14))
        tk.Label(left, text='PREMISAS  ·  UNA POR LÍNEA', bg=SURFACE, fg='#555D76',
                 font=(FONT, 9, 'bold')).pack(anchor='w', pady=(0, 8))
        text_frame = tk.Frame(left, bg='#FBFBFE', highlightbackground=BORDER, highlightthickness=1)
        text_frame.pack(fill='both', expand=True)
        self.premisas = tk.Text(text_frame, height=3, font=(FONT, 13), bg='#FBFBFE', fg=INK,
                                insertbackground=PRIMARY, relief='flat', bd=0, undo=True,
                                wrap='word', padx=13, pady=12)
        self.premisas.pack(fill='both', expand=True)
        self.premisas.insert('1.0', 'P → Q\nQ')
        self.enlazar(self.premisas)
        right = tk.Frame(grid, bg=SURFACE)
        right.grid(row=0, column=1, sticky='new', padx=(14, 0))
        g, self.conclusion = self._crear_entrada(right, 'CONCLUSIÓN', 'P')
        g.pack(fill='x')
        tk.Label(right, text='Se buscará una fila donde todas las premisas sean verdaderas y la conclusión falsa.',
                 bg=SURFACE, fg=MUTED, font=(FONT, 9), wraplength=380,
                 justify='left').pack(anchor='w', pady=(16, 0))
        BotonRedondeado(inner, 'Revisar argumento  ↗', self.argumento,
                        variant='primary', width=190, height=46, bg=SURFACE).pack(anchor='e', pady=(18, 15))
        self._crear_toolbar_simbolos(inner).pack(fill='x')
        self._crear_estado_inicial(page)

    def _crear_estado_inicial(self, page):
        box = tk.Frame(page, bg=BG)
        box.pack(fill='x', pady=(18, 0))
        tk.Label(box, text='✦', bg=BG, fg='#A49CF5', font=(FONT, 15, 'bold')).pack(side='left', padx=(2, 9))
        tk.Label(box, text='Los resultados aparecerán en una ventana independiente con la tabla completa.',
                 bg=BG, fg=MUTED, font=(FONT, 9)).pack(side='left')

    def _mostrar_pagina(self, clave):
        for key, page in self.paginas.items():
            page.pack_forget()
            self.nav_buttons[key].set_selected(key == clave)
        self.paginas[clave].pack(fill='both', expand=True)
        self.pagina_actual = clave
        destino = {'tabla': self.formula, 'equivalencia': self.izq,
                   'argumento': self.premisas}[clave]
        self.activo = destino
        destino.focus_set()

    # Métodos de interacción originales: se conserva su responsabilidad y conexión.
    def enlazar(self, w):
        w.bind('<FocusIn>', lambda e: setattr(self, 'activo', w))

    def entrada(self, padre, titulo, valor):
        """Compatibilidad con el constructor de entradas anterior."""
        return self._crear_entrada(padre, titulo, valor)[1]

    def insertar(self, s):
        w = self.activo
        if w:
            try:
                if isinstance(w, tk.Text):
                    if w.tag_ranges('sel'):
                        w.delete('sel.first', 'sel.last')
                elif w.selection_present():
                    w.delete('sel.first', 'sel.last')
            except tk.TclError:
                pass
            w.insert('insert', s)
            w.focus_set()

    def tabla(self):
        self.ejecutar({'operacion': 'tabla', 'formula': self.formula.get()})

    def equivalencia(self):
        self.ejecutar({'operacion': 'equivalencia', 'formula': self.izq.get(), 'otra': self.der.get()})

    def argumento(self):
        self.ejecutar({'operacion': 'argumento',
                       'premisas': [p.strip() for p in self.premisas.get('1.0', 'end').splitlines() if p.strip()],
                       'conclusion': self.conclusion.get()})

    def ejecutar(self, q):
        try:
            d = consultar(q)
            self.mostrar(d)
            try:
                guardar_historial(q, d)
            except OSError as e:
                messagebox.showwarning('Historial', 'La tabla está lista, pero no se pudo guardar el historial: ' + str(e), parent=self)
        except (ValueError, RuntimeError, OSError) as e:
            messagebox.showerror('Revisa la entrada', str(e), parent=self)

    def mostrar(self, d):
        """Guarda el resultado y lo presenta en una ventana animada independiente."""
        self.datos = d
        nombres = {'tautologia': 'Tautología', 'contradiccion': 'Contradicción', 'contingencia': 'Contingencia'}
        w = d.get('testigo')
        if 'clasificacion' in d:
            texto = nombres[d['clasificacion']]
            if d['clasificacion'] == 'contingencia':
                texto += ' · Verdadera en las filas: ' + ', '.join(map(str, d['verdaderas']))
            extra = 'Término Prolog: ' + d['termino']
            estado = d['clasificacion']
        elif 'equivalentes' in d:
            texto = 'Las fórmulas son equivalentes.' if d['equivalentes'] else 'Las fórmulas no son equivalentes.'
            extra = 'Coinciden en todas las filas.' if not w else self.testigo(w, 'Primera diferencia')
            estado = 'equivalente' if d['equivalentes'] else 'diferente'
        else:
            texto = 'Argumento válido.' if d['valido'] else 'Argumento inválido.'
            extra = 'No existe una fila con todas las premisas V y la conclusión F.' if not w else self.testigo(w, 'Contraejemplo: premisas V y conclusión F')
            estado = 'valido' if d['valido'] else 'invalido'

        self.resumen.set(texto)
        self.detalle.set(f"{len(d['letras'])} letras · {len(d['filas'])} filas · ★ columna principal. {extra}")
        self._ventana_resultado(d, texto, extra, estado)

    def _ventana_resultado(self, d, texto, extra, estado):
        if self.resultado_ventana and self.resultado_ventana.winfo_exists():
            try:
                self.resultado_ventana.destroy()
            except tk.TclError:
                pass
        v = tk.Toplevel(self)
        self.resultado_ventana = v
        v.title('Resultado · Calculadora de tablas de verdad')
        v.configure(bg=BG)
        v.minsize(820, 560)
        ancho = 1040
        alto = min(700, max(540, 330 + min(len(d['filas']), 10) * 36))
        self.update_idletasks()
        x = self.winfo_rootx() + max(0, (self.winfo_width() - ancho) // 2)
        y = self.winfo_rooty() + max(0, (self.winfo_height() - alto) // 2)
        x = max(0, x)
        y = max(0, y)
        v.geometry(f'{ancho}x{alto}+{x}+{y+28}')
        try:
            v.attributes('-alpha', 0.0)
            alpha_ok = True
        except tk.TclError:
            alpha_ok = False
        v.transient(self)

        top = tk.Frame(v, bg=DARK, padx=24, pady=19)
        top.pack(fill='x')
        tk.Label(top, text='RESULTADO DEL ANÁLISIS', bg=DARK, fg='#BDB6FF',
                 font=(FONT, 8, 'bold')).pack(anchor='w')
        tk.Label(top, text=texto, bg=DARK, fg='white',
                 font=(FONT, 19, 'bold')).pack(anchor='w', pady=(5, 2))
        tk.Label(top, text=extra, bg=DARK, fg='#C5C9DC',
                 font=(FONT, 9), wraplength=940, justify='left').pack(anchor='w')

        content = tk.Frame(v, bg=BG, padx=22, pady=18)
        content.pack(fill='both', expand=True)
        meta = tk.Frame(content, bg=BG)
        meta.pack(fill='x', pady=(0, 12))
        info = [f"{len(d['letras'])} letras", f"{len(d['filas'])} filas", f"{len(d['columnas'])} columnas"]
        for label in info:
            tk.Label(meta, text=label, bg=PRIMARY_SOFT, fg=PRIMARY_DARK,
                     font=(FONT, 9, 'bold'), padx=11, pady=6).pack(side='left', padx=(0, 7))
        if estado in ('invalido', 'diferente', 'contradiccion'):
            status_text, status_bg, status_fg = 'REVISAR RESULTADO', RED_SOFT, '#B64C58'
        elif estado == 'contingencia':
            status_text, status_bg, status_fg = 'CONTINGENCIA', '#FFF5E7', '#A56A19'
        else:
            status_text, status_bg, status_fg = 'RESULTADO CONSISTENTE', GREEN_SOFT, '#27805C'
        tk.Label(meta, text=status_text, bg=status_bg, fg=status_fg,
                 font=(FONT, 8, 'bold'), padx=11, pady=6).pack(side='right')

        table_card = tk.Frame(content, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        table_card.pack(fill='both', expand=True)
        table_inner = tk.Frame(table_card, bg=SURFACE, padx=10, pady=10)
        table_inner.pack(fill='both', expand=True)
        panel = tk.Frame(table_inner, bg=SURFACE)
        panel.pack(fill='both', expand=True)
        tree = ttk.Treeview(panel, style='Modern.Treeview', show='headings', selectmode='browse',
                            height=min(max(len(d['filas']), 4), 10))
        sy = ttk.Scrollbar(panel, orient='vertical', command=tree.yview, style='Vertical.TScrollbar')
        sx = ttk.Scrollbar(panel, orient='horizontal', command=tree.xview, style='Horizontal.TScrollbar')
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.grid(row=0, column=0, sticky='nsew')
        sy.grid(row=0, column=1, sticky='ns')
        sx.grid(row=1, column=0, sticky='ew', pady=(6, 0))
        panel.rowconfigure(0, weight=1)
        panel.columnconfigure(0, weight=1)
        self.tabla_ui = tree
        ids = ['n'] + [str(i) for i in range(len(d['columnas']))]
        tree['columns'] = ids
        for i, (id_, nombre) in enumerate(zip(ids, ['Fila'] + d['columnas'])):
            principal = i - 1 in d['principales']
            tree.heading(id_, text=nombre + ('  ★' if principal else ''))
            tree.column(id_, width=max(76, min(330, len(nombre)*10+35)),
                        minwidth=68, anchor='center', stretch=(i == len(ids)-1))
        tree.tag_configure('testigo', background='#FCE8EA', foreground='#A8414D')
        tree.tag_configure('verdadera', background='#E6F6EE', foreground='#267653')
        tree.tag_configure('par', background='#FFFFFF', foreground=INK)
        tree.tag_configure('impar', background='#F8F9FD', foreground=INK)
        testigo = d.get('testigo')
        destacada = testigo['fila'] if testigo else None
        for n, fila in enumerate(d['filas'], 1):
            if n == destacada:
                tags = ('testigo',)
            elif n in d.get('verdaderas', []):
                tags = ('verdadera',)
            else:
                tags = ('par',) if n % 2 == 0 else ('impar',)
            tree.insert('', 'end', values=[n] + [valor.upper() for valor in fila], tags=tags)

        footer = tk.Frame(v, bg=SURFACE, padx=22, pady=13,
                          highlightbackground=BORDER, highlightthickness=1)
        footer.pack(fill='x')
        tk.Label(footer, text='★  Columna principal   ·   Verde: fila verdadera   ·   Rojo: testigo o diferencia',
                 bg=SURFACE, fg=MUTED, font=(FONT, 8)).pack(side='left')
        BotonRedondeado(footer, 'Exportar CSV', self.exportar, variant='soft',
                        width=118, height=38, font_size=9, bg=SURFACE).pack(side='right', padx=(8, 0))
        BotonRedondeado(footer, 'Cerrar', v.destroy, variant='primary',
                        width=92, height=38, font_size=9, bg=SURFACE).pack(side='right')

        def animar(paso=0):
            if not v.winfo_exists():
                return
            total = 9
            progreso = min(1.0, (paso + 1) / total)
            y_actual = y + 28 - int(28 * progreso)
            try:
                v.geometry(f'{ancho}x{alto}+{x}+{y_actual}')
                if alpha_ok:
                    v.attributes('-alpha', progreso)
            except tk.TclError:
                pass
            if paso + 1 < total:
                v.after(18, lambda: animar(paso + 1))
            else:
                try:
                    v.grab_set()
                    v.focus_force()
                except tk.TclError:
                    pass
        v.after(12, animar)
        v.protocol('WM_DELETE_WINDOW', v.destroy)

    @staticmethod
    def testigo(w, titulo):
        return titulo + f" · Fila {w['fila']}: " + ', '.join(
            f'{p} = {v.upper()}' for p, v in zip(w['letras'], w['valores']))

    def exportar(self):
        parent = self.resultado_ventana if self.resultado_ventana and self.resultado_ventana.winfo_exists() else self
        if not self.datos:
            messagebox.showinfo('Exportar', 'Primero genera una tabla.', parent=parent)
            return
        ruta = filedialog.asksaveasfilename(parent=parent, defaultextension='.csv',
                                            filetypes=[('CSV', '*.csv')])
        if ruta:
            try:
                exportar_csv(ruta, self.datos)
                messagebox.showinfo('Exportar', 'Tabla guardada correctamente.', parent=parent)
            except OSError as e:
                messagebox.showerror('Exportar', str(e), parent=parent)

    def ventana_texto(self, titulo, texto):
        v = tk.Toplevel(self)
        v.title(titulo)
        v.geometry('760x540')
        v.minsize(560, 380)
        v.configure(bg=BG)
        v.transient(self)
        header = tk.Frame(v, bg=DARK, padx=22, pady=16)
        header.pack(fill='x')
        tk.Label(header, text=titulo, bg=DARK, fg='white',
                 font=(FONT, 16, 'bold')).pack(anchor='w')
        area = tk.Frame(v, bg=BG, padx=18, pady=18)
        area.pack(fill='both', expand=True)
        card = tk.Frame(area, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill='both', expand=True)
        t = tk.Text(card, wrap='word', font=(FONT, 10), bg=SURFACE, fg=INK,
                    padx=16, pady=16, relief='flat', bd=0, spacing1=3, spacing3=5)
        sy = ttk.Scrollbar(card, orient='vertical', command=t.yview)
        t.configure(yscrollcommand=sy.set)
        t.pack(side='left', fill='both', expand=True)
        sy.pack(side='right', fill='y')
        t.insert('1.0', texto)
        t.configure(state='disabled')
        BotonRedondeado(area, 'Cerrar', v.destroy, variant='primary',
                        width=92, height=38, bg=BG).pack(anchor='e', pady=(12, 0))

    def historial(self):
        try:
            registros = leer_historial()

            v = tk.Toplevel(self)
            v.title('Historial de consultas')
            v.geometry('1080x680')
            v.minsize(850, 500)
            v.configure(bg=BG)
            v.transient(self)

            # Encabezado
            header = tk.Frame(v, bg=DARK, padx=26, pady=20)
            header.pack(fill='x')

            tk.Label(
                header, text='REGISTRO DE ACTIVIDAD',
                bg=DARK, fg='#BDB6FF',
                font=(FONT, 8, 'bold')
            ).pack(anchor='w')

            tk.Label(
                header, text='Historial de consultas',
                bg=DARK, fg='white',
                font=(FONT, 20, 'bold')
            ).pack(anchor='w', pady=(5, 2))

            tk.Label(
                header,
                text='Consulta las operaciones realizadas y sus fechas.',
                bg=DARK, fg='#C5C9DC',
                font=(FONT, 9)
            ).pack(anchor='w')

            contenido = tk.Frame(v, bg=BG, padx=24, pady=20)
            contenido.pack(fill='both', expand=True)

            # Preparar registros y fechas en la zona horaria de Colombia
            filas = []

            for registro in reversed(registros):
                entrada = registro.get('entrada', {})
                fecha_original = registro.get('fecha', '')

                try:
                    fecha = datetime.fromisoformat(fecha_original)

                    if fecha.tzinfo is None:
                        fecha = fecha.replace(tzinfo=BOGOTA)
                    else:
                        fecha = fecha.astimezone(BOGOTA)

                    fecha_texto = fecha.strftime('%d/%m/%Y')
                    hora_texto = fecha.strftime('%I:%M:%S %p').lower()
                    hora_texto = hora_texto.replace('am', 'a. m.')
                    hora_texto = hora_texto.replace('pm', 'p. m.')

                except (ValueError, TypeError):
                    fecha_texto = 'No disponible'
                    hora_texto = 'No disponible'

                operacion = entrada.get('operacion', 'consulta')

                nombres = {
                    'tabla': 'Tabla de verdad',
                    'equivalencia': 'Equivalencia',
                    'argumento': 'Validez de argumento'
                }
                operacion_texto = nombres.get(operacion, 'Consulta')

                if operacion == 'tabla':
                    expresion = entrada.get('formula', '')
                elif operacion == 'equivalencia':
                    expresion = (
                        entrada.get('formula', '') + '  ↔  ' +
                        entrada.get('otra', '')
                    )
                elif operacion == 'argumento':
                    premisas = entrada.get('premisas', [])
                    conclusion = entrada.get('conclusion', '')
                    expresion = (
                        'Premisas: ' + ', '.join(premisas) +
                        ' | Conclusión: ' + conclusion
                    )
                else:
                    expresion = str(entrada)

                filas.append((operacion_texto, expresion, fecha_texto, hora_texto))

            # Tarjetas de resumen
            resumen = tk.Frame(contenido, bg=BG)
            resumen.pack(fill='x', pady=(0, 18))

            ultima = filas[0][2] + ' · ' + filas[0][3] if filas else 'Sin actividad'

            for titulo, valor in [
                ('TOTAL DE CONSULTAS', str(len(registros))),
                ('ÚLTIMA ACTIVIDAD', ultima)
            ]:
                tarjeta = tk.Frame(
                    resumen, bg=SURFACE,
                    highlightbackground=BORDER,
                    highlightthickness=1,
                    padx=17, pady=13
                )
                tarjeta.pack(side='left', fill='x', expand=True, padx=(0, 10))

                tk.Label(
                    tarjeta, text=titulo,
                    bg=SURFACE, fg=MUTED,
                    font=(FONT, 8, 'bold')
                ).pack(anchor='w')

                tk.Label(
                    tarjeta, text=valor,
                    bg=SURFACE, fg=INK,
                    font=(FONT, 12, 'bold')
                ).pack(anchor='w', pady=(5, 0))

            # Tabla
            tabla_card = tk.Frame(
                contenido, bg=SURFACE,
                highlightbackground=BORDER,
                highlightthickness=1
            )
            tabla_card.pack(fill='both', expand=True)

            interior = tk.Frame(tabla_card, bg=SURFACE, padx=12, pady=12)
            interior.pack(fill='both', expand=True)

            columnas = ('numero', 'operacion', 'expresion', 'fecha', 'hora')
            tree = ttk.Treeview(
                interior,
                columns=columnas,
                show='headings',
                style='Modern.Treeview',
                selectmode='browse'
            )

            tree.heading('numero', text='N.º')
            tree.heading('operacion', text='OPERACIÓN')
            tree.heading('expresion', text='FÓRMULA / EXPRESIÓN')
            tree.heading('fecha', text='FECHA')
            tree.heading('hora', text='HORA')

            tree.column('numero', width=55, minwidth=50, anchor='center', stretch=False)
            tree.column('operacion', width=190, minwidth=150, anchor='w')
            tree.column('expresion', width=390, minwidth=200, anchor='w')
            tree.column('fecha', width=125, minwidth=110, anchor='center')
            tree.column('hora', width=125, minwidth=110, anchor='center')

            tree.tag_configure('par', background='#FFFFFF', foreground=INK)
            tree.tag_configure('impar', background='#F8F9FD', foreground=INK)

            scroll_y = ttk.Scrollbar(interior, orient='vertical', command=tree.yview)
            scroll_x = ttk.Scrollbar(interior, orient='horizontal', command=tree.xview)
            tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

            tree.grid(row=0, column=0, sticky='nsew')
            scroll_y.grid(row=0, column=1, sticky='ns')
            scroll_x.grid(row=1, column=0, sticky='ew', pady=(6, 0))

            interior.rowconfigure(0, weight=1)
            interior.columnconfigure(0, weight=1)

            for numero, fila in enumerate(filas, 1):
                tree.insert(
                    '', 'end',
                    values=(numero,) + fila,
                    tags=('par' if numero % 2 == 0 else 'impar',)
                )

            if not registros:
                tk.Label(
                    interior,
                    text='Todavía no hay consultas guardadas.',
                    bg=SURFACE, fg=MUTED,
                    font=(FONT, 11)
                ).grid(row=0, column=0, sticky='nsew')

            # Pie de ventana
            footer = tk.Frame(v, bg=SURFACE, padx=24, pady=14)
            footer.pack(fill='x')

            tk.Label(
                footer,
                text='Zona horaria: Colombia · America/Bogota (UTC-5)',
                bg=SURFACE, fg=MUTED,
                font=(FONT, 9)
            ).pack(side='left')

            BotonRedondeado(
                footer, 'Cerrar', v.destroy,
                variant='primary', width=100,
                height=40, font_size=9, bg=SURFACE
            ).pack(side='right')

            v.protocol('WM_DELETE_WINDOW', v.destroy)

        except OSError as e:
            messagebox.showerror('Historial', str(e), parent=self)

    def pruebas(self):
        """Ejecuta los casos y presenta un resumen visual con tabla de resultados."""
        self.configure(cursor='watch')
        self.update_idletasks()
        try:
            rs = ejecutar_casos()
            total = len(rs)
            correctas = sum(1 for r in rs if r.get('ok'))
            fallidas = total - correctas
            porcentaje = (correctas / total * 100) if total else 0

            v = tk.Toplevel(self)
            v.title('Pruebas automatizadas · Calculadora de tablas de verdad')
            v.configure(bg=BG)
            v.geometry('1050x700')
            v.minsize(850, 560)
            v.transient(self)

            # Encabezado
            header = tk.Frame(v, bg=DARK, padx=26, pady=19)
            header.pack(fill='x')
            tk.Label(header, text='VERIFICACIÓN DEL SISTEMA', bg=DARK,
                     fg='#BDB6FF', font=(FONT, 8, 'bold')).pack(anchor='w')
            tk.Label(header, text='Resultados de las pruebas', bg=DARK,
                     fg='white', font=(FONT, 20, 'bold')).pack(anchor='w', pady=(5, 2))
            tk.Label(header,
                     text='Cada caso se ejecuta en SWI-Prolog y se compara con el resultado esperado.',
                     bg=DARK, fg='#C5C9DC', font=(FONT, 9)).pack(anchor='w')

            contenido = tk.Frame(v, bg=BG, padx=24, pady=19)
            contenido.pack(fill='both', expand=True)

            # Indicadores superiores
            tarjetas = tk.Frame(contenido, bg=BG)
            tarjetas.pack(fill='x', pady=(0, 15))
            indicadores = [
                ('TOTAL DE PRUEBAS', str(total), PRIMARY, PRIMARY_SOFT),
                ('CORRECTAS', str(correctas), '#27805C', GREEN_SOFT),
                ('FALLIDAS', str(fallidas), '#B64C58', RED_SOFT),
                ('ÉXITO', f'{porcentaje:.1f}%', '#27805C' if fallidas == 0 else '#A56A19',
                 GREEN_SOFT if fallidas == 0 else '#FFF5E7'),
            ]
            for titulo, valor, color, fondo in indicadores:
                tarjeta = tk.Frame(tarjetas, bg=SURFACE,
                                   highlightbackground=BORDER, highlightthickness=1,
                                   padx=15, pady=11)
                tarjeta.pack(side='left', fill='x', expand=True, padx=(0, 9))
                tk.Label(tarjeta, text=titulo, bg=SURFACE, fg=MUTED,
                         font=(FONT, 8, 'bold')).pack(anchor='w')
                tk.Label(tarjeta, text=valor, bg=SURFACE, fg=color,
                         font=(FONT, 21, 'bold')).pack(anchor='w', pady=(3, 0))

            # Barra de avance del resultado global
            progreso = tk.Frame(contenido, bg=BG)
            progreso.pack(fill='x', pady=(0, 14))
            tk.Label(progreso, text='Porcentaje de casos correctos', bg=BG,
                     fg=MUTED, font=(FONT, 9, 'bold')).pack(side='left')
            tk.Label(progreso, text=f'{correctas} de {total}', bg=BG,
                     fg=INK, font=(FONT, 9, 'bold')).pack(side='right')
            barra_fondo = tk.Frame(contenido, bg='#E5E7F0', height=8)
            barra_fondo.pack(fill='x', pady=(0, 15))
            barra_fondo.pack_propagate(False)
            if total:
                tk.Frame(barra_fondo, bg='#2FA875' if fallidas == 0 else PRIMARY,
                         width=max(2, int(1000 * correctas / total)).__int__(),
                         height=8).place(relx=0, rely=0, relwidth=correctas / total, relheight=1)

            # Tabla de casos
            tabla_card = tk.Frame(contenido, bg=SURFACE,
                                  highlightbackground=BORDER, highlightthickness=1)
            tabla_card.pack(fill='both', expand=True)
            interior = tk.Frame(tabla_card, bg=SURFACE, padx=11, pady=11)
            interior.pack(fill='both', expand=True)
            tk.Label(interior, text='DETALLE DE LOS CASOS', bg=SURFACE,
                     fg=INK, font=(FONT, 9, 'bold')).pack(anchor='w', pady=(0, 8))

            panel = tk.Frame(interior, bg=SURFACE)
            panel.pack(fill='both', expand=True)
            columnas = ('id', 'fuente', 'estado')
            tree = ttk.Treeview(panel, columns=columnas, show='headings',
                                style='Modern.Treeview', selectmode='browse', height=11)
            tree.heading('id', text='ID')
            tree.heading('fuente', text='FUENTE / REFERENCIA')
            tree.heading('estado', text='ESTADO')
            tree.column('id', width=115, minwidth=95, anchor='center', stretch=False)
            tree.column('fuente', width=650, minwidth=260, anchor='w')
            tree.column('estado', width=120, minwidth=105, anchor='center', stretch=False)
            scroll_y = ttk.Scrollbar(panel, orient='vertical', command=tree.yview,
                                     style='Vertical.TScrollbar')
            tree.configure(yscrollcommand=scroll_y.set)
            tree.grid(row=0, column=0, sticky='nsew')
            scroll_y.grid(row=0, column=1, sticky='ns')
            panel.rowconfigure(0, weight=1)
            panel.columnconfigure(0, weight=1)

            tree.tag_configure('correcto', background='#EAF8F1', foreground='#267653')
            tree.tag_configure('fallido', background='#FFF0F0', foreground='#A8414D')
            tree.tag_configure('par', background='#FFFFFF', foreground=INK)
            tree.tag_configure('impar', background='#F8F9FD', foreground=INK)

            detalles = {}
            for indice, caso in enumerate(rs, 1):
                estado = 'Correcto' if caso.get('ok') else 'Fallido'
                etiqueta = 'correcto' if caso.get('ok') else 'fallido'
                item = tree.insert('', 'end',
                                   values=(caso.get('id', f'Caso {indice}'),
                                           caso.get('fuente', 'Sin referencia'), estado),
                                   tags=(etiqueta if not caso.get('ok') else
                                         ('correcto' if caso.get('ok') else 'fallido'),))
                detalles[item] = caso.get('detalle', 'Sin detalle disponible.')

            # Panel de detalle: se actualiza al seleccionar una fila
            detalle_card = tk.Frame(interior, bg='#F8F9FD',
                                    highlightbackground=BORDER, highlightthickness=1,
                                    padx=12, pady=9)
            detalle_card.pack(fill='x', pady=(10, 0))
            tk.Label(detalle_card, text='DETALLE DEL CASO SELECCIONADO', bg='#F8F9FD',
                     fg=MUTED, font=(FONT, 8, 'bold')).pack(anchor='w')
            detalle_var = tk.StringVar(value='Selecciona una prueba para consultar su resultado.')
            detalle_label = tk.Label(detalle_card, textvariable=detalle_var, bg='#F8F9FD',
                                     fg=INK, font=(FONT, 9), justify='left',
                                     anchor='w', wraplength=940)
            detalle_label.pack(fill='x', pady=(4, 0))

            def mostrar_detalle(_evento=None):
                seleccion = tree.selection()
                if seleccion:
                    detalle_var.set(detalles.get(seleccion[0], 'Sin detalle disponible.'))

            tree.bind('<<TreeviewSelect>>', mostrar_detalle)
            if rs:
                primero = tree.get_children()[0]
                tree.selection_set(primero)
                tree.focus(primero)
                mostrar_detalle()

            # Pie
            footer = tk.Frame(v, bg=SURFACE, padx=24, pady=13,
                              highlightbackground=BORDER, highlightthickness=1)
            footer.pack(fill='x')
            mensaje = ('Todas las pruebas coincidieron con los resultados esperados.'
                       if total and fallidas == 0 else
                       'Revisa los casos fallidos para consultar el detalle de la diferencia.'
                       if fallidas else 'No hay casos de prueba registrados.')
            tk.Label(footer, text=mensaje, bg=SURFACE, fg=MUTED,
                     font=(FONT, 8)).pack(side='left')
            BotonRedondeado(footer, 'Cerrar', v.destroy, variant='primary',
                            width=92, height=38, font_size=9, bg=SURFACE).pack(side='right')
            v.protocol('WM_DELETE_WINDOW', v.destroy)

        except Exception as e:
            messagebox.showerror('Pruebas', str(e), parent=self)
        finally:
            self.configure(cursor='')

    def configurar(self):
        ruta = filedialog.askopenfilename(parent=self, title='Selecciona swipl.exe',
                                          filetypes=[('SWI-Prolog', 'swipl.exe'), ('Todos', '*')])
        if ruta:
            try:
                (directorio_usuario()/'config.json').write_text(
                    json.dumps({'swipl': ruta}), encoding='utf-8')
                os.environ['SWIPL'] = ruta
                messagebox.showinfo('Prolog', 'Ruta guardada. Ya puedes construir una tabla.', parent=self)
            except OSError as e:
                messagebox.showerror('Configurar', str(e), parent=self)

    def ayuda(self):
        self.ventana_texto('Cómo usar la calculadora',
            'Escribe letras A–Z y usa los botones para insertar ¬, ∧, ∨, → y ↔.\n\n'
            'Precedencia: negación, conjunción, disyunción, condicional y bicondicional. '
            'Las flechas encadenadas se agrupan a la derecha. La guía 04 recomienda usar paréntesis cuando mezclas conectivos.\n\n'
            'Las letras se ordenan por primera aparición. La primera columna usa mitad V y mitad F y la última alterna V/F. '
            'Se permite un máximo de cinco letras distintas entre todas las fórmulas comparadas.\n\n'
            'La estrella identifica las columnas de las fórmulas completas. El rojo indica un contraejemplo o la primera diferencia. '
            'El verde indica las filas verdaderas al clasificar.\n\n'
            'En Argumentos escribe una premisa por línea. La validez no demuestra la verdad de las premisas ni la solidez del argumento.\n\n'
            'CSV se abre en Excel. El historial muestra fecha y hora de Colombia y permanece al cerrar el programa. '
            'Las pruebas usan ejercicios identificados de las seis guías de la Unidad 1.')


if __name__ == '__main__':
    Aplicacion().mainloop()