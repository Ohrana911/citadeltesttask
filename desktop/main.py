from __future__ import annotations
import json
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def http_to_ws_base(api_base: str) -> str:
    u = api_base.strip().rstrip('/')
    if u.startswith('https://'):
        return 'wss://' + u[8:]
    if u.startswith('http://'):
        return 'ws://' + u[7:]
    return 'ws://' + u


def activate_key(api_base: str, key: str) -> tuple[dict, int]:
    url = api_base.rstrip('/') + '/api/activate-key/'
    body = json.dumps({'key': key.strip()}).encode('utf-8')
    req = Request(url, data=body, headers={'Content-Type': 'application/json'}, method='POST')
    with urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode()), resp.getcode() or 200


class DesktopApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title('Proxy — подключение по ключу')
        self.root.minsize(420, 380)

        frm = ttk.Frame(self.root, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frm, text='URL API (Django)').pack(anchor=tk.W)
        self.api_var = tk.StringVar(value='http://127.0.0.1:8000')
        self.api_entry = ttk.Entry(frm, textvariable=self.api_var, width=48)
        self.api_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(frm, text='Ключ активации').pack(anchor=tk.W)
        self.key_var = tk.StringVar()
        self.key_entry = ttk.Entry(frm, textvariable=self.key_var, width=48)
        self.key_entry.pack(fill=tk.X, pady=(0, 8))
        # На Windows у ttk.Entry часто не работает Ctrl+V — вставляем из буфера явно + ПКМ
        for seq in ('<Control-v>', '<Control-V>', '<Shift-Insert>'):
            self.key_entry.bind(seq, self._paste_into_key_var)
            self.api_entry.bind(seq, self._paste_into_api_var)
        if sys.platform == 'darwin':
            self.key_entry.bind('<Command-v>', self._paste_into_key_var)
            self.api_entry.bind('<Command-v>', self._paste_into_api_var)
        self.key_entry.bind('<Button-3>', lambda e: self._show_entry_context(e, self.key_entry, self.key_var))
        self.api_entry.bind('<Button-3>', lambda e: self._show_entry_context(e, self.api_entry, self.api_var))

        self.btn = ttk.Button(frm, text='Подключиться', command=self._on_connect)
        self.btn.pack(anchor=tk.W, pady=(0, 12))

        self.vm_label = ttk.Label(frm, text='VM: —', wraplength=400)
        self.vm_label.pack(anchor=tk.W)

        self.status_label = ttk.Label(frm, text='Статус: —', wraplength=400)
        self.status_label.pack(anchor=tk.W, pady=(4, 0))

        self.log = tk.Text(frm, height=10, width=52, state=tk.DISABLED, font=('Consolas', 9))
        self.log.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        self._ws_stop = threading.Event()
        self._ws_thread: threading.Thread | None = None

    def _paste_to_var(self, var: tk.StringVar) -> None:
        try:
            var.set(self.root.clipboard_get().strip())
        except tk.TclError:
            pass

    def _show_entry_context(self, event: tk.Event, entry: ttk.Entry, var: tk.StringVar) -> str:
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label='Вставить', command=lambda: self._paste_to_var(var))
        menu.add_command(
            label='Копировать всё',
            command=lambda: self._copy_var_to_clipboard(var),
        )
        menu.add_command(
            label='Выделить всё',
            command=lambda: self._select_all_entry(entry),
        )
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return 'break'

    def _copy_var_to_clipboard(self, var: tk.StringVar) -> None:
        text = var.get().strip()
        if not text:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def _select_all_entry(self, entry: ttk.Entry) -> None:
        entry.focus_set()
        entry.selection_range(0, tk.END)
        entry.icursor(tk.END)

    def _paste_into_key_var(self, event: tk.Event) -> str:
        self._paste_to_var(self.key_var)
        return 'break'

    def _paste_into_api_var(self, event: tk.Event) -> str:
        self._paste_to_var(self.api_var)
        return 'break'

    def _log(self, line: str) -> None:
        def _():
            self.log.configure(state=tk.NORMAL)
            self.log.insert(tk.END, line + '\n')
            self.log.see(tk.END)
            self.log.configure(state=tk.DISABLED)

        self.root.after(0, _)

    def _set_status(self, text: str) -> None:
        self.root.after(0, lambda: self.status_label.configure(text=f'Статус: {text}'))

    def _set_vm(self, text: str) -> None:
        self.root.after(0, lambda: self.vm_label.configure(text=text))

    def _on_connect(self) -> None:
        self.btn.configure(state=tk.DISABLED)
        self._ws_stop.set()
        if self._ws_thread and self._ws_thread.is_alive():
            self._ws_thread.join(timeout=1.0)

        api = self.api_var.get().strip()
        key = self.key_var.get().strip()
        if not key:
            messagebox.showwarning('Ключ', 'Вставьте ключ активации.')
            self.btn.configure(state=tk.NORMAL)
            return

        def work() -> None:
            try:
                data, _code = activate_key(api, key)
            except HTTPError as e:
                try:
                    err = json.loads(e.read().decode())
                    detail = err.get('detail', str(e))
                except Exception:
                    detail = str(e)
                self.root.after(0, lambda: messagebox.showerror('Ошибка', detail))
                self.root.after(0, lambda: self.btn.configure(state=tk.NORMAL))
                return
            except URLError as e:
                self.root.after(0, lambda: messagebox.showerror('Сеть', str(e.reason or e)))
                self.root.after(0, lambda: self.btn.configure(state=tk.NORMAL))
                return
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror('Ошибка', str(e)))
                self.root.after(0, lambda: self.btn.configure(state=tk.NORMAL))
                return

            uid = data.get('user_id')
            host = data.get('host')
            port = data.get('port')
            proto = data.get('protocol')
            name = data.get('name', '')
            vm_text = f'VM: {name}  {proto}://{host}:{port}'
            self._set_vm(vm_text)
            self._log(json.dumps(data, ensure_ascii=False))

            if uid is None:
                self._set_status('нет user_id в ответе API')
                self.root.after(0, lambda: self.btn.configure(state=tk.NORMAL))
                return

            self._ws_stop.clear()
            ws_url = f'{http_to_ws_base(api)}/ws/status/{uid}/'
            self._log(f'WebSocket: {ws_url}')

            try:
                import websocket
            except ImportError:
                self._set_status('установите: pip install websocket-client')
                self.root.after(0, lambda: self.btn.configure(state=tk.NORMAL))
                return

            def ws_run() -> None:
                ws = websocket.WebSocket()
                try:
                    ws.connect(ws_url)
                    self._set_status('соединение установлено')
                    while not self._ws_stop.is_set():
                        ws.settimeout(0.5)
                        try:
                            raw = ws.recv()
                        except Exception:
                            if self._ws_stop.is_set():
                                break
                            continue
                        if isinstance(raw, bytes):
                            raw = raw.decode('utf-8', errors='replace')
                        self._log(raw)
                        try:
                            payload = json.loads(raw)
                            st = payload.get('status', raw)
                            self._set_status(st)
                        except json.JSONDecodeError:
                            self._set_status(raw[:80])
                except Exception as e:
                    self._set_status(f'ошибка ws: {e}')
                finally:
                    try:
                        ws.close()
                    except Exception:
                        pass
                self.root.after(0, lambda: self.btn.configure(state=tk.NORMAL))

            self._ws_thread = threading.Thread(target=ws_run, daemon=True)
            self._ws_thread.start()

        threading.Thread(target=work, daemon=True).start()

    def run(self) -> None:
        self.root.mainloop()


if __name__ == '__main__':
    DesktopApp().run()
