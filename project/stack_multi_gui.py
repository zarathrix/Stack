import ctypes
import ctypes.util
from tkinter import *
from tkinter import messagebox, ttk
import os
import sys
import importlib.util

class BaseStackLib:
    def __init__(self, lib_path, lib_name):
        self.lib_name = lib_name
        try:
            if sys.platform == "win32":
                self.lib = ctypes.CDLL(lib_path)
            else:
                self.lib = ctypes.CDLL(lib_path)

            self.setup_functions()
            self.stack_ptr = self.lib.create_stack()
        except Exception as e:
            raise Exception(f"Не удалось загрузить {lib_name}: {e}")

    def setup_functions(self):
        self.lib.create_stack.restype = ctypes.c_void_p
        self.lib.create_stack.argtypes = []

        self.lib.delete_stack.restype = None
        self.lib.delete_stack.argtypes = [ctypes.c_void_p]

        self.lib.is_empty.restype = ctypes.c_int
        self.lib.is_empty.argtypes = [ctypes.c_void_p]

        self.lib.push.restype = ctypes.c_int
        self.lib.push.argtypes = [ctypes.c_void_p, ctypes.c_int]

        self.lib.pop.restype = ctypes.c_int
        self.lib.pop.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]

        self.lib.peek.restype = ctypes.c_int
        self.lib.peek.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]

        self.lib.get_size.restype = ctypes.c_int
        self.lib.get_size.argtypes = [ctypes.c_void_p]

        self.lib.get_all_elements.restype = ctypes.POINTER(ctypes.c_int)
        self.lib.get_all_elements.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]

        self.lib.free_elements.restype = None
        self.lib.free_elements.argtypes = [ctypes.POINTER(ctypes.c_int)]

        self.lib.clear_stack.restype = None
        self.lib.clear_stack.argtypes = [ctypes.c_void_p]

    def __del__(self):
        if hasattr(self, 'lib') and hasattr(self, 'stack_ptr'):
            self.lib.delete_stack(self.stack_ptr)

    def push(self, value):
        result = self.lib.push(self.stack_ptr, value)
        if result == -1:
            raise RuntimeError("Стек не существует")
        elif result == -2:
            raise MemoryError("Не удалось выделить память")
        return True

    def pop(self):
        result = ctypes.c_int()
        err = self.lib.pop(self.stack_ptr, ctypes.byref(result))
        if err == -1:
            raise IndexError("Стек пуст")
        return result.value

    def peek(self):
        result = ctypes.c_int()
        err = self.lib.peek(self.stack_ptr, ctypes.byref(result))
        if err == -1:
            raise IndexError("Стек пуст")
        return result.value

    def is_empty(self):
        return bool(self.lib.is_empty(self.stack_ptr))

    def size(self):
        return self.lib.get_size(self.stack_ptr)

    def get_all(self):
        size = ctypes.c_int()
        elements_ptr = self.lib.get_all_elements(self.stack_ptr, ctypes.byref(size))

        if size.value == 0 or not elements_ptr:
            return []

        elements = [elements_ptr[i] for i in range(size.value)]
        self.lib.free_elements(elements_ptr)
        return elements

    def clear(self):
        self.lib.clear_stack(self.stack_ptr)


class PythonStackLib:
    def __init__(self):
        self.stack = []
        self._temp_arrays = [] # Хранилище, чтобы массивы не удалялись сборщиком мусора

    def create_stack(self):
        return id(self.stack)

    def delete_stack(self, ptr):
        self.stack.clear()

    def is_empty(self, ptr):
        return 1 if len(self.stack) == 0 else 0

    def push(self, ptr, value):
        self.stack.append(value)
        return 0

    def pop(self, ptr, result_ptr):
        if not self.stack:
            return -1
        # Вместо .contents.value используем обращение по индексу [0]
        result_ptr[0] = self.stack.pop()
        return 0

    def peek(self, ptr, result_ptr):
        if not self.stack:
            return -1
        result_ptr[0] = self.stack[-1]
        return 0

    def get_size(self, ptr):
        return len(self.stack)

    def get_all_elements(self, ptr, size_ptr):
        size_ptr[0] = len(self.stack)
        if not self.stack:
            return None

        # Создаем массив и сохраняем ссылку на него в self, 
        # чтобы Python не удалил его из памяти сразу
        arr_type = ctypes.c_int * len(self.stack)
        self._last_arr = arr_type(*reversed(self.stack)) # Стек отображаем сверху вниз
        return ctypes.cast(self._last_arr, ctypes.POINTER(ctypes.c_int))

    def free_elements(self, elements_ptr):
        self._last_arr = None

    def clear_stack(self, ptr):
        self.stack.clear()


