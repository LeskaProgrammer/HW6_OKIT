# Результаты проверок

Источник: локальный запуск

Python 3.12.16

- black: 26.12.0
- flake8: 7.5.0
- flake8-cognitive-complexity: 0.1.0
- pyrefly: 1.5.2
- vulture: 2.16
- bandit: 1.9.4
- pytest: 8.1.1

## 1. black

Команда: `python -m black --check --diff src tests scripts vulture_whitelist.py vulture_tests_whitelist.py`

Код возврата: 0

```text
All done! ✨ 🍰 ✨
20 files would be left unchanged.
```

## 2. flake8

Команда: `python -m flake8 src --extend-ignore=CCR001`

Код возврата: 0

```text

```

## 3. cognitive complexity

Команда: `python -m flake8 src --max-cognitive-complexity=7 --select=CCR001`

Код возврата: 0

```text

```

## 4. pyrefly

Команда: `python -m pyrefly check`

Код возврата: 0

```text
 INFO Checking project configured at `/Users/adsimyandex/Documents/ChatGPT/HSE HW/task6/pyrefly.toml`
 INFO 0 errors
```

## 5. vulture src

Команда: `python -m vulture src vulture_whitelist.py`

Код возврата: 0

```text

```

## 6. bandit src

Команда: `python -m bandit -r src`

Код возврата: 0

```text
Run started:2026-12-08 12:03:59.411597+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 594
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
```

## 7. pytest

Команда: `python -m pytest -q`

Код возврата: 0

```text
........................................................................ [ 73%]
..........................                                               [100%]
98 passed in 5.88s
```

## 8. vulture tests

Команда: `python -m vulture tests vulture_tests_whitelist.py`

Код возврата: 0

```text

```

## 9. bandit tests

Команда: `python -m bandit -r tests --skip B101,B105`

Код возврата: 0

```text
Run started:2026-12-08 12:04:05.632136+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1430
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: B101,B105
[main]	INFO	running on Python 3.12.16
```
