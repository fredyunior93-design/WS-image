import pandas as pd
import time
import random
import pyautogui
import pyperclip
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image
import io
import win32clipboard

# --- CONFIGURACIÓN DE RUTAS ---
def obtener_ruta():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

archivo_excel = os.path.join(obtener_ruta(), 'contactos.xlsx')
archivo_foto = os.path.join(obtener_ruta(), 'imagen.jpg')
ruta_icono = os.path.join(obtener_ruta(), 'favicon.ico')

# Función técnica para copiar imagen al portapapeles de Windows
def enviar_imagen_a_portapapeles(ruta):
    try:
        img = Image.open(ruta)
        output = io.BytesIO()
        img.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:]
        output.close()
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
        return True
    except Exception as e:
        print(f"Error al copiar imagen: {e}")
        return False

class JarvishApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Jarvish Junko v5.2 - Photo Edition")
        self.root.geometry("480x600")
        self.root.attributes("-topmost", True)
        self.running = False

        # Cargar Ícono
        try:
            if os.path.exists(ruta_icono):
                self.root.iconbitmap(ruta_icono)
        except:
            pass

        # --- INTERFAZ VISUAL ---
        tk.Label(root, text="🚀 Difusión con Foto - Junko SRL", font=("Arial", 12, "bold")).pack(pady=10)
        
        self.label_status = tk.Label(root, text="Estado: Esperando inicio", fg="blue", font=("Arial", 10))
        self.label_status.pack()

        self.label_timer = tk.Label(root, text="Próximo envío en: --s", font=("Arial", 11, "bold"), fg="darkred")
        self.label_timer.pack(pady=5)

        self.progress = ttk.Progressbar(root, orient="horizontal", length=380, mode="determinate")
        self.progress.pack(pady=15)

        self.txt_log = tk.Text(root, height=12, width=55, font=("Consolas", 9))
        self.txt_log.pack(pady=10)

        # Frame de Botones
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        self.btn_play = tk.Button(btn_frame, text="▶ PLAY", bg="green", fg="white", width=12, command=self.start_thread)
        self.btn_play.pack(side="left", padx=5)

        self.btn_stop = tk.Button(btn_frame, text="⏹ STOP", bg="red", fg="white", width=12, command=self.stop_process)
        self.btn_stop.pack(side="left", padx=5)

        self.btn_reset = tk.Button(btn_frame, text="🔄 RESET", bg="orange", width=12, command=self.reset_all)
        self.btn_reset.pack(side="left", padx=5)

    def log(self, mensaje):
        self.txt_log.insert(tk.END, mensaje + "\n")
        self.txt_log.see(tk.END)

    def stop_process(self):
        if self.running:
            self.running = False
            self.log("🛑 DETENIENDO... El bot terminará el envío actual.")

    def reset_all(self):
        self.running = False
        self.progress["value"] = 0
        self.txt_log.delete('1.0', tk.END)
        self.label_status.config(text="Estado: Reiniciado", fg="blue")
        self.label_timer.config(text="Próximo envío en: --s")
        self.log("✨ Sistema limpio y listo.")

    def start_thread(self):
        if not self.running:
            self.running = True
            threading.Thread(target=self.ejecutar_bot, daemon=True).start()

    def ejecutar_bot(self):
        try:
            if not os.path.exists(archivo_excel):
                messagebox.showerror("Error", "No se encontró contactos.xlsx")
                self.running = False
                return

            # Leer Excel
            df = pd.read_excel(archivo_excel)
            df_contactos = df.dropna(subset=[df.columns[1]])
            total = len(df_contactos)
            
            # Configurar barra de progreso
            self.progress["maximum"] = total
            self.progress["value"] = 0
            
            # Cálculo de tiempo estimado (ETA)
            seg_fijos_por_msj = 15 # Acciones de clic y carga de foto
            promedio_espera = 67.5 if total > 20 else 30
            seg_totales = total * (seg_fijos_por_msj + promedio_espera)
            minutos_est = int(seg_totales // 60)
            
            self.label_status.config(text=f"Total: {total} | Est: ~{minutos_est} min", fg="green")
            self.log(f"⏳ Iniciando difusión. Tiempo estimado: {minutos_est} minutos.")

            hay_foto = os.path.exists(archivo_foto)
            mensaje_base = str(df.iloc[0, 3])

            # Cuenta regresiva inicial
            for i in range(5, 0, -1):
                if not self.running: break
                self.label_timer.config(text=f"Iniciando en: {i}s")
                self.root.update_idletasks()
                time.sleep(1)

            for index, row in df_contactos.iterrows():
                if not self.running: break

                nombre = str(row.iloc[0])
                telefono = "+" + "".join(c for c in str(row.iloc[1]) if c.isdigit())
                mensaje_final = mensaje_base.replace("{nombre}", nombre)

                self.label_timer.config(text="🚀 ENVIANDO...")
                self.root.update_idletasks()
                self.log(f"➡️ [{index+1}/{total}] {nombre}")

                # --- ACCIÓN WHATSAPP ---
                pyautogui.hotkey('ctrl', 'alt', '/') 
                time.sleep(1.2)
                pyperclip.copy(telefono)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(3.5)
                pyautogui.press('enter') 
                time.sleep(2.5)

                if hay_foto:
                    enviar_imagen_a_portapapeles(archivo_foto)
                    time.sleep(0.8)
                    pyautogui.hotkey('ctrl', 'v')
                    time.sleep(2.5) # Espera carga de editor
                    pyperclip.copy(mensaje_final)
                    pyautogui.hotkey('ctrl', 'v')
                    time.sleep(1.2)
                    pyautogui.press('enter')
                else:
                    pyperclip.copy(mensaje_final)
                    pyautogui.hotkey('ctrl', 'v')
                    time.sleep(1)
                    pyautogui.press('enter')

                # ACTUALIZACIÓN DE BARRA Y GUI
                self.progress["value"] = index + 1
                self.root.update_idletasks() # ESTO HACE QUE SE VEA EL VERDE AL INSTANTE
                
                # Espera entre mensajes
                if index < total - 1 and self.running:
                    t_espera = random.randint(45, 90) if total > 20 else random.randint(20, 40)
                    self.log(f"⏱️ Pausa de seguridad: {t_espera}s")
                    
                    for s in range(t_espera, 0, -1):
                        if not self.running: break
                        self.label_timer.config(text=f"Próximo envío en: {s}s")
                        self.root.update_idletasks()
                        time.sleep(1)

            if self.running:
                self.log("✅ DIFUSIÓN FINALIZADA")
                self.label_status.config(text="Estado: Finalizado", fg="blue")
                self.label_timer.config(text="¡Tarea completa!")
            self.running = False

        except Exception as e:
            self.log(f"❌ ERROR: {str(e)}")
            self.running = False

if __name__ == "__main__":
    root = tk.Tk()
    app = JarvishApp(root)
    root.mainloop()
