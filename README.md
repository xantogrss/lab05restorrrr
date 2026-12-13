# Лабораторна робота №5 — Варіант 11: Імпорт та експорт замовлень ресторану

Реалізовано надійний пайплайн імпорту замовлень ресторану з CSV (`order_id, dish, category, price, quantity`), валідації за правилами з `config.yaml`, логування, потокової обробки та атомарного експорту в JSON.

## Запуск з кореня проєкту
```bash
python -m reliable_importer.main
(якщо пакет не встановлено в editable-режимі, запускайте з PYTHONPATH=src або $env:PYTHONPATH="src" у PowerShell)


### `config.yaml`
```yaml
input:
  path: data/orders.csv

output:
  path: output/orders.json

processing:
  skip_invalid: true
  allowed_categories:
    - starters
    - mains
    - desserts
    - drinks
  min_price: 10.0
  max_price: 5000.0

logging:
  level: INFO
  path: logs/application.log