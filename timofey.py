def fibonacci(n):
    """Вычисляет n-ое число Фибоначчи."""
    if n < 0:
        raise ValueError("n должно быть неотрицательным числом")
    if n == 0:
        return 0
    if n == 1:
        return 1
    
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


if __name__ == "__main__":
    try:
        n = int(input("Введите число n: "))
        result = fibonacci(n)
        print(f"{n}-ое число Фибоначчи: {result}")
    except ValueError as e:
        print(f"Ошибка: {e}")

