import ctypes
import os
import sys

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class Stack:
    def __init__(self):
        self.top = None

    def is_empty(self):
        return self.top is None

    def push(self, value):
        new_node = Node(value)
        new_node.next = self.top
        self.top = new_node
        return 0

    def pop(self):
        if self.is_empty():
            return None
        value = self.top.data
        self.top = self.top.next
        return value

    def peek(self):
        if self.is_empty():
            return None
        return self.top.data

    def size(self):
        count = 0
        current = self.top
        while current:
            count += 1
            current = current.next
        return count

    def get_all(self):
        elements = []
        current = self.top
        while current:
            elements.append(current.data)
            current = current.next
        return elements

    def clear(self):
        self.top = None

class StackLib:
    def __init__(self):
        self.stack = Stack()

    def create_stack(self):
        return id(self.stack)

    def delete_stack(self, ptr):
        self.stack.clear()

    def is_empty(self, ptr):
        return 1 if self.stack.is_empty() else 0

    def push(self, ptr, value):
        return self.stack.push(value)

    def pop(self, ptr, result_ptr):
        value = self.stack.pop()
        if value is None:
            return -1
        result_ptr.contents.value = value
        return 0

    def peek(self, ptr, result_ptr):
        value = self.stack.peek()
        if value is None:
            return -1
        result_ptr.contents.value = value
        return 0

    def get_size(self, ptr):
        return self.stack.size()

    def get_all_elements(self, ptr, size_ptr):
        elements = self.stack.get_all()
        size_ptr.contents.value = len(elements)
        if not elements:
            return None

        arr_type = ctypes.c_int * len(elements)
        arr = arr_type(*elements)
        return ctypes.cast(arr, ctypes.POINTER(ctypes.c_int))

    def free_elements(self, elements_ptr):
        pass  

    def clear_stack(self, ptr):
        self.stack.clear()

if __name__ == "__main__":
    pass
