import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import queue
import os
import threading
import time
from .engine import Engine
from .profiles import load, save
from tkinter import simpledialog


class App:
    def __init__(self, root):
        self.root = root
        root.title('MausOrbit | BackupPilot AI 0.1.5')
        root.geometry('1050x760')
        root.configure(bg='#181818')
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('.', background='#181818', foreground='#f5f5f5', font=('Segoe UI', 10))
        style.configure('TEntry', fieldbackground='#303030', foreground='#ffffff', insertcolor='#ffffff')
        style.configure('TButton', background='#303030', foreground='#ffffff', padding=7)
        style.map('TButton', background=[('active','#ffe000')], foreground=[('active','#181818')])
        style.configure('Accent.TButton', background='#ffe000', foreground='#181818')
        style.configure('Brand.TLabel', foreground='#ffe000', font=('Segoe UI', 24, 'bold'))
        root.minsize(630, 500)
        self.vars = {key: tk.StringVar() for key in ('exe','source','repo','password','snapshot','target','interval')}
        self.vars['interval'].set('60')
        self.vars['exe'].set(os.environ.get('BACKUPPILOT_RESTIC',''))
        self.events = queue.Queue()
        self.busy = False
        self.schedule = None
        self.status = tk.StringVar(value='Bereit')
        self.started = 0
        side = ttk.Frame(root, padding=22); side.pack(side='left',fill='y')
        ttk.Label(side,text='MausOrbit',style='Brand.TLabel').pack(anchor='w',pady=(12,24))
        for label in ('01  Konfiguration','02  Datensicherung','03  Integrität','04  Wiederherstellung'):
            ttk.Label(side,text=label).pack(anchor='w',pady=12)
        ttk.Button(side,text='Neues Backup einrichten',command=self.wizard).pack(fill='x',pady=8)
        ttk.Button(side,text='Profil speichern',command=self.save_profile).pack(fill='x',pady=8)
        ttk.Button(side,text='Profil laden',command=self.load_profile).pack(fill='x',pady=8)
        ttk.Label(side,text='LOCAL FIRST  •  v0.2.4').pack(side='bottom',anchor='w')
        frame = ttk.Frame(root, padding=26)
        frame.pack(side='left',fill='both', expand=True)
        frame.columnconfigure(1, weight=1)
        header = ttk.Frame(frame)
        header.grid(row=0,column=0,columnspan=3,sticky='ew',pady=(0,16))
        ttk.Label(header,text='BP',style='Brand.TLabel').pack(side='left',padx=(0,18))
        brand = ttk.Frame(header); brand.pack(side='left')
        ttk.Label(brand,text='BackupPilot AI',style='Brand.TLabel').pack(anchor='w')
        ttk.Label(brand,text='MausOrbit  |  Lokale Datensicherung').pack(anchor='w')
        labels = [('exe','Restic (leer = PATH)'),('source','Quellordner'),('repo','Backup-Repository'),('password','Passwort'),('snapshot','Snapshot-ID'),('target','Restore-Ziel'),('interval','Intervall (Minuten)')]
        for i,(key,label) in enumerate(labels,1):
            ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w',pady=4)
            ttk.Entry(frame,textvariable=self.vars[key],show='*' if key=='password' else '').grid(row=i,column=1,sticky='ew',padx=8)
            if key in ('exe','source','repo','target'):
                ttk.Button(frame,text='Auswählen',command=lambda k=key:self.choose(k)).grid(row=i,column=2)
        bar=ttk.Frame(frame); bar.grid(row=8,column=0,columnspan=3,sticky='ew',pady=12)
        self.buttons=[]
        for label,action in [('Initialisieren','init'),('Backup','backup'),('Snapshots','snapshots'),('Prüfen','check'),('Restore','restore'),('Selbsttest','selftest')]:
            b=ttk.Button(bar,text=label,style='Accent.TButton' if action=='backup' else 'TButton',command=lambda a=action:self.start(a)); b.pack(side='left',padx=2); self.buttons.append(b)
        ttk.Button(frame,text='Zeitplan aktivieren / aktualisieren',command=self.enable).grid(row=9,column=0,columnspan=2,sticky='w')
        ttk.Button(frame,text='Zeitplan stoppen',command=self.disable).grid(row=9,column=2)
        ttk.Label(frame,textvariable=self.status).grid(row=10,column=0,columnspan=3,sticky='w',pady=8)
        self.log=tk.Text(frame,height=12,wrap='word',state='disabled',bg='#242424',fg='#ffffff',insertbackground='#ffe000',relief='flat',padx=10,pady=10); self.log.grid(row=11,column=0,columnspan=3,sticky='nsew'); frame.rowconfigure(11,weight=1)
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.after(250,self.poll)

    def wizard(self):
        source=filedialog.askdirectory(title='1 / 3: Quellordner')
        if not source:return
        repo=filedialog.askdirectory(title='2 / 3: Separates Backup-Ziel')
        if not repo:return
        password=simpledialog.askstring('3 / 3','Repository-Passwort (sicher verwahren)',show='*')
        if not password:return
        self.vars['source'].set(source); self.vars['repo'].set(repo); self.vars['password'].set(password)
        messagebox.showinfo('Backup-Assistent','Bei einem neuen, leeren Ziel zuerst Initialisieren. Bei bestehendem Repository direkt Backup wählen.')

    def save_profile(self):
        name=simpledialog.askstring('Profil','Profilname')
        if not name:return
        try:save(name,self.settings()); self.status.set('Profil gespeichert (ohne Passwort).')
        except Exception as exc:messagebox.showerror('Profil',str(exc))

    def load_profile(self):
        try:
            profiles=load(); name=simpledialog.askstring('Profil laden','Verfügbar: '+', '.join(profiles))
            if not name:return
            for key,value in profiles[name].items():self.vars[key].set(str(value))
            self.vars['password'].set(''); self.status.set('Profil geladen. Passwort eingeben.')
        except Exception as exc:messagebox.showerror('Profil',str(exc))

    def choose(self,key):
        value=filedialog.askopenfilename() if key=='exe' else filedialog.askdirectory()
        if value:self.vars[key].set(value)

    def settings(self):
        return {k:v.get() for k,v in self.vars.items()}

    def start(self, action, settings=None):
        if self.busy:return
        s=settings or self.settings()
        if action in ('init','restore') and not messagebox.askyesno('Bestätigung',f'{action} ausführen?'):
            return
        self.busy=True
        self.started=time.monotonic()
        self.action=action
        for b in self.buttons:b.configure(state='disabled')
        self.status.set(action+' läuft …')
        def work():
            try:
                if action=='selftest':
                    from .selftest import run
                    result=run(s['exe']); self.events.put(('result',result['status']=='PASS',str(result))); return
                e=Engine(s['exe'],s['repo'],s['password'])
                if action=='backup':
                    output=e.backup_progress(s['source'],lambda progress:self.events.put(('progress',progress)))
                    self.events.put(('result',True,output)); return
                args={'backup':(s['source'],),'restore':(s['snapshot'],s['target'],s['source'])}.get(action,())
                output=getattr(e,action)(*args)
                self.events.put(('result',True,output))
            except Exception as exc:
                self.events.put(('result',False,str(exc)))
        threading.Thread(target=work,daemon=True).start()

    def enable(self):
        try:
            s=self.settings(); minutes=int(s['interval'])
            if minutes<1:raise ValueError('Intervall mindestens eine Minute.')
            Engine(s['exe'],s['repo'],s['password'])
            if not Path(s['source']).is_dir():raise ValueError('Quellordner fehlt.')
            self.schedule=(time.monotonic()+minutes*60,minutes*60,s)
            self.status.set('Zeitplan aktiv (nur bei geöffnetem Programm).')
        except Exception as exc:messagebox.showerror('Zeitplan',str(exc))

    def disable(self):
        self.schedule=None; self.status.set('Zeitplan gestoppt.')

    def poll(self):
        if self.busy:self.status.set(f'{self.action} läuft … {int(time.monotonic()-self.started)} s')
        try:
            while True:
                event=self.events.get_nowait()
                if event[0]=='progress':
                    progress=event[1]; percent=progress.get('percent_done')
                    if isinstance(percent,(int,float)):
                        files=f"{progress.get('files_done','–')}/{progress.get('total_files','–')} Dateien"
                        mib=round(progress.get('bytes_done',0)/1048576)
                        self.status.set(f"Backup läuft … {round(max(0,min(1,percent))*100)} % · {files} · {mib} MiB")
                    continue
                _,ok,msg=event; self.busy=False
                self.status.set('Erfolgreich' if ok else 'Fehler – Details unten')
                self.log.configure(state='normal'); self.log.insert('end',str(msg)+'\n'); self.log.see('end'); self.log.configure(state='disabled')
                for b in self.buttons:b.configure(state='normal')
        except queue.Empty:pass
        if self.schedule and not self.busy and time.monotonic()>=self.schedule[0]:
            _,interval,s=self.schedule; self.schedule=(time.monotonic()+interval,interval,s); self.start('backup',s)
        self.root.after(250,self.poll)

    def close(self):
        if self.busy:messagebox.showinfo('BackupPilot','Bitte laufende Operation abschließen lassen.'); return
        self.root.destroy()

if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
