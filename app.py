"""Interfaz grafica de la calculadora de tablas de verdad."""
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from servicio import (consultar, exportar_csv, guardar_historial, leer_historial,
                      ejecutar_casos, directorio_usuario)

class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Calculadora de tablas de verdad | Grupo 1')
        self.geometry('1100x700')
        self.minsize(900,650)
        self.configure(bg='#f3f5fa')
        self.datos = None
        self.activo = None
        cfg = directorio_usuario()/'config.json'
        if cfg.exists():
            try: os.environ['SWIPL'] = json.loads(cfg.read_text(encoding='utf-8'))['swipl']
            except (ValueError, KeyError): pass
        estilo=ttk.Style(self)
        estilo.theme_use('clam')
        estilo.configure('TFrame',background='#f3f5fa')
        estilo.configure('TLabel',background='#f3f5fa',font=('Segoe UI',11))
        estilo.configure('TButton',font=('Segoe UI',10),padding=(10,5))
        estilo.configure('Treeview',font=('Segoe UI',11),rowheight=29)
        estilo.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),background='#dce5f4')
        cab=tk.Frame(self,bg='#142c54',padx=24,pady=12); cab.pack(fill='x')
        tk.Label(cab,text='Calculadora de tablas de verdad',bg='#142c54',fg='white',
                 font=('Segoe UI',20,'bold')).pack(anchor='w')
        tk.Label(cab,text='Lógica y Representación del Conocimiento · Grupo 1 · Universidad de Pamplona',
                 bg='#142c54',fg='#dbe5f6',font=('Segoe UI',11)).pack(anchor='w',pady=(5,0))
        cuerpo=ttk.Frame(self,padding=8); cuerpo.pack(fill='both',expand=True)
        self.tabs=ttk.Notebook(cuerpo); self.tabs.pack(fill='x')
        self.f=ttk.Frame(self.tabs,padding=8); self.e=ttk.Frame(self.tabs,padding=8)
        self.a=ttk.Frame(self.tabs,padding=8)
        for frame,nombre in [(self.f,'Tabla y clasificación'),(self.e,'Equivalencia'),(self.a,'Validez de argumentos')]:
            self.tabs.add(frame,text=nombre)
        self.formula=self.entrada(self.f,'Fórmula', '(P ∨ Q) ∧ ¬P')
        ttk.Button(self.f,text='Construir tabla',command=self.tabla).pack(anchor='e',pady=(8,0))
        self.izq=self.entrada(self.e,'Primera fórmula','¬(P ∧ Q)')
        self.der=self.entrada(self.e,'Segunda fórmula','¬P ∨ ¬Q')
        ttk.Button(self.e,text='Comparar fórmulas',command=self.equivalencia).pack(anchor='e',pady=(8,0))
        ttk.Label(self.a,text='Premisas: una fórmula por línea').pack(anchor='w')
        self.premisas=tk.Text(self.a,height=2,font=('Segoe UI',13),undo=True)
        self.premisas.pack(fill='x'); self.premisas.insert('1.0','P → Q\nQ'); self.enlazar(self.premisas)
        self.conclusion=self.entrada(self.a,'Conclusión','P')
        ttk.Button(self.a,text='Revisar argumento',command=self.argumento).pack(anchor='e',pady=(8,0))
        barra=ttk.Frame(cuerpo); barra.pack(fill='x',pady=(10,5))
        ttk.Label(barra,text='Insertar:').pack(side='left')
        for simbolo in ['¬','∧','∨','→','↔','(',')']:
            ttk.Button(barra,text=simbolo,width=3,command=lambda s=simbolo:self.insertar(s)).pack(side='left',padx=2)
        ttk.Label(cuerpo,text='Letras A–Z · Hasta 5 letras distintas · Use paréntesis para fijar el alcance',foreground='#52647e').pack(anchor='w')
        self.resumen=tk.StringVar(value='Escribe una fórmula y construye su tabla de verdad.')
        ttk.Label(cuerpo,textvariable=self.resumen,wraplength=1080,font=('Segoe UI',12,'bold'),foreground='#142c54').pack(fill='x',pady=(6,4))
        self.detalle=tk.StringVar()
        ttk.Label(cuerpo,textvariable=self.detalle,wraplength=1080,foreground='#52647e').pack(fill='x',pady=(0,8))
        panel=ttk.Frame(cuerpo); panel.pack(fill='both',expand=True)
        self.tabla_ui=ttk.Treeview(panel,show='headings',selectmode='browse',height=4)
        sy=ttk.Scrollbar(panel,orient='vertical',command=self.tabla_ui.yview)
        sx=ttk.Scrollbar(panel,orient='horizontal',command=self.tabla_ui.xview)
        self.tabla_ui.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        self.tabla_ui.grid(row=0,column=0,sticky='nsew'); sy.grid(row=0,column=1,sticky='ns'); sx.grid(row=1,column=0,sticky='ew')
        panel.rowconfigure(0,weight=1); panel.columnconfigure(0,weight=1)
        self.tabla_ui.tag_configure('testigo',background='#ffe0dc')
        self.tabla_ui.tag_configure('verdadera',background='#e9f5ed')
        acciones=ttk.Frame(cuerpo); acciones.pack(fill='x',pady=(12,0))
        for nombre,fn in [('Exportar CSV',self.exportar),('Historial',self.historial),('Ejecutar pruebas',self.pruebas),('Ayuda',self.ayuda),('Configurar Prolog',self.configurar)]:
            ttk.Button(acciones,text=nombre,command=fn).pack(side='left',padx=(0,8))
        self.activo=self.formula

    def enlazar(self,w):
        w.bind('<FocusIn>',lambda e:setattr(self,'activo',w))
    def entrada(self,padre,titulo,valor):
        ttk.Label(padre,text=titulo).pack(anchor='w',pady=(4,2))
        w=ttk.Entry(padre,font=('Segoe UI',14)); w.pack(fill='x'); w.insert(0,valor); self.enlazar(w); return w
    def insertar(self,s):
        w=self.activo
        if w:
            try:
                if isinstance(w,tk.Text):
                    if w.tag_ranges('sel'): w.delete('sel.first','sel.last')
                elif w.selection_present(): w.delete('sel.first','sel.last')
            except tk.TclError: pass
            w.insert('insert',s); w.focus_set()
    def tabla(self): self.ejecutar({'operacion':'tabla','formula':self.formula.get()})
    def equivalencia(self): self.ejecutar({'operacion':'equivalencia','formula':self.izq.get(),'otra':self.der.get()})
    def argumento(self):
        self.ejecutar({'operacion':'argumento','premisas':[p.strip() for p in self.premisas.get('1.0','end').splitlines() if p.strip()], 'conclusion':self.conclusion.get()})
    def ejecutar(self,q):
        try:
            d=consultar(q); self.mostrar(d)
            try: guardar_historial(q,d)
            except OSError as e: messagebox.showwarning('Historial','La tabla está lista, pero no se pudo guardar el historial: '+str(e))
        except (ValueError,RuntimeError,OSError) as e: messagebox.showerror('Revisa la entrada',str(e))
    def mostrar(self,d):
        self.datos=d
        ids=['n']+[str(i) for i in range(len(d['columnas']))]
        self.tabla_ui.delete(*self.tabla_ui.get_children()); self.tabla_ui['columns']=ids
        for i,(id_,nombre) in enumerate(zip(ids,['Fila']+d['columnas'])):
            principal=i-1 in d['principales']
            self.tabla_ui.heading(id_,text=nombre+(' ★' if principal else ''))
            self.tabla_ui.column(id_,width=max(60,min(450,len(nombre)*10+24)),minwidth=60,anchor='center',stretch=False)
        w=d.get('testigo'); destacada=w['fila'] if w else None
        for n,fila in enumerate(d['filas'],1):
            tags=('testigo',) if n==destacada else (('verdadera',) if n in d.get('verdaderas',[]) else ())
            self.tabla_ui.insert('', 'end',values=[n]+[v.upper() for v in fila],tags=tags)
        if 'clasificacion' in d:
            nombres={'tautologia':'Tautología','contradiccion':'Contradicción','contingencia':'Contingencia'}
            texto=nombres[d['clasificacion']]
            if d['clasificacion']=='contingencia': texto+=' · Verdadera en las filas: '+', '.join(map(str,d['verdaderas']))
            extra='Término Prolog: '+d['termino']
        elif 'equivalentes' in d:
            texto='Las fórmulas son equivalentes.' if d['equivalentes'] else 'Las fórmulas no son equivalentes.'
            extra='Coinciden en todas las filas.' if not w else self.testigo(w,'Primera diferencia')
        else:
            texto='Argumento válido.' if d['valido'] else 'Argumento inválido.'
            extra='No existe una fila con todas las premisas V y la conclusión F.' if not w else self.testigo(w,'Contraejemplo: premisas V y conclusión F')
        self.resumen.set(texto)
        self.detalle.set(f"{len(d['letras'])} letras · {len(d['filas'])} filas · ★ columna principal. "+extra)
    @staticmethod
    def testigo(w,titulo):
        return titulo+f" · Fila {w['fila']}: "+', '.join(f'{p} = {v.upper()}' for p,v in zip(w['letras'],w['valores']))
    def exportar(self):
        if not self.datos: messagebox.showinfo('Exportar','Primero genera una tabla.'); return
        ruta=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if ruta:
            try: exportar_csv(ruta,self.datos); messagebox.showinfo('Exportar','Tabla guardada correctamente.')
            except OSError as e: messagebox.showerror('Exportar',str(e))
    def ventana_texto(self,titulo,texto):
        v=tk.Toplevel(self); v.title(titulo); v.geometry('850x520')
        t=tk.Text(v,wrap='word',font=('Segoe UI',11),padx=15,pady=15); t.pack(fill='both',expand=True)
        t.insert('1.0',texto); t.configure(state='disabled')
    def historial(self):
        try:
            registros=leer_historial()
            texto='\n\n'.join(r['fecha']+'\n'+json.dumps(r['entrada'],ensure_ascii=False) for r in reversed(registros))
            self.ventana_texto('Historial',texto or 'Todavía no hay consultas guardadas.')
        except OSError as e: messagebox.showerror('Historial',str(e))
    def pruebas(self):
        self.configure(cursor='watch'); self.update_idletasks()
        try:
            rs=ejecutar_casos(); n=sum(r['ok'] for r in rs)
            self.ventana_texto('Casos de prueba',f'{n} de {len(rs)} casos correctos\n\n'+'\n\n'.join(f"{'OK' if r['ok'] else 'FALLO'} {r['id']} · {r['fuente']}\n{r['detalle']}" for r in rs))
        except Exception as e: messagebox.showerror('Pruebas',str(e))
        finally: self.configure(cursor='')
    def configurar(self):
        ruta=filedialog.askopenfilename(title='Selecciona swipl.exe',filetypes=[('SWI-Prolog','swipl.exe'),('Todos','*')])
        if ruta:
            try:
                (directorio_usuario()/'config.json').write_text(json.dumps({'swipl':ruta}),encoding='utf-8')
                os.environ['SWIPL']=ruta; messagebox.showinfo('Prolog','Ruta guardada. Ya puedes construir una tabla.')
            except OSError as e: messagebox.showerror('Configurar',str(e))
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
            'CSV se abre en Excel. El historial conserva fecha y hora del sistema y permanece al cerrar el programa. '
            'Las pruebas usan ejercicios identificados de las seis guías de la Unidad 1.')

if __name__=='__main__': Aplicacion().mainloop()
