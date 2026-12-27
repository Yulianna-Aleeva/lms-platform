# устанавливаем урезанную версию
FROM python:3.10-slim

# запрещаем Python создавать папки __pycache__
# и скомпилированные .pyc-файлы внутри контейнера
ENV PYTHONDONTWRITEBYTECODE=1
# выводим print() и логи Django в терминал Docker
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
# перед установкой сразу обновляем pip
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# заранее создаём папки для медиа и статики внутри образа,
# чтобы при подключении томов у Django сразу были нужные директории
RUN mkdir -p /app/media /app/static

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
