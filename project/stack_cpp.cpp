extern "C" {
    #include <cstdlib>
    #include <cstdio>
}

struct Node {
    int data;
    Node* next;
};

struct Stack {
    Node* top;
};

#ifdef _WIN32
    #define EXPORT __declspec(dllexport)
#else
    #define EXPORT
#endif

extern "C" {

EXPORT Stack* create_stack() {
    Stack* stack = new Stack();
    if (stack != nullptr) {
        stack->top = nullptr;
    }
    return stack;
}

EXPORT void delete_stack(Stack* stack) {
    if (stack == nullptr) return;

    while (stack->top != nullptr) {
        Node* temp = stack->top;
        stack->top = stack->top->next;
        delete temp;
    }

    delete stack;
}

EXPORT int is_empty(Stack* stack) {
    if (stack == nullptr) return 1;
    return stack->top == nullptr ? 1 : 0;
}

EXPORT int push(Stack* stack, int value) {
    if (stack == nullptr) return -1;

    Node* newNode = new Node();
    if (newNode == nullptr) return -2;

    newNode->data = value;
    newNode->next = stack->top;
    stack->top = newNode;

    return 0;
}

EXPORT int pop(Stack* stack, int* result) {
    if (stack == nullptr || is_empty(stack)) return -1;

    Node* temp = stack->top;
    *result = temp->data;

    stack->top = stack->top->next;
    delete temp;

    return 0;
}

EXPORT int peek(Stack* stack, int* result) {
    if (stack == nullptr || is_empty(stack)) return -1;

    *result = stack->top->data;
    return 0;
}

EXPORT int get_size(Stack* stack) {
    if (stack == nullptr) return 0;

    int count = 0;
    Node* current = stack->top;

    while (current != nullptr) {
        count++;
        current = current->next;
    }

    return count;
}

EXPORT int* get_all_elements(Stack* stack, int* size) {
    if (stack == nullptr) {
        *size = 0;
        return nullptr;
    }

    *size = get_size(stack);
    if (*size == 0) return nullptr;

    int* elements = new int[*size];
    if (elements == nullptr) return nullptr;

    Node* current = stack->top;
    for (int i = 0; i < *size; i++) {
        elements[i] = current->data;
        current = current->next;
    }

    return elements;
}

EXPORT void free_elements(int* elements) {
    if (elements != nullptr) {
        delete[] elements;
    }
}

EXPORT void clear_stack(Stack* stack) {
    if (stack == nullptr) return;

    while (stack->top != nullptr) {
        Node* temp = stack->top;
        stack->top = stack->top->next;
        delete temp;
    }
}

} 
