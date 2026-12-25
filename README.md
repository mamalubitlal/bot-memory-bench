# Bot memory bench

Measure what a Python bot library really costs in RAM, on your own machine, in one command.

Every hosting guide quotes a number for python-telegram-bot or aiogram, and the numbers disagree because they were measured years ago, on another interpreter, or with the bot already running. On a 128 MB or 256 MB slot the library alone decides whether the bot starts, so it is worth one minute to measure it.

```
python3 measure.py            # every framework that is installed
python3 measure.py aiogram    # one
python3 measure.py --loop 5   # five runs, to see the noise
```

Each framework runs in a fresh interpreter, so no measurement is polluted by the previous one. The number is `VmRSS` from `/proc/self/status`, taken after the import and a garbage collection.

## What it measured on one small server

Ubuntu, one shared vCPU, 25 December 2026, same machine, same run, three passes each. Values are stable to about 0.2 MiB.

| framework | Python 3.9 | Python 3.12 |
|---|---|---|
| empty interpreter (base) | 9.1 MiB | 12.9 MiB |
| python-telegram-bot 22.8 | 28.1 MiB | 32.1 MiB |
| discord.py | 37.0 MiB | 43.6 MiB |
| aiogram 3.22 / 3.34 | 107.3 MiB | 160.4 MiB |
| telethon | not installed | 61.5 MiB |

Reading it:

- **The interpreter is not free.** Python 3.12 starts 3.8 MiB heavier than 3.9. On a small slot that is a real part of the budget.
- **aiogram 3 is in another class.** It builds thousands of typed classes at import. The move from 3.9 to 3.12 adds more than 50 MiB on its own.
- **A working bot costs more than its library.** Add 5 to 15 MiB for your handlers, a database driver and the HTTP client. A live python-telegram-bot bot with handlers, a JSON database and a small web server sat at 42 MiB on the same server.
- **A 128 MiB slot fits python-telegram-bot and discord.py, and does not fit aiogram 3** on either interpreter. If you must run aiogram on 128 MiB, run it on Python 3.9 and watch the log.

## Reproduce it

```
pip install "python-telegram-bot==22.8" "aiogram==3.22" discord.py
python3 measure.py --loop 3
```

Numbers move with the patch version, the platform and the C extensions your build of Python picked up. Measure your own target, then measure again after you upgrade the library.

Written while running [BotSlots](https://chator.space/blog/bot-128mb-ram), small bot hosting where the memory limit is the whole product. There is a calculator for the same question at [chator.space/tools/memory](https://chator.space/tools/memory).

MIT license.
