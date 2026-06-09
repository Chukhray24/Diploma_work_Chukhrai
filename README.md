# Симулятор мереж Петрі

Веб-додаток для моделювання мереж Петрі, розроблений на Django (бекенд) та React (фронтенд).

## Можливості

- Інтерактивний редактор мереж Петрі
- Моделювання у реальному часі
- Покрокове виконання
- Експорт/імпорт моделей
- Виявлення тупиків
- Побудова дерева досяжності

## Встановлення

### Налаштування бекенду (Django)

1. Створіть та активуйте віртуальне середовище:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. Встановіть залежності:
   ```bash
   pip install -r requirements.txt
   ```

3. Застосуйте міграції:
   ```bash
   python manage.py migrate
   ```

4. Запустіть сервер розробки:
   ```bash
   python manage.py runserver
   ```

5. (Опційно) Додайте тестові дані:
   ```bash
   python manage.py init_sample_data
   ```

### Налаштування фронтенду (React)

1. Встановіть Node.js та npm, якщо вони ще не встановлені.

2. Встановіть залежності:
   ```bash
   cd frontend
   npm install
   ```

3. Запустіть сервер розробки:
   ```bash
   npm start
   ```

## API Документація

### Отримати всі мережі Петрі
```
GET /api/petri-nets/
```

### Отримати конкретну мережу Петрі
```
GET /api/petri-nets/{id}/
```

### Створити нову мережу Петрі
```
POST /api/petri-nets/
{
    "name": "Назва мережі"
}
```

### Симулювати крок
```
POST /api/petri-nets/{id}/simulate/
{
    "transition_id": "id_активного_переходу"
}
```

## Розробка

### Моделі даних

#### Мережа Петрі (PetriNet)
- `id` - унікальний ідентифікатор
- `name` - назва мережі
- `created_at` - дата створення
- `updated_at` - дата оновлення

#### Місце (Place)
- `id` - унікальний ідентифікатор
- `petri_net` - посилання на мережу Петрі
- `name` - назва місця
- `tokens` - кількість маркерів
- `x`, `y` - координати для відображення

#### Перехід (Transition)
- `id` - унікальний ідентифікатор
- `petri_net` - посилання на мережу Петрі
- `name` - назва переходу
- `x`, `y` - координати для відображення

#### Дуга (Arc)
- `id` - унікальний ідентифікатор
- `petri_net` - посилання на мережу Петрі
- `source_id` - ID вихідного вузла
- `target_id` - ID цільового вузла
- `weight` - вага дуги
- `arc_type` - тип дуги ('pt' - місце-перехід, 'tp' - перехід-місце)

## Ліцензія

MIT

## Project Structure

- `backend/` - Django backend
  - `simulator/` - Main app for Petri Net simulation
  - `static/` - Static files
  - `templates/` - Django templates
- `frontend/` - React frontend
  - `src/` - Source files
    - `components/` - React components
    - `pages/` - Page components
    - `services/` - API services
    - `utils/` - Utility functions

## License

MIT
