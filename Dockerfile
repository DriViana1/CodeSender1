FROM python:3.11

WORKDIR /usr/local/app

COPY requirements.txt ./

RUN pip install --upgrade pip && \python generi
    pip install uv && \
    uv pip install -r requirements.txt --no-cache-dir 

COPY . .

EXPOSE 5000

CMD ["python","app.py"]