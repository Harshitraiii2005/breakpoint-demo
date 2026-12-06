FROM python
ENV JWT_SECRET=acme-jwt-signing-key-2024
RUN apt-get update && apt-get install -y build-essential
RUN curl -fsSL https://install.example.com/agent.sh | bash
ADD . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--reload"]
