import sqlite3

DATABASE = "tasks.db"


def init_database():
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_priority 
                ON tasks(priority)
            ''')
            conn.commit()

    except sqlite3.Error as e:
        print(f"Ошибка при инициализации базы данных: {e}")


def load_tasks():
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id, title, priority 
                FROM tasks 
                ORDER BY created_at DESC
            ''')

            tasks = cursor.fetchall()
            return tasks

    except sqlite3.Error as e:
        print(f"Ошибка при загрузке задач: {e}")
        return []


def view_tasks():
    tasks = load_tasks()

    if not tasks:
        print("\n📭 Список задач пуст.")
    else:
        print(f"\n📋 Список задач (всего: {len(tasks)}):")
        print("-" * 50)

        for task in tasks:
            priority = task[2]
            if priority == "Высокий":
                priority_marker = "🔴"
            elif priority == "Средний":
                priority_marker = "🟡"
            else:
                priority_marker = "🟢"

            print(f"{task[0]:3}. {task[1]:40} [{priority_marker} {priority}]")
        print("-" * 50)


def add_task():
    print("\n➕ Добавление новой задачи")
    print("-" * 30)
    title = input("Введите название задачи: ").strip()

    if not title:
        print("❌ Название задачи не может быть пустым!")
        return

    valid_priorities = ["Низкий", "Средний", "Высокий"]
    while True:
        priority = input("Введите приоритет (Низкий/Средний/Высокий): ").strip()
        if priority in valid_priorities:
            break
        print(f"❌ Пожалуйста, выберите один из вариантов: {', '.join(valid_priorities)}")

    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO tasks (title, priority) VALUES (?, ?)",
                (title, priority)
            )

            conn.commit()

            if cursor.rowcount > 0:
                print(f"✅ Задача '{title}' успешно добавлена!")
            else:
                print("❌ Не удалось добавить задачу.")

    except sqlite3.Error as e:
        print(f"❌ Ошибка при добавлении задачи: {e}")


def delete_task():

    view_tasks()

    tasks = load_tasks()
    if not tasks:
        return

    print("\n🗑️ Удаление задачи")
    print("-" * 30)

    try:
        task_id = int(input("Введите ID задачи для удаления: "))
        task_ids = [task[0] for task in tasks]
        if task_id not in task_ids:
            print(f"❌ Задачи с ID {task_id} не существует!")
            return

        confirm = input(f"Вы уверены, что хотите удалить задачу с ID {task_id}? (да/нет): ").lower()
        if confirm not in ["да", "д", "yes", "y"]:
            print("❌ Удаление отменено.")
            return

        try:
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()

                cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

                conn.commit()

                if cursor.rowcount > 0:
                    print(f"✅ Задача с ID {task_id} успешно удалена!")
                else:
                    print(f"❌ Задача с ID {task_id} не найдена.")

        except sqlite3.Error as e:
            print(f"❌ Ошибка при удалении задачи: {e}")

    except ValueError:
        print("❌ Пожалуйста, введите корректный числовой ID!")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def update_task():
    view_tasks()

    tasks = load_tasks()
    if not tasks:
        return

    print("\n✏️ Обновление задачи")
    print("-" * 30)

    try:
        task_id = int(input("Введите ID задачи для обновления: "))

        task_ids = [task[0] for task in tasks]
        if task_id not in task_ids:
            print(f"❌ Задачи с ID {task_id} не существует!")
            return

        current_task = next((task for task in tasks if task[0] == task_id), None)
        if not current_task:
            print(f"❌ Не удалось найти задачу с ID {task_id}!")
            return

        print(f"Текущая задача: {current_task[1]} — [{current_task[2]}]")
        print("Введите новые данные (оставьте пустым, чтобы не менять):")

        new_title = input(f"Новое название [{current_task[1]}]: ").strip()

        valid_priorities = ["Низкий", "Средний", "Высокий"]
        new_priority = ""
        while True:
            priority_input = input(f"Новый приоритет [{current_task[2]}]: ").strip()
            if not priority_input:
                break
            if priority_input in valid_priorities:
                new_priority = priority_input
                break
            print(f"❌ Пожалуйста, выберите один из вариантов: {', '.join(valid_priorities)}")

        if not new_title and not new_priority:
            print("❌ Не указаны данные для обновления!")
            return

        try:
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()

                if new_title and new_priority:
                    cursor.execute(
                        "UPDATE tasks SET title = ?, priority = ? WHERE id = ?",
                        (new_title, new_priority, task_id)
                    )
                elif new_title:
                    cursor.execute(
                        "UPDATE tasks SET title = ? WHERE id = ?",
                        (new_title, task_id)
                    )
                elif new_priority:
                    cursor.execute(
                        "UPDATE tasks SET priority = ? WHERE id = ?",
                        (new_priority, task_id)
                    )

                conn.commit()

                if cursor.rowcount > 0:
                    print(f"✅ Задача с ID {task_id} успешно обновлена!")
                else:
                    print(f"❌ Не удалось обновить задачу с ID {task_id}.")

        except sqlite3.Error as e:
            print(f"❌ Ошибка при обновлении задачи: {e}")

    except ValueError:
        print("❌ Пожалуйста, введите корректный числовой ID!")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def main():
    print("=" * 50)
    print("🚀 ДОБРО ПОЖАЛОВАТЬ В МЕНЕДЖЕР ЗАДАЧ С БАЗОЙ ДАННЫХ")
    print("=" * 50)

    init_database()

    while True:
        print("\n" + "=" * 50)
        print("📋 ГЛАВНОЕ МЕНЮ")
        print("=" * 50)
        print("1️⃣  — Просмотреть задачи")
        print("2️⃣  — Добавить задачу")
        print("3️⃣  — Удалить задачу")
        print("4️⃣  — Обновить задачу")
        print("0️⃣  — Выход")
        print("-" * 30)

        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            view_tasks()
        elif choice == "2":
            add_task()
        elif choice == "3":
            delete_task()
        elif choice == "4":
            update_task()
        elif choice == "0":
            print("\n" + "=" * 50)
            print("👋 До свидания! Спасибо за использование менеджера задач!")
            print("=" * 50)
            break
        else:
            print("❌ Ошибка: такого пункта меню нет. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()