class PythonAdapter(BaseStackLib):
    def __init__(self):
        self.py_stack = PythonStackLib()
        self.lib = self.py_stack
        self.stack_ptr = self.py_stack.create_stack()
        self.lib_name = "Python (нативный)"

    def get_all(self):
        # Используем список вместо ctypes.c_int
        size = [0]
        elements_ptr = self.py_stack.get_all_elements(self.stack_ptr, size)
        if size[0] == 0 or not elements_ptr:
            return []
        elements = [elements_ptr[i] for i in range(size[0])]
        return elements

    def size(self):
        return self.py_stack.get_size(self.stack_ptr)

    def push(self, value):
        return self.py_stack.push(self.stack_ptr, value) == 0

    def pop(self):
        # Используем список вместо ctypes.c_int
        result = [0]
        err = self.py_stack.pop(self.stack_ptr, result)
        if err == -1:
            raise IndexError("Стек пуст")
        return result[0]

    def peek(self):
        # Используем список вместо ctypes.c_int
        result = [0]
        err = self.py_stack.peek(self.stack_ptr, result)
        if err == -1:
            raise IndexError("Стек пуст")
        return result[0]

    def is_empty(self):
        return bool(self.py_stack.is_empty(self.stack_ptr))

    def clear(self):
        self.py_stack.clear_stack(self.stack_ptr)

    def __del__(self):
        self.py_stack.delete_stack(self.stack_ptr)


class StackGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Стек (LIFO) - Мульти-языковая интеграция")
        self.root.geometry("900x600")
        self.root.resizable(True, True)

        self.libraries = {}
        self.current_lib = None
        self.current_lib_name = None

        self.load_libraries()
        self.setup_styles()
        self.create_widgets()

    def load_libraries(self):
        # Определяем пути к библиотекам
        base_dir = os.path.dirname(__file__)

        libraries = {
            "C (оригинал)": os.path.join(base_dir, "stack.dll" if sys.platform == "win32" else "libstack.so"),
            "C++": os.path.join(base_dir, "stack_cpp.dll" if sys.platform == "win32" else "libstack_cpp.so"),
            "Pascal": os.path.join(base_dir, "stack_pas.dll" if sys.platform == "win32" else "libstack_pas.so"),
        }

        # Загружаем C/C++/Pascal библиотеки
        for name, path in libraries.items():
            if os.path.exists(path):
                try:
                    self.libraries[name] = BaseStackLib(path, name)
                    print(f"Загружена {name}")
                except Exception as e:
                    print(f"Ошибка загрузки {name}: {e}")
            else:
                print(f"Файл не найден: {path}")

        # Добавляем нативную Python реализацию
        try:
            self.libraries["Python (нативный)"] = PythonAdapter()
            print("Загружена Python реализация")
        except Exception as e:
            print(f"Ошибка загрузки Python: {e}")

        if not self.libraries:
            messagebox.showerror("Ошибка", "Не удалось загрузить ни одну библиотеку!")
            sys.exit(1)

        # Выбираем первую библиотеку как текущую
        self.current_lib_name = list(self.libraries.keys())[0]
        self.current_lib = self.libraries[self.current_lib_name]

    def setup_styles(self):
        self.colors = {
            'bg': '#f0f0f0',
            'frame': '#ffffff',
            'button': '#4CAF50',
            'button_hover': '#45a049',
            'danger': '#f44336',
            'info': '#2196F3',
            'text': '#333333',
            'border': '#dddddd'
        }

        self.root.configure(bg=self.colors['bg'])

    def create_widgets(self):
        # Верхняя панель с выбором библиотеки
        top_frame = Frame(self.root, bg=self.colors['frame'], relief=RAISED, bd=2)
        top_frame.pack(fill=X, padx=10, pady=10)

        Label(top_frame, text="МУЛЬТИ-ЯЗЫКОВОЙ СТЕК",
              font=('Arial', 14, 'bold'), bg=self.colors['frame']).pack(pady=5)

        lib_frame = Frame(top_frame, bg=self.colors['frame'])
        lib_frame.pack(fill=X, padx=10, pady=5)

        Label(lib_frame, text="Активная библиотека:",
              font=('Arial', 10), bg=self.colors['frame']).pack(side=LEFT, padx=5)

        self.lib_var = StringVar(value=self.current_lib_name)
        lib_combo = ttk.Combobox(lib_frame, textvariable=self.lib_var,
                                 values=list(self.libraries.keys()),
                                 state='readonly', width=20)
        lib_combo.pack(side=LEFT, padx=5)
        lib_combo.bind('<<ComboboxSelected>>', self.change_library)

        # Панель управления
        control_frame = Frame(self.root, bg=self.colors['bg'])
        control_frame.pack(fill=X, padx=10, pady=5)

        input_frame = Frame(control_frame, bg=self.colors['bg'])
        input_frame.pack(side=LEFT, padx=5)

        Label(input_frame, text="Значение:", bg=self.colors['bg'],
              font=('Arial', 10)).pack(side=LEFT, padx=5)

        self.entry_value = Entry(input_frame, width=15, font=('Arial', 10),
                                 bd=2, relief=GROOVE)
        self.entry_value.pack(side=LEFT, padx=5)
        self.entry_value.bind('<Return>', lambda e: self.push_value())

        btn_frame = Frame(control_frame, bg=self.colors['bg'])
        btn_frame.pack(side=RIGHT)

        self.create_button(btn_frame, "Добавить (Push)", self.push_value,
                          self.colors['button'], 0)
        self.create_button(btn_frame, "Удалить (Pop)", self.pop_value,
                          self.colors['danger'], 1)
        self.create_button(btn_frame, "Вершина (Peek)", self.peek_value,
                          self.colors['info'], 2)

        extra_frame = Frame(self.root, bg=self.colors['bg'])
        extra_frame.pack(fill=X, padx=10, pady=5)

        self.create_button(extra_frame, "Проверить пустоту", self.check_empty,
                          '#FF9800', 0, side=LEFT)
        self.create_button(extra_frame, "Очистить стек", self.clear_stack,
                          '#9C27B0', 1, side=LEFT)

        info_status_frame = Frame(self.root, bg=self.colors['frame'], relief=RAISED, bd=2)
        info_status_frame.pack(fill=X, padx=10, pady=5)

        self.status_label = Label(info_status_frame, text="",
                                  font=('Arial', 10), bg=self.colors['frame'])
        self.status_label.pack(pady=5)

        # Область отображения стека
        display_frame = Frame(self.root, bg=self.colors['frame'], relief=RAISED, bd=2)
        display_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        Label(display_frame, text="Содержимое стека (сверху вниз):",
              font=('Arial', 11, 'bold'), bg=self.colors['frame']).pack(pady=5)

        canvas_frame = Frame(display_frame, bg=self.colors['frame'])
        canvas_frame.pack(fill=BOTH, expand=True, padx=5, pady=5)

        self.canvas = Canvas(canvas_frame, bg='white', highlightthickness=1,
                            highlightbackground=self.colors['border'])
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)

        scrollbar = Scrollbar(canvas_frame, orient=VERTICAL, command=self.canvas.yview)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.stack_frame = Frame(self.canvas, bg='white')
        self.canvas_window = self.canvas.create_window((0, 0), window=self.stack_frame,
                                                        anchor='nw', width=self.canvas.winfo_width())

        self.stack_frame.bind('<Configure>', self.on_frame_configure)
        self.canvas.bind('<Configure>', self.on_canvas_configure)

        # Первоначальное обновление
        self.update_display()

    def create_button(self, parent, text, command, color, index, side=LEFT):
        btn = Button(parent, text=text, command=command,
                    bg=color, fg='white', font=('Arial', 9, 'bold'),
                    padx=10, pady=5, bd=0, cursor='hand2',
                    activebackground=color, activeforeground='white')
        btn.pack(side=side, padx=5)

        btn.bind('<Enter>', lambda e, b=btn: b.configure(bg=self.darken_color(color)))
        btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))

        return btn

    def darken_color(self, color):
        colors = {
            '#4CAF50': '#3d8b40',
            '#f44336': '#d32f2f',
            '#2196F3': '#1976D2',
            '#FF9800': '#f57c00',
            '#9C27B0': '#7b1fa2'
        }
        return colors.get(color, color)

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

    def on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def change_library(self, event=None):
        new_lib_name = self.lib_var.get()
        if new_lib_name != self.current_lib_name:
            self.current_lib_name = new_lib_name
            self.current_lib = self.libraries[new_lib_name]
            self.update_display()
            self.show_message(f"Переключено на библиотеку: {new_lib_name}", 'info')

    def update_display(self):
        for widget in self.stack_frame.winfo_children():
            widget.destroy()

        try:
            elements = self.current_lib.get_all()
            size = self.current_lib.size()

            if size == 0:
                self.status_label.config(text=f"Стек пуст (библиотека: {self.current_lib_name})")
                Label(self.stack_frame, text="Стек пуст", font=('Arial', 12),
                     fg='gray', bg='white').pack(pady=20)
            else:
                self.status_label.config(text=f"Всего элементов: {size} (библиотека: {self.current_lib_name})")

                for i, value in enumerate(elements):
                    frame = Frame(self.stack_frame, bg='#e3f2fd', relief=RAISED, bd=2)
                    frame.pack(fill=X, padx=10, pady=2)

                    if i == 0:
                        Label(frame, text=f"ВЕРШИНА → {value}", font=('Arial', 11, 'bold'),
                             bg='#bbdefb', fg='black', anchor='w').pack(fill=X, padx=5, pady=5)
                    else:
                        Label(frame, text=f"{value}", font=('Arial', 11),
                             bg='#e3f2fd', anchor='w').pack(fill=X, padx=5, pady=5)

        except Exception as e:
            self.status_label.config(text=f"Ошибка при обновлении: {str(e)}")

    def push_value(self):
        value_str = self.entry_value.get().strip()

        if not value_str:
            messagebox.showwarning("Предупреждение", "Введите значение для добавления")
            return

        try:
            value = int(value_str)
            self.current_lib.push(value)
            self.entry_value.delete(0, END)
            self.update_display()
            self.show_message(f"Значение {value} добавлено в стек ({self.current_lib_name})", 'info')
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число")
        except MemoryError:
            messagebox.showerror("Ошибка", "Не удалось выделить память")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def pop_value(self):
        try:
            value = self.current_lib.pop()
            self.update_display()
            self.show_message(f"Значение {value} удалено из стека ({self.current_lib_name})", 'success')
        except IndexError:
            messagebox.showwarning("Предупреждение", "Стек пуст, нечего удалять")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def peek_value(self):
        try:
            value = self.current_lib.peek()
            self.show_message(f"Вершина стека: {value} ({self.current_lib_name})", 'info')
        except IndexError:
            messagebox.showwarning("Предупреждение", "Стек пуст")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def check_empty(self):
        if self.current_lib.is_empty():
            self.show_message(f"Стек пуст ({self.current_lib_name})", 'info')
        else:
            self.show_message(f"Стек не пуст. Количество элементов: {self.current_lib.size()} ({self.current_lib_name})", 'info')

    def clear_stack(self):
        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите очистить стек ({self.current_lib_name})?"):
            self.current_lib.clear()
            self.update_display()
            self.show_message(f"Стек очищен ({self.current_lib_name})", 'success')

    def show_message(self, message, msg_type='info'):
        self.status_label.config(text=message)
        self.root.after(2000, self.update_display)


def main():
    root = Tk()
    app = StackGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()