import tkinter as tk
from tkinter import messagebox
import requests

BASE_URL = "http://127.0.0.1:5001"


class AppTransacciones:
    def __init__(self, root):
        self.root = root
        self.root.title("Práctica 8C - Cliente de Transacciones")
        self.root.geometry("460x420")

        # --- Sección Pagar ---
        tk.Label(root, text="Web Service: Pagar", font=("Arial", 11, "bold")).pack(pady=(10, 4))
        self.tarjeta_var = tk.StringVar(value="123456789")
        self.monto_var = tk.StringVar(value="1000")
        self.nombre_var = tk.StringVar(value="Juan Perez")
        self.cvv_var = tk.StringVar(value="456")

        self._fila("Número tarjeta:", self.tarjeta_var)
        self._fila("Monto:", self.monto_var)
        self._fila("Nombre titular:", self.nombre_var)
        self._fila("Código CVV:", self.cvv_var)
        tk.Button(root, text="Ejecutar Pagar", command=self.ejecutar_pagar).pack(pady=6)

        # --- Sección Comprar ---
        tk.Label(root, text="Web Service: Comprar", font=("Arial", 11, "bold")).pack(pady=(12, 4))
        self.prod_var = tk.StringVar(value="101")
        self.precio_var = tk.StringVar(value="250")
        self.cant_var = tk.StringVar(value="4")
        self.total_var = tk.StringVar(value="1000")

        self._fila("ID producto:", self.prod_var)
        self._fila("Precio unitario:", self.precio_var)
        self._fila("Número productos:", self.cant_var)
        self._fila("Total:", self.total_var)
        tk.Button(root, text="Ejecutar Comprar", command=self.ejecutar_comprar).pack(pady=6)

        self.estado_lbl = tk.Label(root, text="Listo para probar", font=("Arial", 10, "bold"), fg="#1f2937")
        self.estado_lbl.pack(pady=10)

    def _fila(self, etiqueta, variable):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=24, pady=2)
        tk.Label(frame, text=etiqueta, width=16, anchor="w").pack(side="left")
        tk.Entry(frame, textvariable=variable).pack(side="right", expand=True, fill="x")

    def ejecutar_pagar(self):
        payload = {
            "numero_tarjeta": self.tarjeta_var.get().strip(),
            "monto": self.monto_var.get().strip(),
            "nombre": self.nombre_var.get().strip(),
            "codigo_CVV": self.cvv_var.get().strip(),
        }
        try:
            resp = requests.post(f"{BASE_URL}/api/pagar", json=payload, timeout=10)
            data = resp.json()
            exito = bool(data.get("exito"))
            mensaje = "TRANSACCIÓN EXITOSA" if exito else "FALLÓ LA TRANSACCIÓN"
            self.estado_lbl.config(text=f"{mensaje} — {data.get('detalle', '')}", fg="green" if exito else "red")
        except Exception as e:
            messagebox.showerror("Error de conexión", str(e))

    def ejecutar_comprar(self):
        payload = {
            "id_producto": self.prod_var.get().strip(),
            "precio": self.precio_var.get().strip(),
            "numero_productos": self.cant_var.get().strip(),
            "total": self.total_var.get().strip(),
        }
        try:
            resp = requests.post(f"{BASE_URL}/api/comprar", json=payload, timeout=10)
            data = resp.json()
            exito = bool(data.get("exito"))
            mensaje = "COMPRA EXITOSA" if exito else "FALLÓ LA COMPRA"
            self.estado_lbl.config(text=f"{mensaje} — {data.get('detalle', '')}", fg="green" if exito else "red")
        except Exception as e:
            messagebox.showerror("Error de conexión", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    AppTransacciones(root)
    root.mainloop()