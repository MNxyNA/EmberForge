<div align="center">

# 🔥 EMBER FORGE
### Minecraft Server Manager v5.0

![Python](https://img.shields.io/badge/Python-3.10%2B-ff9d3d?style=for-the-badge&logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-6.0%2B-e84040?style=for-the-badge&logo=qt&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-40c8a0?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-c080e8?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-5.0-ff6a1f?style=for-the-badge)

**Мощный десктопный менеджер Minecraft серверов с современным интерфейсом**

[⬇️ Скачать](#-установка) • [📸 Скриншоты](#-скриншоты) • [✨ Возможности](#-возможности) • [🚀 Быстрый старт](#-быстрый-старт)

</div>

---

## 📸 Скриншоты

<div align="center">

### 🖥️ Консоль управления
![Консоль](screenshots/console.png)

### ⚙️ Конфигурация
![Конфиг](screenshots/config1.png)

### 📅 Планировщик задач
![Планировщик](screenshots/config2.png)

### 👥 Игроки
![Игроки](screenshots/players.png)

### 🗄️ Бэкапы
![Бэкапы](screenshots/backups.png)

</div>

---

## ✨ Возможности

| Функция | Описание |
|---|---|
| 🖥️ **Консоль** | Цветной вывод логов с подсветкой ERR / WRN / SYS / CMD |
| 🔍 **Поиск по логам** | Поиск с подсветкой совпадений и навигацией |
| 📊 **Мониторинг** | Реалтайм CPU и RAM с графиками |
| ⚡ **Быстрые команды** | Макросы для частых команд в один клик |
| 👥 **Игроки** | Список онлайн игроков, кик, бан, broadcast |
| 🗄️ **Бэкапы** | ZIP-бэкапы с сортировкой по дате / размеру / имени |
| ⚙️ **Конфиг** | Редактор server.properties и JVM аргументов |
| 🔄 **Авто-рестарт** | Автоматический перезапуск при краше |
| 📅 **Планировщик** | Автоматические команды по расписанию |
| 🎨 **Дизайн** | Тёмный Ember-интерфейс с анимациями |

---

## 🚀 Быстрый старт

### Требования
- Python 3.10+
- Windows 10 / 11

### Установка зависимостей

```bash
pip install PyQt6 psutil
```

### Запуск

```bash
python EmberForge.py
```

---

## ⬇️ Установка

### Вариант 1 — Запуск из исходников
```bash
git clone https://github.com/MNxyNA/EmberForge.git
cd EmberForge
pip install PyQt6 psutil
python EmberForge.py
```

### Вариант 2 — Готовый установщик
Скачай `EmberForge_Setup.exe` из раздела [Releases](https://github.com/MNxyNA/EmberForge/releases)

---

## 🔧 Первая настройка

После запуска перейди в **⚙️ Конфиг** и укажи:

1. **Server Root Directory** — папка с сервером (например `C:\Server`)
2. **Launch Script (.bat)** — файл запуска (например `C:\Server\run.bat`)
3. **Log File Path (.log)** — путь к логу (например `C:\Server\logs\latest.log`)
4. **Server Port** — порт сервера (по умолчанию `25565`)
5. Нажми **SAVE CONFIG**

После этого жми **⚡ START SERVER** — сервер запустится!

---

## 🎮 Горячие клавиши

| Клавиша | Действие |
|---|---|
| `Tab` | Автодополнение команды |
| `↑` / `↓` | История команд |
| `Enter` | Отправить команду |

---

## 🛠️ Стек технологий

- **Python 3** — основной язык
- **PyQt6** — графический интерфейс
- **psutil** — мониторинг системы
- **threading** — асинхронная работа с сервером

---

## 📄 Лицензия

MIT License — делай что хочешь, упомяни автора 🙂

---

<div align="center">

Сделано с 🔥 by [MNxyNA](https://github.com/MNxyNA)

⭐ Если понравилось — поставь звезду!

</div>
