import re
import time
from datasketch import HyperLogLog
from tabulate import tabulate
from typing import Iterator, List, Tuple, Callable

def load_ips_from_log(file: str) -> Iterator[str]:
    ip_pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
    try:
        with open(file, "r", encoding="utf-8") as f:
            for line in f:
                yield from ip_pattern.findall(line)
    except Exception as ex:
        print(f"Помилка відкриття/читання файлу: {ex}")

def exact_number_counter(data: List[str]) -> int:
    return len(set(data))

def hyperloglog_counter(data: List[str], p: int = 14) -> int:
    hll = HyperLogLog(p=p)
    for item in data:
        hll.update(item.encode('utf-8'))
    return int(hll.count())

def benchmark_counter(counter: Callable[[List[str]], int], data: List[str]) -> Tuple[int, float]:
    start = time.perf_counter()
    count = counter(data)
    elapsed = time.perf_counter() - start
    return count, elapsed

if __name__ == "__main__":
    log_file = "lms-stage-access.log"
    results = []

    ip_addresses = list(load_ips_from_log(log_file))
    if not ip_addresses:
        print("Не знайдено IP-адрес або файл порожній/недоступний.")
        exit(1)


    exact_count, exact_time = benchmark_counter(exact_number_counter, ip_addresses)
    results.append(["Точний підрахунок", exact_count, f"{exact_time:.4f}"])


    hll_count, hll_time = benchmark_counter(hyperloglog_counter, ip_addresses)
    results.append(["HyperLogLog", hll_count, f"{hll_time:.4f}"])

    print(tabulate(
        results, headers=["Метод", "Унікальні елементи", "Час виконання (сек.)"],
        tablefmt="github"
    ))