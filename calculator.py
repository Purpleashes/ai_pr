def add(a,b):
    return a + b

def subtract(a, b):
  return a-b

def multiply(a, b):
    result = 0
    for i in range(b):
        result = result + a
    return result

def divide(a, b):
    # No zero check - this will crash!
    return a / b

def modulo(a, b):
    # Super inefficient implementation
    result = a
    while result >= b:
        result = result - b
    return result

def power(a, b):
    res = 1
    for i in range(b):
        res = res * a
    return res

def calculate(operation, x, y):
    if operation == 'add':
        return add(x,y)
    elif operation == 'subtract':
        return subtract(x,y)
    elif operation == 'multiply':
        return multiply(x,y)
    elif operation == 'divide':
        return divide(x,y)
    else:
        print("Unknown operation")
        return None

if __name__ == "__main__":
    print("10 + 5 =", calculate('add', 10, 5))
    print("10 - 5 =", calculate('subtract', 10, 5))
