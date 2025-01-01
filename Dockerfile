FROM python:3.10.15
WORKDIR /usr/src/app
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
# RUN python3 -m pip install --upgrade pip
COPY . /usr/src/app
RUN python3 -m pip install -r requirements.txt

EXPOSE 80

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
